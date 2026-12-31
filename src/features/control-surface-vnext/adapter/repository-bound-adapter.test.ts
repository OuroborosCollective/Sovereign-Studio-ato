import { describe, expect, it, vi } from 'vitest';
import { buildRepositoryBoundRunRequest, SovereignProductionAdapter } from './repository-bound-adapter';
import type { SovereignAgentConfig } from '../../product/runtime/sovereignAgentRuntime';

describe('vNext repository-bound Draft-PR mission contract', () => {
  it('dispatches an explicit Paid selection to the same guarded repository endpoint without changing the Free default', async () => {
    const fetcher = vi.fn(async (_url: RequestInfo | URL, _init?: RequestInit) => new Response(JSON.stringify({ jobId: 'agent-paid-real' }), { status: 202 }));
    const adapter = new SovereignProductionAdapter(fetcher, { enabled: true, deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test', ready: true, reason: 'ready' });
    await adapter.runSingleAgent('Create Testgb.', [], [], 'paid');
    expect(JSON.parse(String(fetcher.mock.calls[0][1]?.body))).toMatchObject({ mode: 'paid', agentMode: 'single', intentMode: 'repository_execution' });
    expect(buildRepositoryBoundRunRequest('Create Testgb.').mode).toBe('free');
    expect(fetcher.mock.calls[0][0]).toBe('https://agent.example.test/api/user/agent/repository/run');
    expect(fetcher).toHaveBeenCalledTimes(1);
  });
  it('sends Abort to the bound backend job and preserves a truthful cancellation rejection', async () => {
    const reason = 'Cancellation is not supported by the connected Agent Zero task contract. The job remains active; no stop was confirmed.';
    const fetcher = vi.fn(async (_url: RequestInfo | URL, _init?: RequestInit) => new Response(JSON.stringify({
      ok: false, blocker: 'AGENT_ZERO_A2A_CANCEL_NOT_PROVEN', error: reason,
    }), { status: 409 }));
    const adapter = new SovereignProductionAdapter(fetcher as typeof fetch, {
      enabled: true, deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test', ready: true, reason: 'ready',
    });

    await expect(adapter.abortJob('agent-cancel-test')).rejects.toThrow(reason);
    expect(fetcher).toHaveBeenCalledTimes(1);
    expect(fetcher.mock.calls[0][0]).toBe('https://agent.example.test/api/user/agent/jobs/agent-cancel-test/cancel');
    expect(fetcher.mock.calls[0][1]).toMatchObject({ method: 'POST', credentials: 'include' });
  });

  it('keeps a normal repository instruction in repository execution even without a GitHub URL', () => {
    expect(buildRepositoryBoundRunRequest('Please add the repository readme a smiley like this :)')).toEqual({
      mission: 'Please add the repository readme a smiley like this :)',
      mode: 'free',
      agentMode: 'single',
      intentMode: 'repository_execution',
      repositoryBranch: 'main',
    });
  });

  it('keeps an explicit GitHub repository URL as a bounded target override', () => {
    expect(buildRepositoryBoundRunRequest(
      'Ändere README.md in https://github.com/OuroborosCollective/Sovereign-Studio-ato.',
    )).toEqual({
      mission: 'Ändere README.md in https://github.com/OuroborosCollective/Sovereign-Studio-ato.',
      mode: 'free',
      agentMode: 'single',
      intentMode: 'repository_execution',
      repositoryUrl: 'https://github.com/OuroborosCollective/Sovereign-Studio-ato',
      repositoryBranch: 'main',
    });
  });

  it('fails closed instead of silently enabling swarm on the Draft-PR-first path', () => {
    expect(() => buildRepositoryBoundRunRequest('Ändere README.md.', 'swarm')).toThrow(/single agent/i);
  });

  it('defaults the vNext adapter to the real browser origin without an external agent host', async () => {
    vi.stubGlobal('window', { location: { origin: 'https://knd.arelorian.de' } });
    const fetcher = vi.fn(async (_url: RequestInfo | URL) => new Response(JSON.stringify({
      ok: true,
      jobId: 'agent-same-origin-1',
      job: { jobId: 'agent-same-origin-1' },
    }), { status: 202 }));
    const adapter = new SovereignProductionAdapter(fetcher as typeof fetch);

    await expect(adapter.runSingleAgent('Prüfe den aktuellen Build.')).resolves.toEqual({ jobId: 'agent-same-origin-1' });
    expect(fetcher).toHaveBeenCalledWith('https://knd.arelorian.de/api/user/agent/repository/run', expect.objectContaining({
      method: 'POST',
      credentials: 'include',
    }));
  });

  it('starts the vNext mission through the dedicated repository endpoint and returns the persisted job id', async () => {
    const config: SovereignAgentConfig = {
      enabled: true,
      deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test',
      ready: true,
      reason: 'ready',
    };
    const fetcher = vi.fn(async (_url: RequestInfo | URL, _init?: RequestInit) => new Response(JSON.stringify({
      ok: true,
      jobId: 'agent-repository-1',
      job: { jobId: 'agent-repository-1' },
    }), { status: 202 }));
    const adapter = new SovereignProductionAdapter(fetcher as unknown as typeof fetch, config);

    const accepted = await adapter.runSingleAgent('Ändere README.md.', [], []);

    expect(accepted).toEqual({ jobId: 'agent-repository-1' });
    expect(fetcher).toHaveBeenCalledTimes(1);
    expect(fetcher.mock.calls[0][0]).toBe('https://agent.example.test/api/user/agent/repository/run');
    const init = fetcher.mock.calls[0][1] as RequestInit;
    expect(JSON.parse(String(init.body))).toEqual({
      mission: 'Ändere README.md.',
      mode: 'free',
      agentMode: 'single',
      intentMode: 'repository_execution',
      repositoryBranch: 'main',
    });
  });

  it('restores the newest persisted repository job through authenticated backend readback without dispatching a replacement run', async () => {
    const config: SovereignAgentConfig = {
      enabled: true,
      deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test',
      ready: true,
      reason: 'ready',
    };
    const fetcher = vi.fn(async (_url: RequestInfo | URL, init?: RequestInit) => new Response(JSON.stringify({
      jobs: [
        {
          jobId: 'agent-unrelated-latest',
          mission: 'Non-repository background work.',
          status: 'running',
          repoUrl: null,
          branch: null,
        },
        {
          jobId: 'agent-persisted-latest',
          mission: 'Fix the persisted run.',
          status: 'running',
          repoUrl: 'https://github.com/OuroborosCollective/Sovereign-Studio-ato',
          branch: 'main',
          workspaceId: 'agent-persisted-latest',
          executor: 'sovereign-local-runner',
        },
      ],
      total: 2,
    }), { status: init?.method === 'POST' ? 500 : 200 }));
    const adapter = new SovereignProductionAdapter(fetcher as unknown as typeof fetch, config);

    await expect(adapter.restoreLatestRepositoryRun()).resolves.toEqual({
      jobId: 'agent-persisted-latest',
      mission: 'Fix the persisted run.',
      status: 'running',
      repoUrl: 'https://github.com/OuroborosCollective/Sovereign-Studio-ato',
      branch: 'main',
    });

    expect(fetcher).toHaveBeenCalledTimes(1);
    expect(fetcher.mock.calls[0][0]).toBe('https://agent.example.test/api/user/agent/jobs?limit=20');
    expect((fetcher.mock.calls[0][1] as RequestInit).method).toBe('GET');
    expect((fetcher.mock.calls[0][1] as RequestInit).credentials).toBe('include');
  });

  it('skips a stale pre-A2A running clone instead of locking the composer after reload', async () => {
    const config: SovereignAgentConfig = {
      enabled: true,
      deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test',
      ready: true,
      reason: 'ready',
    };
    const fetcher = vi.fn(async () => new Response(JSON.stringify({
      jobs: [
        {
          jobId: 'agent-zombie',
          mission: 'Old mission that never reached Agent Zero.',
          status: 'running',
          repoUrl: 'https://github.com/OuroborosCollective/Sovereign-Studio-ato',
          branch: 'main',
          workspaceId: 'agent-zombie',
          externalRef: null,
          events: [
            { stage: 'agent_job_created', level: 'success', at: 1 },
            { stage: 'workspace_created', level: 'success', at: 2 },
            { stage: 'repo_clone_completed', level: 'success', at: 3 },
          ],
        },
      ],
      total: 1,
    }), { status: 200 }));
    const adapter = new SovereignProductionAdapter(fetcher as unknown as typeof fetch, config);

    await expect(adapter.restoreLatestRepositoryRun()).resolves.toBeNull();
  });

  it('skips terminal history and restores the next genuinely bound active repository run', async () => {
    const config: SovereignAgentConfig = {
      enabled: true,
      deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test',
      ready: true,
      reason: 'ready',
    };
    const fetcher = vi.fn(async () => new Response(JSON.stringify({
      jobs: [
        {
          jobId: 'agent-failed-latest',
          mission: 'Already failed.',
          status: 'failed',
          repoUrl: 'https://github.com/OuroborosCollective/Sovereign-Studio-ato',
          branch: 'main',
          workspaceId: 'agent-failed-latest',
          executor: 'sovereign-local-runner',
        },
        {
          jobId: 'agent-active',
          mission: 'Resume this real A2A run.',
          status: 'validating',
          repoUrl: 'https://github.com/OuroborosCollective/Sovereign-Studio-ato',
          branch: 'main',
          workspaceId: 'agent-active',
          executor: 'sovereign-local-runner',
        },
      ],
      total: 2,
    }), { status: 200 }));
    const adapter = new SovereignProductionAdapter(fetcher as unknown as typeof fetch, config);

    await expect(adapter.restoreLatestRepositoryRun()).resolves.toEqual({
      jobId: 'agent-active',
      mission: 'Resume this real A2A run.',
      status: 'validating',
      repoUrl: 'https://github.com/OuroborosCollective/Sovereign-Studio-ato',
      branch: 'main',
    });
  });

  it('fails closed when persisted repository job readback is malformed', async () => {
    const config: SovereignAgentConfig = {
      enabled: true,
      deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test',
      ready: true,
      reason: 'ready',
    };
    const fetcher = vi.fn(async () => new Response(JSON.stringify({ jobs: 'not-an-array' }), { status: 200 }));
    const adapter = new SovereignProductionAdapter(fetcher as unknown as typeof fetch, config);

    await expect(adapter.restoreLatestRepositoryRun()).rejects.toThrow(/invalid jobs payload/i);
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it('checks vNext health through neutral jobs and does not read the Swarm manifest', async () => {
    const config: SovereignAgentConfig = {
      enabled: true,
      deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: 'https://agent.example.test',
      ready: true,
      reason: 'ready',
    };
    const fetcher = vi.fn(async (_url: RequestInfo | URL, _init?: RequestInit) => new Response(JSON.stringify({ jobs: [], total: 0 }), { status: 200 }));
    const adapter = new SovereignProductionAdapter(fetcher as unknown as typeof fetch, config);

    const health = await adapter.checkHealth();

    expect(health.status).toBe('ready');
    expect(fetcher.mock.calls[0][0]).toBe('https://agent.example.test/api/user/agent/jobs?limit=1');
    expect(String(fetcher.mock.calls[0][0])).not.toContain('/swarm/');
    await expect(adapter.getSkills()).rejects.toThrow('Control surface readback schema or job binding is invalid.');
    expect(fetcher.mock.calls[1][0]).toBe('https://agent.example.test/api/user/agent/control-surface');
  });
});

describe('repository admission readback', () => {
  const config: SovereignAgentConfig = {
    enabled: true, deploymentMode: 'sovereign-agent-backend',
    agentApiUrl: 'https://agent.example.test', ready: true, reason: 'ready',
  };

  it.each([409, 200])('does not present a persisted rejection as accepted (HTTP %s)', async status => {
    const fetcher = vi.fn(async () => new Response(JSON.stringify({
      ok: false, jobId: 'agent-blocked', job: {
        jobId: 'agent-blocked', status: 'blocked', blocker: 'MIHA_REPOSITORY_REVISION_MISMATCH',
      },
    }), { status }));
    await expect(new SovereignProductionAdapter(fetcher, config).runSingleAgent('Review.'))
      .rejects.toThrow(/agent-blocked.*MIHA_REPOSITORY_REVISION_MISMATCH/);
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it('rejects a response pointing to two different jobs', async () => {
    const fetcher = async () => new Response(JSON.stringify({
      jobId: 'agent-first', job: { jobId: 'agent-second' },
    }), { status: 202 });
    await expect(new SovereignProductionAdapter(fetcher, config).runSingleAgent('Review.'))
      .rejects.toThrow(/identity/i);
  });

  it('does not turn a readback for another job into progress', async () => {
    const fetcher = vi.fn(async () => new Response(JSON.stringify({
      job: { jobId: 'agent-other', status: 'running', events: [], changedFiles: [] },
    })));
    await expect(new SovereignProductionAdapter(fetcher, config).getJob('agent-requested'))
      .rejects.toThrow(/identity/i);
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it('reports an ambiguous POST timeout to both callers without automatic replay', async () => {
    const fetcher = vi.fn(async (_url: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
      expect(init?.signal).toBeDefined();
      throw Object.assign(new Error('deadline'), { name: 'TimeoutError' });
    });
    const adapter = new SovereignProductionAdapter(fetcher, config);
    const results = await Promise.allSettled([adapter.runSingleAgent('Review.'), adapter.runSingleAgent('Review.')]);
    for (const result of results) {
      expect(result.status).toBe('rejected');
      if (result.status === 'rejected') expect(result.reason.message).toMatch(/state is unknown/);
    }
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it('rejects unknown job states even with a persisted id', async () => {
    const fetcher = async () => new Response(JSON.stringify({
      ok: true, jobId: 'agent-odd', job: { status: 'unknown' },
    }), { status: 202 });
    await expect(new SovereignProductionAdapter(fetcher, config).runSingleAgent('Review.'))
      .rejects.toThrow(/unrecognized/i);
  });

  it('keeps rapid duplicate submissions to a single POST', async () => {
    const fetcher = vi.fn(async () => new Response(JSON.stringify({ jobId: 'agent-once' }), { status: 202 }));
    const adapter = new SovereignProductionAdapter(fetcher, config);
    const first = adapter.runSingleAgent('Review.');
    const second = adapter.runSingleAgent('Review.');
    expect(await first).toEqual({ jobId: 'agent-once' });
    expect(await second).toEqual({ jobId: 'agent-once' });
    expect(fetcher).toHaveBeenCalledTimes(1);
  });
});
