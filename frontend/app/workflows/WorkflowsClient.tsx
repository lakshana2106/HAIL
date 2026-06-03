'use client';

import React, { useMemo, useState } from 'react';
import {
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  BarChart,
  Bar,
  Cell,
  LineChart,
  Line,
} from 'recharts';
import { AlertTriangle, Info, Search, X } from 'lucide-react';
import { MetricCard } from '@/components/MetricCard';
import { SectionCard } from '@/components/SectionCard';
import { apiPost } from '@/lib/api';

export type WorkflowNodeStatus = 'pending' | 'running' | 'success' | 'failed' | string;

export type WorkflowNode = {
  agent_name?: string;
  node_name?: string;
  status?: WorkflowNodeStatus;
  completed_at?: string;
  started_at?: string;
  error?: string;
  [k: string]: unknown;
};

export type WorkflowExecutionOrderItem = {
  agent_name?: string;
  node_name?: string;
  status?: WorkflowNodeStatus;
  [k: string]: unknown;
};

export type WorkflowReportRef = {
  id?: string;
  [k: string]: unknown;
};

export type WorkflowOut = {
  id: string;
  status?: string;
  started_at?: string;
  completed_at?: string;
  generated_report_id?: string;
  report_id?: string;
  execution_summary?: string;
  nodes?: WorkflowNode[];
  agent_execution_order?: WorkflowExecutionOrderItem[];
  execution_log?: string[];
  execution_timeline?: Array<{ timestamp?: string; event?: string; [k: string]: unknown }>;
  generated_report?: WorkflowReportRef;
  [k: string]: unknown;
};

export type LatestWorkflowOut = {
  status?: string;
  execution_summary?: string;
  generated_report?: WorkflowReportRef;
  [k: string]: unknown;
};

function formatDate(isoLike: unknown): string {
  if (!isoLike || typeof isoLike !== 'string') return '';
  const d = new Date(isoLike);
  if (Number.isNaN(d.getTime())) return isoLike;
  return d.toLocaleString();
}

function statusBucket(status: unknown): string {
  if (typeof status !== 'string') return 'unknown';
  const s = status.toLowerCase();
  if (s.includes('success')) return 'success';
  if (s.includes('fail')) return 'failed';
  return s;
}

const nodeColor: Record<string, string> = {
  success: '#22c55e',
  failed: '#ef4444',
  running: '#0ea5e9',
  pending: '#94a3b8',
};

function mapNodeStatusToKey(status?: WorkflowNodeStatus): string {
  const s = (status || '').toString().toLowerCase();
  if (s.includes('success')) return 'success';
  if (s.includes('fail')) return 'failed';
  if (s.includes('running')) return 'running';
  return 'pending';
}

export default function WorkflowsClient({
  history,
  latest,
  totalRuns,
  successRuns,
  failedRuns,
  avgExecutionTime,
  successRate,
  runsOverTime,
  agentFailureDist,
}: {
  history: WorkflowOut[];
  latest: LatestWorkflowOut | null;
  totalRuns: number;
  successRuns: number;
  failedRuns: number;
  avgExecutionTime: string;
  successRate: number;
  runsOverTime: Array<{ date: string; successRate: number; total: number }>;
  agentFailureDist: Array<{ agent: string; count: number }>;
}) {

  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState<WorkflowOut | null>(null);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return history;
    return history.filter((w) => {
      const text = `${w.id} ${w.status || ''} ${w.generated_report_id || w.report_id || ''}`.toLowerCase();
      return text.includes(q);
    });
  }, [history, query]);

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
              <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-6xl">Workflow Orchestrator</h1>
              <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-300 lg:text-base">
                Execute and monitor multi-agent intelligence workflows end-to-end.
              </p>
            </div>
            <div className="grid gap-3 text-sm text-slate-200 lg:min-w-[320px]">
              <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Success Rate: {successRate}%</div>
              <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Avg Exec: {avgExecutionTime}</div>
            </div>
          </div>
        </header>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <MetricCard label="Total Workflow Runs" value={String(totalRuns)} tone="teal" delta="All executions" />
          <MetricCard label="Successful Runs" value={String(successRuns)} tone="slate" delta="Completed successfully" />
          <MetricCard label="Failed Runs" value={String(failedRuns)} tone="slate" delta="Needs investigation" />
          <MetricCard label="Average Execution Time" value={avgExecutionTime} tone="slate" delta="Across runs" />
        </div>

        <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
          <SectionCard title="Latest Workflow" eyebrow="Current status">
            {latest ? (
              <div className="space-y-3">
                <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                  <div className="text-xs uppercase tracking-[0.25em] text-slate-400">Status</div>
                  <div className="mt-1 text-sm text-white">{(latest.status || '—').toString()}</div>
                </div>
                <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                  <div className="text-xs uppercase tracking-[0.25em] text-slate-400">Execution Summary</div>
                  <div className="mt-1 text-sm text-slate-200">{(latest.execution_summary as any) || '—'}</div>
                </div>
                <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                  <div className="text-xs uppercase tracking-[0.25em] text-slate-400">Generated Report</div>
                  <div className="mt-1 text-sm text-slate-200">{latest.generated_report?.id || '—'}</div>
                </div>
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No workflows found.</div>
            )}
          </SectionCard>

          <SectionCard title="Agent Failure Distribution" eyebrow="Where failures cluster">
            {agentFailureDist.length ? (
              <div className="h-[320px] w-full">
                <ResponsiveContainer width="100%" height={320}>
                  <BarChart data={agentFailureDist} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="agent" tick={{ fill: '#94a3b8', fontSize: 11 }} interval={0} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <Tooltip contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }} />
                    <Bar dataKey="count" radius={[10, 10, 0, 0]}>
                      {agentFailureDist.map((_, idx) => (
                        <Cell key={idx} fill="#ef4444" />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No failure data.</div>
            )}
          </SectionCard>
        </div>

        <div className="grid gap-6 xl:grid-cols-[1.3fr_0.7fr]">
          <SectionCard title="Workflow Success Rate" eyebrow="Over time">
            {runsOverTime.length ? (
              <div className="h-[320px] w-full">
                <ResponsiveContainer width="100%" height={320}>
                  <LineChart data={runsOverTime.slice(-40)} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="date" tick={{ fill: '#94a3b8', fontSize: 11 }} hide={runsOverTime.length > 12} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <Tooltip contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }} />
                    <Line type="monotone" dataKey="successRate" stroke="#0ea5e9" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No time series data.</div>
            )}
          </SectionCard>

          <SectionCard title="Run New Workflow" eyebrow="Trigger orchestrator">
            <RunWorkflowButton onSuccess={(w) => setSelected(w)} />
            <div className="mt-4 text-sm text-slate-400">Exec uses backend POST /api/workflows/run</div>
          </SectionCard>
        </div>

        <SectionCard title="Workflow History" eyebrow="Search + inspect">
          <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search by workflow id or status"
                className="w-full rounded-2xl border border-white/10 bg-slate-950/30 px-10 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-teal-300/40"
              />
            </div>
            <div className="text-sm text-slate-400">Showing {filtered.length} runs</div>
          </div>

          {filtered.length ? (
            <div className="overflow-hidden rounded-2xl border border-white/10">
              <div className="max-h-[420px] overflow-auto">
                <table className="w-full text-left text-sm">
                  <thead className="sticky top-0 bg-slate-950/70 backdrop-blur">
                    <tr className="text-xs uppercase tracking-[0.2em] text-slate-400">
                      <th className="px-4 py-3">Workflow ID</th>
                      <th className="px-4 py-3">Started At</th>
                      <th className="px-4 py-3">Completed At</th>
                      <th className="px-4 py-3">Status</th>
                      <th className="px-4 py-3">Generated Report ID</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.slice(0, 80).map((w) => {
                      const st = (w.status || 'unknown').toString();
                      const bucket = statusBucket(w.status);
                      const dot = nodeColor[bucket] || '#94a3b8';
                      return (
                        <tr
                          key={w.id}
                          className="cursor-pointer border-t border-white/5 hover:bg-white/5"
                          onClick={() => setSelected(w)}
                        >
                          <td className="px-4 py-3 text-slate-200">{w.id}</td>
                          <td className="px-4 py-3 text-slate-400">{formatDate(w.started_at)}</td>
                          <td className="px-4 py-3 text-slate-400">{formatDate(w.completed_at)}</td>
                          <td className="px-4 py-3">
                            <span className="inline-flex items-center gap-2">
                              <span className="h-2 w-2 rounded-full" style={{ backgroundColor: dot }} />
                              <span>{st}</span>
                            </span>
                          </td>
                          <td className="px-4 py-3 text-slate-200">
                            {w.generated_report_id || (w.generated_report as any)?.id || w.report_id || '—'}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No runs match your search.</div>
          )}
        </SectionCard>

        {selected && (
          <div className="fixed inset-0 z-50">
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setSelected(null)} />
            <div className="absolute right-0 top-0 h-full w-full max-w-xl bg-slate-950 border-l border-white/10">
              <div className="flex items-start justify-between gap-4 p-5">
                <div>
                  <div className="flex items-center gap-2">
                    <Info className="h-4 w-4 text-teal-300" />
                    <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Workflow Detail</p>
                  </div>
                  <h2 className="mt-2 text-lg font-semibold text-white">{selected.id}</h2>
                  <p className="mt-1 text-sm text-slate-300">Status: <span className="text-white">{selected.status || '—'}</span></p>
                </div>
                <button
                  onClick={() => setSelected(null)}
                  className="rounded-xl border border-white/10 bg-white/5 p-2 text-white hover:bg-white/10"
                  aria-label="Close"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              <div className="space-y-4 overflow-auto px-5 pb-8 pt-0">
                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Execution Timeline</p>
                  <div className="mt-2 text-sm text-slate-200">
                    {Array.isArray(selected.execution_timeline) && selected.execution_timeline.length ? (
                      <ul className="space-y-1">
                        {(selected.execution_timeline as any[])
                          .slice()
                          .sort((a, b) => (a.timestamp || '') < (b.timestamp || '') ? -1 : 1)
                          .slice(0, 30)
                          .map((t, idx) => (
                            <li key={idx}>
                              <span className="text-slate-400">{formatDate(t.timestamp || t.time)}</span> — {t.event || t.title || 'Event'}
                            </li>
                          ))}
                      </ul>
                    ) : (
                      '—'
                    )}
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Agent Execution Order</p>
                  <div className="mt-3 space-y-2">
                    <AgentExecutionViz nodes={selected.nodes || []} order={selected.agent_execution_order || []} />
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Execution Log</p>
                  <pre className="mt-2 max-h-44 overflow-auto text-xs text-slate-200 whitespace-pre-wrap">
                    {Array.isArray(selected.execution_log)
                      ? (selected.execution_log as any[]).join('\n')
                      : (selected.execution_log as any) || '—'}
                  </pre>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Generated Report Reference</p>
                  <div className="mt-2 text-sm text-slate-200">
                    {selected.generated_report_id || selected.report_id || (selected.generated_report as any)?.id || '—'}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}

function AgentExecutionViz({
  nodes,
  order,
}: {
  nodes: WorkflowNode[];
  order: WorkflowExecutionOrderItem[];
}) {
  const orderedNames = [
    'News Agent',
    'Competitor Agent',
    'Sentiment Agent',
    'Regulatory Agent',
    'Trend Agent',
    'Risk Agent',
    'Executive Report Agent',
  ];

  const statusByName: Record<string, WorkflowNodeStatus | undefined> = {};
  for (const n of nodes) {
    const name = (n.agent_name || n.node_name || '').toString();
    if (name) statusByName[name] = n.status;
  }

  const stepStatus = (name: string): WorkflowNodeStatus | undefined => {
    const direct = statusByName[name];
    if (direct) return direct;
    const token = name.split(' ')[0]?.toLowerCase();
    for (const [k, v] of Object.entries(statusByName)) {
      if (!v) continue;
      if (token && k.toLowerCase().includes(token)) return v;
    }
    return undefined;
  };

  return (
    <div className="space-y-3">
      {orderedNames.map((name, idx) => {
        const st = stepStatus(name);
        const key = mapNodeStatusToKey(st);
        const color = nodeColor[key] || '#94a3b8';
        return (
          <div key={idx} className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <span className="h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
              <span className="text-sm text-slate-200">{name}</span>
            </div>
            <div className="text-xs uppercase tracking-[0.25em] text-slate-400">{(st || 'pending').toString()}</div>
          </div>
        );
      })}
    </div>
  );
}

function RunWorkflowButton({ onSuccess }: { onSuccess: (w: WorkflowOut) => void }) {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function run() {
    setLoading(true);
    setMessage(null);
    try {
      const res = await apiPost<any>('/api/workflows/run', {});
      const w = (res?.workflow || res?.data || res?.run || res) as WorkflowOut;
      if (w?.id) onSuccess(w);
      setMessage('Workflow started successfully.');
    } catch (e) {
      setMessage(e instanceof Error ? e.message : 'Failed to start workflow.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-3">
      <button
        onClick={run}
        disabled={loading}
        className="w-full rounded-2xl bg-teal-300/15 px-4 py-3 text-sm text-teal-100 hover:bg-teal-300/25 disabled:opacity-60"
      >
        {loading ? 'Starting…' : 'Run Workflow'}
      </button>
      {message ? <div className="text-sm text-slate-300">{message}</div> : null}
    </div>
  );
}
