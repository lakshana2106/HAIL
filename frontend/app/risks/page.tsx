import React, { useMemo, useState } from 'react';

// This file exports both a Server Component (default) and a Client Component (RisksClient).


import { apiGet } from '@/lib/api';
import { MetricCard } from '@/components/MetricCard';
import { SectionCard } from '@/components/SectionCard';
import {
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  BarChart,
  Bar,
  Cell,
} from 'recharts';
import { AlertTriangle, Info, Search, X } from 'lucide-react';

type RiskSeverity = 'Critical' | 'High' | 'Medium' | 'Low' | string;

type RiskAlert = {
  id: string;
  risk_type?: string;
  severity?: RiskSeverity;
  risk_score?: number;
  title?: string;
  description?: string;
  impact_assessment?: string;
  recommendations?: string[] | string;
  status?: string;
  created_at?: string;
  // dashboard endpoint might provide different keys depending on backend serialization
  [k: string]: unknown;
};

type ApiListResponse<T> = {
  data: T[];
  meta?: { total?: number };
};

type DashboardRiskModel = {
  // Expected by this UI (backend may differ slightly; we make it resilient)
  heatmap?: Array<{ x?: string; y?: string; count?: number; avg_risk_score?: number; severity?: string; risk_type?: string }>;
  heatmap_points?: Array<{ x?: string; y?: string; count?: number; avg_risk_score?: number; severity?: string; risk_type?: string }>;
  severity_distribution?: Array<{ severity?: string; count?: number }>; 
  critical_alerts?: RiskAlert[];
  leaderboard?: RiskAlert[];
  timeline?: Array<{ date?: string; severity?: string; avg_risk_score?: number; count?: number }>;
};

const severityOrder: Record<string, number> = {
  Critical: 4,
  High: 3,
  Medium: 2,
  Low: 1,
};

const severityColor: Record<string, string> = {
  Critical: '#ef4444',
  High: '#f97316',
  Medium: '#f59e0b',
  Low: '#22c55e',
};

function toSeverity(v: unknown): string {
  if (typeof v === 'string') return v;
  return 'Low';
}

function safeNum(v: unknown, fallback = 0): number {
  if (typeof v === 'number') return v;
  if (typeof v === 'string' && v.trim() !== '' && !Number.isNaN(Number(v))) return Number(v);
  return fallback;
}

function formatDate(isoLike: unknown): string {
  if (!isoLike || typeof isoLike !== 'string') return '';
  const d = new Date(isoLike);
  if (Number.isNaN(d.getTime())) return isoLike;
  return d.toLocaleString();
}

// Note: Server Component (async) + Client Component (RisksClient) in same file.
// The "use client" directive must be at the very top; we remove it from inside the file.
export default async function RisksPage() {
  // Server component: fetch data once, render UI.
  // If any endpoint errors, page renders error state.
  let dashboard: DashboardRiskModel | null = null;
  let highRisks: RiskAlert[] = [];
  let allRisks: RiskAlert[] = [];

  try {
    const [dashRes, highRes, allRes] = await Promise.all([
      apiGet<DashboardRiskModel>('/api/risks/dashboard'),
      apiGet<ApiListResponse<RiskAlert>>('/api/risks/high'),
      apiGet<ApiListResponse<RiskAlert>>('/api/risks?limit=200&offset=0'),
    ]);

    dashboard = dashRes as any;
    highRisks = (highRes?.data || []) as RiskAlert[];
    allRisks = (allRes?.data || []) as RiskAlert[];
  } catch (e) {
    const message = e instanceof Error ? e.message : 'Failed to load risk intelligence.';
    return (
      <main className="min-h-screen px-5 py-6 text-white lg:px-10">
        <div className="mx-auto max-w-7xl">
          <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
            <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
            <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-5xl">Risks</h1>
            <p className="mt-4 text-sm text-slate-300">{message}</p>
          </header>
        </div>
      </main>
    );
  }

  const totalRisks = allRisks.length;
  const criticalCount = allRisks.filter((r) => toSeverity(r.severity ?? r.status) === 'Critical').length;
  const highCount = allRisks.filter((r) => toSeverity(r.severity) === 'High').length;
  const avgRiskScore =
    allRisks.length > 0
      ? Math.round(
          allRisks.reduce((acc, r) => acc + safeNum(r.risk_score ?? 0, 0), 0) / allRisks.length
        )
      : 0;

  // Compute derived datasets on the server (no React hooks in Server Components)
  const severityDistribution = (() => {
    const dist = (dashboard?.severity_distribution || []) as Array<{ severity?: string; count?: number }>;
    if (dist?.length) return dist;
    const buckets: Record<string, number> = { Critical: 0, High: 0, Medium: 0, Low: 0 };
    for (const r of allRisks) {
      const sev = toSeverity(r.severity ?? 'Low');
      buckets[sev] = (buckets[sev] || 0) + 1;
    }
    return Object.keys(buckets)
      .map((k) => ({ severity: k, count: buckets[k] }))
      .sort((a, b) => (severityOrder[b.severity || 'Low'] || 0) - (severityOrder[a.severity || 'Low'] || 0));
  })();

  const heatmapPoints = (() => {
    const points = (dashboard?.heatmap || (dashboard as any)?.heatmap_points || []) as any[];
    return points?.length ? points : [];
  })();

  return (
    <RisksClient
      allRisks={allRisks}
      highRisks={highRisks}
      dashboard={dashboard}
      totalRisks={totalRisks}
      criticalCount={criticalCount}
      highCount={highCount}
      avgRiskScore={avgRiskScore}
      severityDistribution={severityDistribution}
      heatmapPoints={heatmapPoints}
    />
  );
}


'use client';

// Client component extracted to avoid mixing server/client directives.
function RisksClient(
  { allRisks,
  highRisks,
  dashboard,
  totalRisks,
  criticalCount,
  highCount,
  avgRiskScore,
  severityDistribution,
  heatmapPoints,
}: {
  allRisks: RiskAlert[];
  highRisks: RiskAlert[];
  dashboard: DashboardRiskModel | null;
  totalRisks: number;
  criticalCount: number;
  highCount: number;
  avgRiskScore: number;
  severityDistribution: Array<{ severity?: string; count?: number }>;
  heatmapPoints: Array<{ x?: string; y?: string; count?: number; avg_risk_score?: number; severity?: string; risk_type?: string }>;
}) {
  const [selected, setSelected] = useState<RiskAlert | null>(null);
  const [query, setQuery] = useState('');

  const criticalOnly = highRisks;
  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return allRisks;
    return allRisks.filter((r) => {
      const text = `${r.title || ''} ${r.risk_type || ''} ${r.description || ''} ${r.severity || ''}`.toLowerCase();
      return text.includes(q);
    });
  }, [allRisks, query]);

  const heatmapData = useMemo(() => {
    // Render as grouped bars by (risk_type x severity) if we have points.
    // Recharts heatmap requires custom chart; here we render an averaged bar chart fallback.
    if (!heatmapPoints?.length) return [];

    // If points already have severity bucket and count, aggregate into categories.
    const buckets: Record<string, number> = {};
    for (const p of heatmapPoints) {
      const riskType = (p.risk_type ?? p.y ?? 'Risk').toString();
      const sev = (p.severity ?? p.x ?? 'Low').toString();
      const key = `${riskType}::${sev}`;
      buckets[key] = (buckets[key] || 0) + safeNum(p.count, 0);
    }

    return Object.entries(buckets).map(([k, v]) => {
      const [riskType, sev] = k.split('::');
      return { riskType, sev, value: v };
    });
  }, [heatmapPoints]);

  const severityData = severityDistribution
    .map((d) => ({ name: d.severity ?? 'Low', count: d.count ?? 0 }))
    .sort((a, b) => (severityOrder[b.name] || 0) - (severityOrder[a.name] || 0));

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
              <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-6xl">Risk Intelligence</h1>
              <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-300 lg:text-base">
                Compliance, market, competitive, customer, operational, and reputational risks—scored and prioritized for action.
              </p>
            </div>
            <div className="grid gap-3 text-sm text-slate-200 lg:min-w-[320px]">
              <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Live intelligence via FastAPI</div>
              <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Risk heatmap + severity analytics</div>
            </div>
          </div>
        </header>

        {/* Metric cards */}
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <MetricCard label="Total Risks" value={String(totalRisks)} tone="teal" delta="Across categories" />
          <MetricCard label="Critical Risks" value={String(criticalCount)} tone="slate" delta="Require immediate action" />
          <MetricCard label="High Risks" value={String(highCount)} tone="slate" delta="Escalation recommended" />
          <MetricCard label="Average Risk Score" value={String(avgRiskScore)} tone="slate" delta="0-100 scoring model" />
        </div>

        <div className="grid gap-6 xl:grid-cols-[1.3fr_0.7fr]">
          <SectionCard title="Risk Heatmap" eyebrow="Where risk concentrates">
            {heatmapData.length ? (
              <div className="h-[320px] w-full">
                <ResponsiveContainer width="100%" height={320}>
                  <BarChart data={heatmapData.slice(0, 12)} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="riskType" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }}
                      formatter={(value: any) => [`${value}`, 'Risk Concentration']}
                    />
                    <Bar dataKey="value" radius={[10, 10, 0, 0]}>
                      {heatmapData.slice(0, 12).map((entry, idx) => {
                        const sev = entry.sev;
                        const color = severityColor[sev] || '#94a3b8';
                        return <Cell key={idx} fill={color} />;
                      })}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">
                Heatmap data is unavailable from <span className="text-slate-200">/api/risks/dashboard</span>.
              </div>
            )}
          </SectionCard>

          <SectionCard title="Severity Distribution" eyebrow="Criticality breakdown">
            {severityData.length ? (
              <div className="h-[320px] w-full">
                <ResponsiveContainer width="100%" height={320}>
                  <BarChart data={severityData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }}
                      formatter={(value: any) => [`${value}`, 'Count']}
                    />
                    <Bar dataKey="count" radius={[10, 10, 0, 0]}>
                      {severityData.map((entry, idx) => {
                        const color = severityColor[entry.name] || '#94a3b8';
                        return <Cell key={idx} fill={color} />;
                      })}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No severity data.</div>
            )}
          </SectionCard>
        </div>

        <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
          <SectionCard title="Critical Alerts" eyebrow="Top high-priority items">
            {criticalOnly.length ? (
              <div className="space-y-3">
                {criticalOnly.slice(0, 8).map((r) => {
                  const sev = toSeverity(r.severity ?? 'High');
                  return (
                    <button
                      key={r.id}
                      onClick={() => setSelected(r)}
                      className="w-full rounded-2xl border border-white/10 bg-slate-950/30 px-4 py-3 text-left transition hover:bg-white/5"
                    >
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <div className="flex items-center gap-2">
                            <AlertTriangle className="h-4 w-4 text-red-300" />
                            <div className="text-xs uppercase tracking-[0.25em] text-slate-400">{sev}</div>
                          </div>
                          <div className="mt-1 text-sm text-white">
                            {r.title || r.description || r.risk_type || 'Risk Alert'}
                          </div>
                        </div>
                        <div className="shrink-0 text-sm text-amber-200">{safeNum(r.risk_score, 0)}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No critical alerts found.</div>
            )}
          </SectionCard>

          <SectionCard title="Risk Table" eyebrow="Search + inspect">
            <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search by type, severity, or description"
                  className="w-full rounded-2xl border border-white/10 bg-slate-950/30 px-10 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-teal-300/40"
                />
              </div>
              <div className="text-sm text-slate-400">Showing {filtered.length} risks</div>
            </div>

            {filtered.length ? (
              <div className="overflow-hidden rounded-2xl border border-white/10">
                <div className="max-h-[420px] overflow-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="sticky top-0 bg-slate-950/70 backdrop-blur">
                      <tr className="text-xs uppercase tracking-[0.2em] text-slate-400">
                        <th className="px-4 py-3">Risk Type</th>
                        <th className="px-4 py-3">Severity</th>
                        <th className="px-4 py-3">Risk Score</th>
                        <th className="px-4 py-3">Created</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filtered.slice(0, 80).map((r) => {
                        const sev = toSeverity(r.severity ?? 'Low');
                        const color = severityColor[sev] || '#94a3b8';
                        return (
                          <tr
                            key={r.id}
                            className="cursor-pointer border-t border-white/5 hover:bg-white/5"
                            onClick={() => setSelected(r)}
                          >
                            <td className="px-4 py-3 text-slate-200">{r.risk_type || r.title || '—'}</td>
                            <td className="px-4 py-3">
                              <span className="inline-flex items-center gap-2">
                                <span className="h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
                                <span>{sev}</span>
                              </span>
                            </td>
                            <td className="px-4 py-3 text-amber-200">{safeNum(r.risk_score, 0)}</td>
                            <td className="px-4 py-3 text-slate-400">{formatDate(r.created_at || r.createdAt)}</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No risks match your search.</div>
            )}
          </SectionCard>
        </div>

        {/* Detail drawer / modal */}
        {selected && (
          <div className="fixed inset-0 z-50">
            <div
              className="absolute inset-0 bg-black/60 backdrop-blur-sm"
              onClick={() => setSelected(null)}
            />
            <div className="absolute right-0 top-0 h-full w-full max-w-xl bg-slate-950 border-l border-white/10">
              <div className="flex items-start justify-between gap-4 p-5">
                <div>
                  <div className="flex items-center gap-2">
                    <Info className="h-4 w-4 text-teal-300" />
                    <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Risk Detail</p>
                  </div>
                  <h2 className="mt-2 text-lg font-semibold text-white">
                    {selected.title || selected.risk_type || 'Risk'}
                  </h2>
                  <p className="mt-1 text-sm text-slate-300">
                    Severity: <span className="text-slate-100">{toSeverity(selected.severity)}</span> • Score:{' '}
                    <span className="text-amber-200">{safeNum(selected.risk_score, 0)}</span>
                  </p>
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
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Summary</p>
                  <p className="mt-2 text-sm text-slate-200">
                    {typeof selected.summary === 'string'
                      ? selected.summary
                      : (selected.description as any) || '—'}
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Impact Assessment</p>
                  <p className="mt-2 text-sm text-slate-200">
                    {typeof selected.impact_assessment === 'string' ? selected.impact_assessment : (selected.impactAssessment as any) || '—'}
                  </p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Recommendations</p>
                  {Array.isArray(selected.recommendations) ? (
                    <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-200">
                      {(selected.recommendations as string[]).map((rec, idx) => (
                        <li key={idx}>{rec}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="mt-2 text-sm text-slate-200">
                      {typeof selected.recommendations === 'string' ? selected.recommendations : '—'}
                    </p>
                  )}
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Priority</p>
                  <p className="mt-2 text-sm text-slate-200">{(selected.priority as any) || selected.severity || '—'}</p>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}

