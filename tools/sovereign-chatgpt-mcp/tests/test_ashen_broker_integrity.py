"""Exercise the real adapter with local Git and explicit external-process fixtures.

The subprocess fixtures model cancellation only. They are not Director, Docker,
game-runtime, authentication, or deployment evidence.
"""
from __future__ import annotations

import json
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import ashen_broker_adapter as adapter


class SourceReadback(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.catalog = self.source / "Tools/Director/neural_catalog.json"
        self.catalog.parent.mkdir(parents=True)
        self.version_file = self.source / "ProjectSettings/ProjectVersion.txt"
        self.version_file.parent.mkdir()
        self.version_file.write_text("m_EditorVersion: 6000.6.8f1\n")
        self.catalog.write_text(json.dumps({
            "unity": "6000.6.8f1", "departments": [{"id": "world_design"}],
        }))
        self.git("init", "--quiet")
        self.git("config", "user.name", "Adapter contract test")
        self.git("config", "user.email", "adapter-test@example.invalid")
        self.git("remote", "add", "origin", adapter.REPO + ".git")
        self.git("add", ".")
        self.git("commit", "--quiet", "-m", "Local source readback fixture")
        self.source_sha = self.git("rev-parse", "HEAD").strip()
        self.unity_sha = "b" * 40
        self.pins = {
            "SOVEREIGN_MCP_ASHEN_SOURCE_ROOT": str(self.source),
            "SOVEREIGN_MCP_ASHEN_SOURCE_SHA": self.source_sha,
            "SOVEREIGN_MCP_ASHEN_UNITY_SHA": self.unity_sha,
            "SOVEREIGN_MCP_ASHEN_IMAGE_ID": "sha256:" + "c" * 64,
        }
        self.addCleanup(patch.stopall)
        patch.object(adapter, "ROOT", self.root).start()
        patch.dict(os.environ, self.pins).start()
        self.subject = adapter.AshenBrokerAdapter(True)
        self.values = {
            "department": "world_design", "expected_source_sha": self.source_sha,
            "expected_unity_sha": self.unity_sha,
            "issues": [{"number": 94, "state": "open", "title": "Caller-supplied test input",
                        "url": adapter.REPO + "/issues/94"}],
        }

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.source), *args],
                              capture_output=True, text=True, check=True).stdout

    def assert_rejected_before_source_execution(self):
        real_run = subprocess.run

        def guarded_run(command, **kwargs):
            if command[0] != "git":
                self.fail("An unverified source was executed before independent Git readback")
            return real_run(command, **kwargs)

        with patch.object(adapter.subprocess, "run", side_effect=guarded_run):
            with self.assertRaisesRegex(ValueError, "ASHEN_SOURCE_READBACK_MISMATCH"):
                self.subject.advice(self.values)
        self.assertEqual([self.source], list(self.root.iterdir()))

    def test_clean_pinned_source_passes_independent_readback(self):
        result = self.subject._config(self.source_sha, self.unity_sha)
        self.assertEqual((self.source, self.source_sha, self.unity_sha,
                          self.pins["SOVEREIGN_MCP_ASHEN_IMAGE_ID"]), result)

    def test_changed_source_head_fails_before_bridge_execution(self):
        self.git("commit", "--quiet", "--allow-empty", "-m", "Later unrelated source")
        self.assert_rejected_before_source_execution()

    def test_dirty_source_fails_before_bridge_execution(self):
        self.catalog.write_text(self.catalog.read_text() + "\n")
        self.assert_rejected_before_source_execution()

    def test_wrong_remote_fails_before_bridge_execution(self):
        self.git("remote", "set-url", "origin", "https://example.invalid/untrusted/source")
        self.assert_rejected_before_source_execution()

    def test_owner_denial_precedes_source_access(self):
        with patch.object(adapter.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "ASHEN_OWNER_REQUIRED"):
                adapter.AshenBrokerAdapter(False).advice(self.values)
        run.assert_not_called()

    def test_adapter_timeout_allows_external_process_cleanup(self):
        marker = self.root / "external-cleanup-observed"
        bridge = self.source / "Tools/Director/neural_hub/director_bridge.py"
        bridge.parent.mkdir()
        bridge.write_text(
            "# Explicit external process fixture, not runtime evidence.\n"
            "import signal, time\nfrom pathlib import Path\n"
            "def cancel(*_):\n    raise RuntimeError('external process cancelled')\n"
            "signal.signal(signal.SIGTERM, cancel)\n"
            "try:\n    time.sleep(30)\n"
            "finally:\n    Path(" + repr(str(marker)) + ").write_text('external cleanup')\n"
        )
        self.git("add", ".")
        self.git("commit", "--quiet", "-m", "Add external cancellation fixture")
        self.source_sha = self.git("rev-parse", "HEAD").strip()
        self.values["expected_source_sha"] = self.source_sha
        real_run = subprocess.run

        def shorten_external_timeout(command, **kwargs):
            if command[0] == sys.executable:
                kwargs["timeout"] = 1
            return real_run(command, **kwargs)

        with patch.dict(os.environ, {"SOVEREIGN_MCP_ASHEN_SOURCE_SHA": self.source_sha}), \
                patch.object(adapter, "BRIDGE_TIMEOUT_SECONDS", 1, create=True), \
                patch.object(adapter, "BRIDGE_CLEANUP_GRACE_SECONDS", 1, create=True), \
                patch.object(adapter.subprocess, "run", side_effect=shorten_external_timeout):
            with self.assertRaises((RuntimeError, subprocess.TimeoutExpired)):
                self.subject.advice(self.values)
        self.assertTrue(marker.exists(), "Adapter timeout prevented the external process finally cleanup")
        self.assertEqual("external cleanup", marker.read_text())

    def external_advisory_result(self, command):
        """Explicit bridge output fixture; it makes no runtime verification claim."""
        issue_path = Path(command[command.index("--issues-file") + 1])
        department = command[command.index("--department") + 1]
        result = {
            "status": "ADVISORY_ONLY", "execution": "NONE",
            "sourceRevisionClaim": self.source_sha, "unityWorktreeShaVerified": self.unity_sha,
            "department": department, "runtimeVerified": False, "unityRuntimeVerified": False,
            "issueDigest": hashlib.sha256(issue_path.read_bytes()).hexdigest(),
            "snapshotId": "d" * 64, "advisorStatus": "ABSTAIN", "proposal": None,
        }
        return subprocess.CompletedProcess(command, 0, json.dumps(result).encode(), b"")

    def test_repeated_advice_cleans_inputs_and_preserves_source_readback(self):
        paths = []

        def external_bridge(command, **_kwargs):
            paths.append(Path(command[command.index("--issues-file") + 1]))
            return self.external_advisory_result(command)

        with patch.object(adapter, "run_bridge", side_effect=external_bridge):
            first = self.subject.advice(self.values)
            second = self.subject.advice(self.values)
        self.assertEqual(first, second)
        self.assertEqual(2, len(set(paths)))
        self.assertTrue(all(not path.exists() for path in paths))
        self.assertEqual("", self.git("status", "--porcelain"))

    def select_reference(self, project_version, catalog_version):
        self.version_file.write_text(f"m_EditorVersion: {project_version}\n")
        self.catalog.write_text(json.dumps({
            "unity": catalog_version, "departments": [{"id": "world_design"}],
        }))
        self.git("add", ".")
        self.git("commit", "--quiet", "-m", "Change exact source version fixture")
        self.source_sha = self.git("rev-parse", "HEAD").strip()
        self.values["expected_source_sha"] = self.source_sha

    def test_67_same_catalog_and_source_pin_is_read_only(self):
        self.select_reference("6000.7.1f1", "6000.7.1f1")
        with patch.dict(os.environ, {"SOVEREIGN_MCP_ASHEN_SOURCE_SHA": self.source_sha}), \
                patch.object(adapter, "run_bridge", side_effect=lambda command, **kw: self.external_advisory_result(command)):
            r = self.subject.advice(self.values)
        self.assertEqual("ADVISORY_ONLY", r["status"])
        self.assertFalse(r["result"]["runtimeVerified"])
        self.assertEqual("6000.7.1f1",r["unityEditorVersion"])

    def test_mixed_source_and_catalog_pins_reject_before_execution(self):
        self.select_reference("6000.7.1f1", "6000.6.8f1")
        with patch.dict(os.environ, {"SOVEREIGN_MCP_ASHEN_SOURCE_SHA": self.source_sha}), \
                patch.object(adapter, "run_bridge") as bridge:
            with self.assertRaisesRegex(ValueError, "ASHEN_UNITY_PIN_MISMATCH"):
                self.subject.advice(self.values)
            bridge.assert_not_called()

    def test_unsupported_editor_version_rejects_before_execution(self):
        self.select_reference("7000.0.0b2", "7000.0.0b2")
        with patch.dict(os.environ, {"SOVEREIGN_MCP_ASHEN_SOURCE_SHA": self.source_sha}), \
                patch.object(adapter, "run_bridge") as bridge:
            with self.assertRaisesRegex(ValueError, "ASHEN_UNITY_PIN_MISMATCH"):
                self.subject.advice(self.values)
            bridge.assert_not_called()

    def status_fixture(self, reported, committed, dirty_version=False):
        real_run, real_resolve = subprocess.run, Path.resolve
        project = Path("/var/lib/unityarpg/workspaces/external-adapter-test-fixture")
        def external_process(command, **kwargs):
            if command[0] == "git":
                return real_run(command, **kwargs)
            self.assertEqual(["runuser", "-u", "unityarpg", "--"], command[:4])
            if command[4] == "git":
                if command[-2:] == ["rev-parse", "HEAD"]: result = self.unity_sha
                elif command[-3:] == ["remote", "get-url", "origin"]: result = adapter.REPO
                elif command[-2:] == ["show", f"{self.unity_sha}:ProjectSettings/ProjectVersion.txt"]:
                    result = f"m_EditorVersion: {committed}\n"
                else:
                    self.assertIn("--porcelain=v1", command)
                    result = " M ProjectSettings/ProjectVersion.txt\n" if dirty_version else ""
                return subprocess.CompletedProcess(command, 0, result.encode(), b"")
            self.assertEqual("project_status", command[-1])
            result = {"ok":True,"action":"project_status","data":{
                "source_commit_sha":self.unity_sha,"unity_version":reported,
                "project_root":str(project),"tracked_changes":[],"untracked_game_inputs":[]}}
            return subprocess.CompletedProcess(command,0,json.dumps(result).encode(),b"")
        def resolve(path, **kwargs):
            return project if path == project else real_resolve(path, **kwargs)
        with patch.dict(os.environ, {"SOVEREIGN_MCP_ASHEN_SOURCE_SHA":self.source_sha}), \
                patch.object(adapter.subprocess,"run",side_effect=external_process), \
                patch.object(Path,"resolve",autospec=True,side_effect=resolve):
            return self.subject.status({"expected_source_sha":self.source_sha,"expected_unity_sha":self.unity_sha})

    def test_67_status_matches_independently_read_source_and_project_pin(self):
        self.select_reference("6000.7.1f1", "6000.7.1f1")
        result = self.status_fixture("6000.7.1f1", "6000.7.1f1")
        self.assertEqual("6000.7.1f1",result["unityEditorVersion"])
        self.assertFalse(result["runtimeVerified"])
        self.assertEqual("NONE",result["execution"])

    def test_67_status_rejects_lying_director_pin(self):
        self.select_reference("6000.7.1f1", "6000.7.1f1")
        with self.assertRaisesRegex(ValueError,"ASHEN_UNITY_PIN_MISMATCH"):
            self.status_fixture("6000.7.1f1", "6000.6.8f1")

    def test_status_rejects_dirty_project_pin(self):
        with self.assertRaisesRegex(ValueError,"ASHEN_UNITY_PIN_MISMATCH"):
            self.status_fixture("6000.6.8f1", "6000.6.8f1",dirty_version=True)

    def test_pin_parser_rejects_missing_duplicate_and_future_beta(self):
        for raw in (b"", b"m_EditorVersion: 7000.0.0b2\n", b"m_EditorVersion: 6000.6.8f1\nm_EditorVersion: 6000.7.1f1\n", b"m_EditorVersion: 6000.7.1f1\xff"):
            with self.subTest(raw=raw),self.assertRaisesRegex(ValueError,"ASHEN_UNITY_PIN_MISMATCH"):
                adapter.editor_pin_from_bytes(raw)

    def test_insufficient_cleanup_budget_rejects_before_launch(self):
        with patch.object(adapter, "run_bridge") as launch:
            with self.assertRaisesRegex(RuntimeError, "ASHEN_OPERATION_TIMEOUT"):
                self.subject.advice(self.values, deadline=time.monotonic() + 30)
        launch.assert_not_called()
        self.assertEqual([self.source], list(self.root.iterdir()))

    def test_consult_shares_budget_and_never_starts_remaining_advisers_after_timeout(self):
        departments = ["world_design", "combat_design", "lore"]
        self.catalog.write_text(json.dumps({
            "unity": "6000.6.8f1", "departments": [{"id": name} for name in departments],
        }))
        self.git("add", ".")
        self.git("commit", "--quiet", "-m", "Three external advisory fixtures")
        self.source_sha = self.git("rev-parse", "HEAD").strip()
        values = {**self.values, "expected_source_sha": self.source_sha,
                  "departments": departments, "full_council": False}
        del values["department"]
        # A controlled operational clock, never a game or simulation clock.
        clock = [100.0]
        launches = []
        project = Path("/var/lib/unityarpg/workspaces/external-adapter-test-fixture")
        real_run, real_resolve = subprocess.run, Path.resolve

        def external_process(command, **kwargs):
            if command[0] == "git":
                return real_run(command, **kwargs)
            self.assertEqual(["runuser", "-u", "unityarpg", "--"], command[:4])
            if command[4] == "git":
                if command[-2:] == ["rev-parse", "HEAD"]:
                    result = self.unity_sha
                elif command[-3:] == ["remote", "get-url", "origin"]:
                    result = adapter.REPO
                elif command[-2:] == ["show", f"{self.unity_sha}:ProjectSettings/ProjectVersion.txt"]:
                    result = "m_EditorVersion: 6000.6.8f1\n"
                else:
                    self.assertIn("--porcelain=v1", command)
                    result = ""
                return subprocess.CompletedProcess(command, 0, result.encode(), b"")
            self.assertEqual("project_status", command[-1])
            result = {"ok": True, "action": "project_status", "data": {
                "source_commit_sha": self.unity_sha, "unity_version": "6000.6.8f1",
                "project_root": str(project), "tracked_changes": [], "untracked_game_inputs": [],
            }}
            return subprocess.CompletedProcess(command, 0, json.dumps(result).encode(), b"")

        def external_bridge(command, **kwargs):
            launches.append((command[command.index("--department") + 1], kwargs))
            if len(launches) == 1:
                clock[0] += 90
                return self.external_advisory_result(command)
            clock[0] += kwargs["timeout"] + kwargs["cleanup_grace"]
            raise RuntimeError("ASHEN_BRIDGE_TIMEOUT")

        def external_path_resolve(path, **kwargs):
            return project if path == project else real_resolve(path, **kwargs)

        with patch.dict(os.environ, {"SOVEREIGN_MCP_ASHEN_SOURCE_SHA": self.source_sha}), \
                patch.object(adapter, "time", SimpleNamespace(monotonic=lambda: clock[0])), \
                patch.object(adapter.subprocess, "run", side_effect=external_process), \
                patch.object(Path, "resolve", autospec=True, side_effect=external_path_resolve), \
                patch.object(adapter, "run_bridge", side_effect=external_bridge):
            with self.assertRaisesRegex(RuntimeError, "ASHEN_BRIDGE_TIMEOUT"):
                self.subject.consult(values)
        self.assertEqual(["world_design", "combat_design"], [name for name, _ in launches])
        self.assertEqual(100, launches[0][1]["timeout"])
        self.assertEqual(45, launches[1][1]["timeout"])
        self.assertEqual(270, clock[0])
        self.assertEqual([self.source], list(self.root.iterdir()))


class BridgeCancellation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def script(self, text):
        path = self.root / "external_process_fixture.py"
        path.write_text(text)
        return [sys.executable, str(path)]

    def test_bounded_process_returns_actual_streams_and_exit_code(self):
        result = adapter.run_bridge(self.script(
            "import sys\nprint('external stdout')\nprint('external stderr', file=sys.stderr)\n"
        ), timeout=3, cleanup_grace=1)
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"external stdout\n", result.stdout)
        self.assertEqual(b"external stderr\n", result.stderr)

    def test_timeout_allows_canonical_process_finally_cleanup(self):
        marker = self.root / "cleanup-observed"
        command = self.script(
            "import signal, time\nfrom pathlib import Path\n"
            "def cancel(*_):\n    raise RuntimeError('external process cancelled')\n"
            "signal.signal(signal.SIGTERM, cancel)\n"
            "try:\n    time.sleep(30)\n"
            "finally:\n    Path(" + repr(str(marker)) + ").write_text('external cleanup')\n"
        )
        with self.assertRaisesRegex(RuntimeError, "ASHEN_BRIDGE_TIMEOUT"):
            adapter.run_bridge(command, timeout=1, cleanup_grace=1)
        self.assertEqual("external cleanup", marker.read_text())

    def test_uncooperative_process_is_killed_and_cleanup_is_not_claimed(self):
        pid_file = self.root / "process-pid"
        command = self.script(
            "import os, signal, time\nfrom pathlib import Path\n"
            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            "Path(" + repr(str(pid_file)) + ").write_text(str(os.getpid()))\n"
            "time.sleep(30)\n"
        )
        started = time.monotonic()
        with self.assertRaisesRegex(RuntimeError, "ASHEN_BRIDGE_CLEANUP_UNVERIFIED"):
            adapter.run_bridge(command, timeout=1, cleanup_grace=0.2)
        self.assertLess(time.monotonic() - started, 5)
        with self.assertRaises(ProcessLookupError):
            os.kill(int(pid_file.read_text()), 0)

    def test_output_limit_is_a_failure_even_if_external_process_exits_zero(self):
        command = self.script("import sys\nsys.stdout.write('x' * 262145)\nsys.stdout.flush()\n")
        with self.assertRaisesRegex(RuntimeError, "ASHEN_BRIDGE_OUTPUT_LIMIT"):
            adapter.run_bridge(command, timeout=3, cleanup_grace=1)


if __name__ == "__main__":
    unittest.main()
