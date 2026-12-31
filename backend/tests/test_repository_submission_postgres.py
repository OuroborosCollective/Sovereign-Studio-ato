"""Git and PostgreSQL integration, isolated local origin, no provider or deployment."""
from pathlib import Path
import os
import subprocess
import sys
import uuid

import psycopg2
from psycopg2 import extras, sql
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/sovereign-backend'))
sys.path.insert(0, str(ROOT))
from backend.agent_runtime import repository_execution as execution
from backend.agent_runtime.job_store import read_agent_job

OWNER = '4c4a3da2-f1da-4191-8627-93362bcaa761'
OTHER = '8c803e42-a51e-4cdc-a34f-01853abb479a'
URL = 'https://github.com/example/local-integration'


@pytest.fixture
def database():
    dsn = os.getenv('SOVEREIGN_RUNTIME_TEST_DSN')
    if not dsn:
        pytest.skip('Requires the disposable Sovereign PostgreSQL test service')
    conn = psycopg2.connect(dsn, cursor_factory=extras.RealDictCursor, connect_timeout=5)
    schema = sql.Identifier('job_replay_' + uuid.uuid4().hex)
    try:
        with conn.cursor() as cur:
            cur.execute(sql.SQL('CREATE SCHEMA {}').format(schema))
            cur.execute(sql.SQL('SET search_path TO {}').format(schema))
            cur.execute('CREATE TABLE admin_users (id UUID PRIMARY KEY)')
            cur.execute('INSERT INTO admin_users VALUES (%s), (%s)', (OWNER, OTHER))
            conn.commit()
            for migration in ('003_sovereign_agent_jobs.sql', '004_sovereign_agent_draft_pr_preparation.sql',
                              '005_sovereign_agent_schema_sync.sql', '018_agents_sdk_runtime_state.sql',
                              '019_agents_sdk_resume_lease.sql',
                              '057_durable_workflow_permission_receipts.sql', '066_revocation_closure_mvp.sql'):
                cur.execute((ROOT / 'scripts/sovereign-backend/migrations' / migration).read_text())
        conn.commit()
        yield conn
    finally:
        conn.rollback()
        with conn.cursor() as cur:
            cur.execute(sql.SQL('DROP SCHEMA IF EXISTS {} CASCADE').format(schema))
        conn.commit()
        conn.close()


@pytest.fixture
def submission(tmp_path, monkeypatch):
    origin = tmp_path / 'fixture'
    origin.mkdir()
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=origin, text=True).strip()
    git('init', '-q', '-b', 'main')
    (origin / 'calc.py').write_text('answer = 42\n')
    git('add', 'calc.py')
    git('-c', 'user.name=Local', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'initial')
    head = git('rev-parse', 'HEAD')
    monkeypatch.setenv('GIT_ALLOW_PROTOCOL', 'file')
    monkeypatch.setenv('GIT_CONFIG_COUNT', '1')
    monkeypatch.setenv('GIT_CONFIG_KEY_0', f'url.{origin.as_uri()}.insteadOf')
    monkeypatch.setenv('GIT_CONFIG_VALUE_0', URL)
    return dict(repositoryUrl=URL, mission='Review the local calculation', expectedHeadSha=head)


def start(conn, body, root, owner=OWNER):
    return execution.start_repository_execution(conn, body=body, user_id=owner, workspace_root=root)


def test_submission_replay_survives_database_commit(database, submission, tmp_path):
    root = tmp_path / 'jobs'
    first = start(database, submission, root)
    assert first.status == 'running', first.blocker
    assert first.external_ref.startswith('sovereign-local-runner:pending:submit:')
    assert (root / first.job_id / 'repo/calc.py').read_text() == 'answer = 42\n'
    for _ in range(3):
        assert start(database, submission, root).job_id == first.job_id
    assert [p.name for p in root.iterdir() if p.is_dir()] == [first.job_id]
    with database.cursor() as cur:
        cur.execute("SELECT count(*) AS n FROM sovereign_agent_events WHERE stage='miha_preexecution_receipt'")
        assert cur.fetchone()['n'] == 1
    assert read_agent_job(database, user_id=OTHER, job_id=first.job_id) is None
    assert start(database, submission, root, OTHER).job_id != first.job_id


def test_rejected_clone_is_not_recreated(database, submission, tmp_path):
    root = tmp_path / 'jobs'
    body = dict(submission, expectedHeadSha='0' * 40)
    first = start(database, body, root)
    assert first.status == 'blocked'
    assert start(database, body, root).job_id == first.job_id
    assert len([p for p in root.iterdir() if p.is_dir()]) == 1
    assert start(database, submission, root).job_id != first.job_id


def test_broken_permission_transaction_never_leaves_running_job(database, submission, tmp_path):
    with database.cursor() as cur:
        cur.execute('ALTER TABLE durable_workflow_runs ADD CONSTRAINT exercise_interruption CHECK (false)')
    database.commit()
    job = start(database, submission, tmp_path / 'jobs')
    assert job.status == 'blocked'
    assert 'repository_admission_interrupted' in job.blocker
    assert job.external_ref is None
    assert start(database, submission, tmp_path / 'jobs').job_id == job.job_id


def test_failed_regression_handoff_closes_claim_and_retains_edits(database, submission, tmp_path):
    root = tmp_path / 'jobs'
    job = start(database, submission, root)
    assert job.status == 'running', job.blocker
    source = root / job.job_id / 'repo/calc.py'
    source.write_text('answer = 43\n')
    # Isolate closeout from all external providers. Fault the SQL write after a real diff.
    with database.cursor() as cur:
        cur.execute('UPDATE sovereign_agent_jobs SET external_ref=%s WHERE job_id=%s',
                    (execution._executor_ref(job.job_id), job.job_id))
        cur.execute("""ALTER TABLE sovereign_agent_events ADD CONSTRAINT interrupt_regression
                     CHECK(stage <> 'repository_regression_started')""")
    database.commit()
    result = execution.reconcile_repository_execution(
        database, user_id=OWNER, job_id=job.job_id, workspace_root=root,
    )
    assert result.status == 'blocked'
    assert 'repository_closeout_interrupted' in result.blocker, result.blocker
    assert result.external_ref.startswith('sovereign-local-runner:claim:closeout:')
    assert not execution.list_reconcilable_repository_jobs(database)
    assert start(database, submission, root).job_id == job.job_id
    assert source.read_text() == 'answer = 43\n'


def test_parallel_admission_from_real_separate_transactions(database, submission, tmp_path):
    with database.cursor() as cur:
        cur.execute('SELECT current_schema() AS name')
        schema = cur.fetchone()['name']
    other = psycopg2.connect(os.environ['SOVEREIGN_RUNTIME_TEST_DSN'],
                             cursor_factory=extras.RealDictCursor, connect_timeout=5)
    try:
        with other.cursor() as cur:
            cur.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(schema)))
        other.commit()
        root = tmp_path / 'jobs'
        execution._reserve_repository_submission(database, OWNER, execution._normalized_repository_payload(submission))
        with pytest.raises(execution.RepositoryExecutionError, match='in progress'):
            start(other, submission, root)
        assert not any(p.is_dir() for p in root.iterdir())
        other.rollback()
        database.rollback()
        first = start(database, submission, root)
        assert start(other, submission, root).job_id == first.job_id
        paid = start(other, dict(submission, mode='paid'), root)
        assert paid.job_id != first.job_id
        assert paid.status == 'running', paid.blocker
        assert execution.read_repository_execution_mode(other, job=first) == 'free'
        assert execution.read_repository_execution_mode(other, job=paid) == 'paid'
    finally:
        other.close()


@pytest.mark.parametrize('expected', [42, 43])
def test_local_regression_command_controls_draft_readiness(database, submission, tmp_path, expected):
    root = tmp_path / 'jobs'
    job = start(database, submission, root)
    checkout = root / job.job_id / 'repo'
    (checkout / 'requirements.txt').write_text('pytest\n')
    (checkout / 'test_calc.py').write_text(
        f'from calc import answer\n\ndef test_answer():\n    assert answer == {expected}\n')
    # This fixture starts at the worker -> closeout boundary. No LLM is invoked.
    with database.cursor() as cur:
        cur.execute('UPDATE sovereign_agent_jobs SET external_ref=%s WHERE job_id=%s',
                    (execution._executor_ref(job.job_id), job.job_id))
    database.commit()
    observed = execution.reconcile_repository_execution(
        database, user_id=OWNER, job_id=job.job_id, workspace_root=root,
    )
    if expected == 42:
        assert observed.status == 'validating', observed.blocker
        assert observed.pr_state == 'ready'
        assert '1 passed' in observed.test_summary
        assert observed.draft_pr_preparation['headBranch'] == observed.branch_name
        with database.cursor() as cur:
            cur.execute((ROOT / 'scripts/sovereign-backend/migrations/005_sovereign_agent_schema_sync.sql').read_text())
        database.commit()
        assert read_agent_job(database, user_id=OWNER, job_id=job.job_id) == observed
    else:
        assert observed.status == 'blocked', observed
        assert observed.pr_state != 'ready'
        assert 'repository_closeout_regression_blocked' in {e['stage'] for e in observed.events}
        assert '1 failed' in observed.blocker
    assert not observed.draft_pr_url
    assert start(database, submission, root).job_id == job.job_id


def test_unowned_claim_cannot_be_resumed_by_workspace_readback(database, submission, tmp_path):
    root = tmp_path / 'jobs'
    job = start(database, submission, root)
    (root / job.job_id / 'repo/calc.py').write_text('answer = 43\n')
    claim = execution._claim('submit', job.job_id)
    with database.cursor() as cur:
        cur.execute("""UPDATE sovereign_agent_jobs SET external_ref=%s,status='blocked',
                       blocker='SOVEREIGN_LOCAL_EXECUTION_STALLED' WHERE job_id=%s""",
                    (claim, job.job_id))
    database.commit()
    job, recovered = execution.recover_stalled_repository_job_from_verified_readback(
        database, user_id=OWNER, job_id=job.job_id, workspace_root=root)
    assert recovered is False
    assert job.status == 'blocked' and job.external_ref == claim


@pytest.mark.parametrize('scenario', ['type_error', 'zero_tests', 'pass'])
def test_node_closeout_checks_both_commands(database, submission, tmp_path, scenario):
    import json
    root = tmp_path / 'jobs'
    job = start(database, submission, root)
    checkout = root / job.job_id / 'repo'
    (checkout / 'package.json').write_text(json.dumps({
        'name': 'local-regression', 'version': '1.0.0', 'scripts': {
            'type-check': 'node --check calc.js',
            'test': 'node --test --test-reporter=tap',
        }}))
    (checkout / 'package-lock.json').write_text(json.dumps({
        'name': 'local-regression', 'version': '1.0.0', 'lockfileVersion': 3,
        'packages': {'': {'name': 'local-regression', 'version': '1.0.0'}}}))
    (checkout / 'calc.js').write_text('let a = ;\n' if scenario == 'type_error' else 'let a = 1;\n')
    if scenario != 'zero_tests':
        (checkout / 'calc.test.js').write_text(
            "require('node:test')('arithmetic', () => require('node:assert').equal(6 * 7, 42));\n")
    with database.cursor() as cur:
        cur.execute('UPDATE sovereign_agent_jobs SET external_ref=%s WHERE job_id=%s',
                    (execution._executor_ref(job.job_id), job.job_id))
    database.commit()
    observed = execution.reconcile_repository_execution(
        database, user_id=OWNER, job_id=job.job_id, workspace_root=root)
    if scenario == 'pass':
        assert observed.status == 'validating', observed.blocker
        assert 'npm run type-check:' in observed.test_summary
        assert '# pass 1' in observed.test_summary
    else:
        assert observed.status == 'blocked', observed.test_summary
        assert 'repository_closeout_regression_blocked' in {e['stage'] for e in observed.events}
        assert ('SyntaxError' if scenario == 'type_error' else 'NO_TESTS_EXECUTED') in observed.blocker
        assert observed.pr_state != 'ready'


def test_automatic_repair_never_claims_a_rejected_checkout_started(database, submission, tmp_path, monkeypatch):
    from backend.agent_runtime import cag_self_healing_runtime as healing
    root = tmp_path / 'jobs'
    monkeypatch.setenv('SOVEREIGN_AGENT_WORKSPACE_ROOT', str(root))
    contract = {
        'repairContractSha256': 'a' * 64, 'sourceRevision': '0' * 40,
        'controllerRepository': 'example/local-integration', 'failureFamily': 'ENDPOINT_ROUTE_MISMATCH',
    }
    for _ in range(2):
        with pytest.raises(RuntimeError, match='not admitted'):
            healing._start_code_repair(database, incident_id='test-incident', repair_contract=contract,
                                       authority_owner_admin_id=OWNER)
    with database.cursor() as cur:
        cur.execute('SELECT status,events FROM sovereign_agent_jobs')
        rows = cur.fetchall()
        assert len(rows) == 1 and rows[0]['status'] == 'blocked'
        assert 'self_healing_repair_job_started' not in {e['stage'] for e in rows[0]['events']}
    assert len([p for p in root.iterdir() if p.is_dir()]) == 1


@pytest.mark.parametrize('summary,expected', [
    ('================ 12 passed in 1.12s ================', True),
    ('  Tests  6 passed (6)', True),
    ('Tests: 2 skipped, 12 passed, 14 total', True),
    ('SOVEREIGN_FRONTEND_GATE_STAGE schema=1 stage=smoke status=passed exitCode=0 failed=0 passed=8 skipped=2', True),
    ('test result: ok. 4 passed; 0 failed; 1 ignored;', True),
    ('ok  example.com/test  1.2s', True),
    ('# pass 0', False), ('0 passed', False), ('all good', False), ('', False),
    ('Tests: 4 skipped, 0 passed, 4 total', False), ('Tests: 4 skipped', False),
    ('SOVEREIGN_FRONTEND_GATE_STAGE status=passed exitCode=0 failed=0 passed=0 skipped=0', False),
])
def test_positive_regression_evidence(summary, expected):
    assert execution._has_passing_tests(summary) is expected


def test_partial_or_unsupported_regression_plan_cannot_be_downgraded():
    assert execution._safe_regression_commands('pnpm run type-check && pnpm run test') == (
        'pnpm run type-check', 'pnpm run test')
    with pytest.raises(execution.RepositoryExecutionError, match='unsupported command'):
        execution._safe_regression_commands('unrecognized && pnpm run test')
