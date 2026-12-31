import {
  resolveSovereignAgentConfig,
  type SovereignAgentConfig,
} from '../../product/runtime/sovereignAgentRuntime';
import type { AgentMode, ExecutionMode, Skill } from '../types/domain';
import type { RestoredRepositoryRun } from './interface';
import {
  extractGitHubRepositoryUrl,
  SovereignProductionAdapter as SovereignProductionAdapterBase,
} from './production-adapter';

type JsonRecord = Record<string, unknown>;

function endpoint(baseUrl: string, route: string): string {
  return `${baseUrl.replace(/\/+$/, '')}/${route.replace(/^\/+/, '')}`;
}

function isRecord(value: unknown): value is JsonRecord {
  return typeof value === 'object' && value !== null;
}

function stringValue(value: unknown): string | undefined {
  return typeof value === 'string' && value.trim() ? value.trim() : undefined;
}

/** A repository POST can commit even if the caller times out. Never retry a write. */
function boundedFetch(fetcher: typeof fetch): typeof fetch {
  return (input, init) => {
    const isPost = init?.method === 'POST';
    const isStart = isPost && String(input).endsWith('/api/user/agent/repository/run');
    if (init?.signal || (isPost && !isStart)) return fetcher(input, init);
    const signal = AbortSignal.timeout(isStart ? 180_000 : 20_000);
    return fetcher(input, { ...init, signal });
  };
}

export class RepositoryRejected extends Error {
  constructor(readonly jobId: string, reason: string) {
    super(`Repository job ${jobId} rejected. ${reason}`);
  }
}

const RESUMABLE_REPOSITORY_STATUSES = new Set(['running', 'validating']);

function isResumableRepositoryRun(candidate: JsonRecord): boolean {
  const status = stringValue(candidate.status)?.toLowerCase();
  const workspaceId = stringValue(candidate.workspaceId);
  const executor = stringValue(candidate.executor);
  return Boolean(
    status
    && RESUMABLE_REPOSITORY_STATUSES.has(status)
    && workspaceId
    && executor === 'sovereign-local-runner',
  );
}

export function buildRepositoryBoundRunRequest(
  mission: string,
  agentMode: AgentMode = 'single',
  executionMode: ExecutionMode = 'free',
): JsonRecord {
  const normalizedMission = mission.trim();
  if (!normalizedMission) throw new Error('Mission text is required.');
  if (agentMode !== 'single') {
    throw new Error('The vNext Draft-PR path requires exactly one single agent.');
  }
  if (executionMode !== 'free' && executionMode !== 'paid') throw new Error('An explicit Free or Paid execution mode is required.');
  const explicitRepositoryUrl = extractGitHubRepositoryUrl(normalizedMission);
  return {
    mission: normalizedMission,
    mode: executionMode,
    agentMode: 'single',
    intentMode: 'repository_execution',
    repositoryBranch: 'main',
    ...(explicitRepositoryUrl ? { repositoryUrl: explicitRepositoryUrl } : {}),
  };
}

/**
 * The single vNext production adapter.
 *
 * It inherits the existing live HTTP truth boundary and narrows only mission
 * policy: this product surface is repository/Draft-PR first, so repository
 * capability comes from product/server context rather than from whether the user
 * repeats a GitHub URL in prose. An explicit GitHub URL remains a bounded target
 * override; otherwise the backend resolves its configured Sovereign repository.
 */
export class SovereignProductionAdapter extends SovereignProductionAdapterBase {
  private readonly repositoryConfig: SovereignAgentConfig;
  private readonly repositoryFetcher: typeof fetch;
  private readonly submitting = new Map<string, Promise<{ jobId: string }>>();

  constructor(
    fetcher: typeof fetch = globalThis.fetch.bind(globalThis),
    config: SovereignAgentConfig = resolveSovereignAgentConfig(),
  ) {
    const repositoryConfig = resolveSovereignAgentConfig({
      enabled: true,
      deploymentMode: 'sovereign-agent-backend',
      agentApiUrl: config.agentApiUrl,
    });
    const bounded = boundedFetch(fetcher);
    super(bounded, repositoryConfig);
    this.repositoryFetcher = bounded;
    this.repositoryConfig = repositoryConfig;
  }

  override async checkHealth(): Promise<{ status: string; latencyMs: number }> {
    if (!this.repositoryConfig.ready) return { status: 'blocked', latencyMs: 0 };
    const startedAt = performance.now();
    try {
      const response = await this.repositoryFetcher(
        endpoint(this.repositoryConfig.agentApiUrl, '/api/user/agent/jobs?limit=1'),
        { method: 'GET', credentials: 'include', headers: { Accept: 'application/json' }, cache: 'no-store' },
      );
      return {
        status: response.ok ? 'ready' : 'blocked',
        latencyMs: Math.round(performance.now() - startedAt),
      };
    } catch {
      return { status: 'blocked', latencyMs: Math.round(performance.now() - startedAt) };
    }
  }

  override async getSkills(): Promise<Skill[]> {
    const readback = await this.getControlSurface();
    if (readback.agentReadbackState !== 'live') throw new Error(readback.agentBlocker || 'Agent readback unavailable.');
    return readback.agents.map(agent => ({ id: agent.id, name: agent.name, description: agent.description, source: 'core' }));
  }

  async restoreLatestRepositoryRun(): Promise<RestoredRepositoryRun | null> {
    if (!this.repositoryConfig.ready) return null;
    const response = await this.repositoryFetcher(
      endpoint(this.repositoryConfig.agentApiUrl, '/api/user/agent/jobs?limit=20'),
      {
        method: 'GET',
        credentials: 'include',
        headers: { Accept: 'application/json' },
        cache: 'no-store',
      },
    );
    if (!response.ok) {
      throw new Error(`Repository session readback failed with HTTP ${response.status}.`);
    }
    const body: unknown = await response.json().catch(() => null);
    if (!isRecord(body) || !Array.isArray(body.jobs)) {
      throw new Error('Repository session readback returned an invalid jobs payload.');
    }
    for (const candidate of body.jobs) {
      if (!isRecord(candidate)) continue;
      const jobId = stringValue(candidate.jobId);
      const repoUrl = stringValue(candidate.repoUrl);
      if (!jobId || !repoUrl || !isResumableRepositoryRun(candidate)) continue;
      return {
        jobId,
        mission: stringValue(candidate.mission),
        status: stringValue(candidate.status),
        repoUrl,
        branch: stringValue(candidate.branch),
      };
    }
    return null;
  }

  override async runSingleAgent(
    prompt: string,
    _toolchains: string[] = [],
    _activeSkillIds: string[] = [],
    executionMode: ExecutionMode = 'free',
  ): Promise<{ jobId: string }> {
    if (!this.repositoryConfig.ready) throw new Error(this.repositoryConfig.reason);
    const payload = buildRepositoryBoundRunRequest(prompt, 'single', executionMode);
    const body = JSON.stringify(payload);
    const active = this.submitting.get(body);
    if (active) return active;
    const pending = this.submitOnce(body).catch((error: unknown) => {
      if (error instanceof Error && (error.name === 'TimeoutError' || error.name === 'AbortError')) {
        throw new Error('Submission timed out. The job state is unknown. Check the persisted jobs before sending again.');
      }
      throw error;
    });
    this.submitting.set(body, pending);
    try {
      return await pending;
    } finally {
      this.submitting.delete(body);
    }
  }

  private async submitOnce(request: string): Promise<{ jobId: string }> {
    const response = await this.repositoryFetcher(
      endpoint(this.repositoryConfig.agentApiUrl, '/api/user/agent/repository/run'),
      {
        method: 'POST',
        credentials: 'include',
        headers: {
          Accept: 'application/json',
          'Content-Type': 'application/json',
        },
        body: request,
      },
    );
    const body: unknown = await response.json().catch((error: unknown) => {
      if (error instanceof SyntaxError) return null;
      throw error;
    });
    const record = isRecord(body) ? body : {};
    const nestedJob = isRecord(record.job) ? record.job : undefined;
    const outerId = stringValue(record.jobId);
    const innerId = stringValue(nestedJob?.jobId);
    if (outerId && innerId && outerId !== innerId) throw new Error('Repository job identity mismatch.');
    const jobId = outerId || innerId;
    const status = stringValue(nestedJob?.status)?.toLowerCase();
    const reason = stringValue(nestedJob?.blocker) || stringValue(record.reason)
      || stringValue(record.error) || stringValue(record.blocker)
      || `Repository response HTTP ${response.status} (${status ?? 'unknown state'}).`;
    if (!jobId || !/^agent-[A-Za-z0-9._-]{1,120}$/.test(jobId)) throw new Error(reason);
    if (status === 'blocked' || status === 'failed') throw new RepositoryRejected(jobId, reason);
    if (!response.ok || record.ok === false || (response.status !== 202 && record.ok !== true)) {
      throw new Error(reason);
    }
    if (status && !['queued', 'provisioning', 'running', 'waiting-for-user', 'validating', 'completed'].includes(status)) {
      throw new Error('Unrecognized repository job state. Check the persisted job before sending again.');
    }
    return { jobId };
  }
}
