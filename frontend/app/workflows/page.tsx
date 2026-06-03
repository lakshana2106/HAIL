import React from 'react';
import { apiGet } from '@/lib/api';
import WorkflowsClient, { WorkflowOut, LatestWorkflowOut, WorkflowNode } from './WorkflowsClient';

type ApiListResponse<T> = {
  data: T[];
  meta?: { total?: number };
};

function durationMs(startedAt: unknown, completedAt: unknown): number | null {
  if (!startedAt || !completedAt || typeof startedAt !== 'string' || typeof completedAt !== 'string') return null;
  const s = new Date(startedAt).getTime();
  const c = new Date(completedAt).getTime();
  if (Number.isNaN(s) || Number.isNaN(c)) return null;
  return Math.max(0, c - s);
}

function statusBucket(status: unknown): string {
  if (typeof status !== 'string') return 'unknown';
  const s = status.toLowerCase();
  if (s.includes('success')) return 'success';
  if (s.includes('fail')) return 'failed';
  return s;
}

function formatDate(isoLike: unknown): string {
  if (!isoLike || typeof isoLike !== 'string') return '';
  const d = new Date(isoLike);
  if (Number.isNaN(d.getTime())) return isoLike;
  return d.toLocaleString();
}

function mapNodeStatusToKey(status?: string): string {
  const s = (status || '').toString().toLowerCase();
  if (s.includes('success')) return 'success';
  if (s.includes('fail')) return 'failed';
  if (s.includes('running')) return 'running';
  return 'pending';
}

export default async function WorkflowsPage() {
  let history: WorkflowOut[] = [];
  let latest: LatestWorkflowOut | null = null;
  let error: string | null = null;

  try {
    const [listRes, latestRes] = await Promise.all([
      apiGet<ApiListResponse<WorkflowOut>>('/api/workflows?limit=200&offset=0'),
      apiGet<any>('/api/workflows/latest'),
    ]);
    history = (listRes?.data || []) as WorkflowOut[];
    
    // Handle potential {data: ...} wrapping or direct object
    const rawLatest = (latestRes?.data || latestRes) as any;
    latest = rawLatest ? {
      status: rawLatest.status,
      execution_summary: rawLatest.execution_summary || (Array.isArray(rawLatest.execution_log) ? rawLatest.execution_log.slice(-1)[0] : rawLatest.execution_log),
      generated_report: rawLatest.generated_report || (rawLatest.generated_report_id ? { id: rawLatest.generated_report_id } : undefined),
    } : null;

  } catch (e) {
    error = e instanceof Error ? e.message : 'Failed to load workflows.';
  }

  if (error) {
    return (
      <main className="min-h-screen px-5 py-6 text-white lg:px-10">
        <div className="mx-auto max-w-7xl">
          <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
            <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
            <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-5xl">Workflows</h1>
            <p className="mt-4 text-sm text-slate-300">{error}</p>
          </header>
        </div>
      </main>
    );
  }

  const totalRuns = history.length;
  const successRuns = history.filter((w) => statusBucket(w.status) === 'success' || statusBucket(w.status) === 'completed').length;
  const failedRuns = history.filter((w) => statusBucket(w.status) === 'failed').length;

  const avgExecutionMs =
    history.length > 0
      ? Math.round(
          history.reduce((acc, w) => {
            const d = durationMs(w.started_at, w.completed_at);
            return acc + (d ?? 0);
          }, 0) / history.length,
        )
      : 0;

  const avgExecutionTime = avgExecutionMs ? `${Math.round(avgExecutionMs / 1000)}s` : '0s';
  const successRate = totalRuns ? Math.round((successRuns / totalRuns) * 100) : 0;

  // Computed derived datasets for the client
  const runsOverTime = (() => {
    const map: Record<string, { date: string; success: number; failed: number; total: number }> = {};
    for (const w of history) {
      const dKey = w.started_at ? formatDate(w.started_at).split(',')[0] : '';
      if (!dKey) continue;
      if (!map[dKey]) map[dKey] = { date: dKey, success: 0, failed: 0, total: 0 };
      map[dKey].total += 1;
      if (statusBucket(w.status) === 'success' || statusBucket(w.status) === 'completed') map[dKey].success += 1;
      if (statusBucket(w.status) === 'failed') map[dKey].failed += 1;
    }
    return Object.values(map)
      .sort((a, b) => (a.date < b.date ? -1 : 1))
      .map((x) => ({
        date: x.date,
        successRate: x.total ? Math.round((x.success / x.total) * 100) : 0,
        total: x.total,
      }));
  })();

  const agentFailureDist = (() => {
    const counts: Record<string, number> = {};
    for (const w of history) {
      const nodes: WorkflowNode[] = (w.nodes || []) as WorkflowNode[];
      for (const n of nodes) {
        const key = (n.agent_name || n.node_name || 'Unknown').toString();
        const st = mapNodeStatusToKey(n.status as any);
        if (st === 'failed') counts[key] = (counts[key] || 0) + 1;
      }
    }
    return Object.entries(counts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 8)
      .map(([agent, count]) => ({ agent, count }));
  })();

  return (
    <WorkflowsClient
      history={history}
      latest={latest}
      totalRuns={totalRuns}
      successRuns={successRuns}
      failedRuns={failedRuns}
      avgExecutionTime={avgExecutionTime}
      successRate={successRate}
      runsOverTime={runsOverTime}
      agentFailureDist={agentFailureDist}
    />
  );
}
