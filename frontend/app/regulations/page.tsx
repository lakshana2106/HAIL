import React, { useMemo, useState } from 'react';

import { apiGet, apiPost } from '@/lib/api';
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
  LineChart,
  Line,
} from 'recharts';
import { AlertTriangle, Info, Search, X } from 'lucide-react';

type ApiListResponse<T> = {
  data: T[];
  meta?: { total?: number };
};

type RegulatoryAnalysisOut = {
  id: string;
  title?: string;
  summary?: string;
  impact_analysis?: string;
  affected_areas?: string[];
  compliance_risks?: string[];
  recommended_actions?: string[];
  risk_score?: number;
  created_at?: string;
  // flexible backend keys
  status?: string;
  impact_level?: string;
  priority?: string;
  recommendations?: string[];
  [k: string]: unknown;
};

type RegulatoryDashboardModel = {
  analyses?: RegulatoryAnalysisOut[];
  risk_score_distribution?: Array<{ bucket?: string; count?: number }>;
  time_series?: Array<{ date?: string; count?: number }>;
  compliance_actions?: Array<{ id?: string; recommended_action?: string; status?: string }>;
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

function normalizeDateKey(isoLike: unknown): string {
  if (!isoLike || typeof isoLike !== 'string') return '';
  const d = new Date(isoLike);
  if (Number.isNaN(d.getTime())) return isoLike;
  // YYYY-MM-DD
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  return `${yyyy}-${mm}-${dd}`;
}

function computeRiskBucket(score: number): string {
  if (score >= 85) return 'Critical';
  if (score >= 70) return 'High';
  if (score >= 45) return 'Medium';
  return 'Low';
}

'use client';

export default async function RegulationsPage() {
  let analyses: RegulatoryAnalysisOut[] = [];
  let error: string | null = null;

  try {
    const res = await apiGet<ApiListResponse<RegulatoryAnalysisOut>>('/api/regulatory/analyses?limit=200&offset=0');
    analyses = (res?.data || []) as RegulatoryAnalysisOut[];
  } catch (e) {
    error = e instanceof Error ? e.message : 'Failed to load regulatory intelligence.';
  }

  if (error) {
    return (
      <main className="min-h-screen px-5 py-6 text-white lg:px-10">
        <div className="mx-auto max-w-7xl">
          <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
            <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
            <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-5xl">Regulations</h1>
            <p className="mt-4 text-sm text-slate-300">{error}</p>
          </header>
        </div>
      </main>
    );
  }

  const totalAnalyses = analyses.length;
  const highRiskCount = analyses.filter((a) => computeRiskBucket(safeNum(a.risk_score, 0)) === 'High' || computeRiskBucket(safeNum(a.risk_score, 0)) === 'Critical').length;
  const avgRiskScore = totalAnalyses ? Math.round(analyses.reduce((acc, a) => acc + safeNum(a.risk_score, 0), 0) / totalAnalyses) : 0;

  const bucketCounts = useMemo(() => {
    const buckets: Record<string, number> = { Critical: 0, High: 0, Medium: 0, Low: 0 };
    for (const a of analyses) {
      const bucket = computeRiskBucket(safeNum(a.risk_score, 0));
      buckets[bucket] = (buckets[bucket] || 0) + 1;
    }
    return Object.keys(buckets).map((k) => ({ severity: k, count: buckets[k] }));
  }, [analyses]);

  const riskScoreSeries = useMemo(() => {
    const map: Record<string, number> = {};
    for (const a of analyses) {
      const key = normalizeDateKey(a.created_at);
      if (!key) continue;
      map[key] = (map[key] || 0) + 1;
    }
    return Object.entries(map)
      .sort(([a], [b]) => (a < b ? -1 : 1))
      .map(([date, count]) => ({ date, count }));
  }, [analyses]);

  return (
    <RegulationsClient
      analyses={analyses}
      totalAnalyses={totalAnalyses}
      highRiskCount={highRiskCount}
      avgRiskScore={avgRiskScore}
      bucketCounts={bucketCounts}
      riskScoreSeries={riskScoreSeries}
    />
  );

  

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
          <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-5xl">Regulations</h1>
          <p className="mt-4 text-sm text-slate-300">Loading… (client component placeholder)</p>
        </header>
      </div>
    </main>
  );
}

/* ORIGINAL IMPLEMENTATION BELOW (kept for reference)

export default async function RegulationsPage() {
  let analyses: RegulatoryAnalysisOut[] = [];
  let error: string | null = null;
  try {

    // Back-end: simplified router likely returns analyses in a paginated wrapper.
    // We request up to 200 to power dashboard charts.
    const res = await apiGet<ApiListResponse<RegulatoryAnalysisOut>>('/api/regulatory/analyses?limit=200&offset=0');
    analyses = (res?.data || []) as RegulatoryAnalysisOut[];
  } catch (e) {
    error = e instanceof Error ? e.message : 'Failed to load regulatory intelligence.';
  }

  if (error) {
    return (
      <main className="min-h-screen px-5 py-6 text-white lg:px-10">
        <div className="mx-auto max-w-7xl">
          <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
            <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
            <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-5xl">Regulations</h1>
            <p className="mt-4 text-sm text-slate-300">{error}</p>
          </header>
        </div>
      </main>
    );
  }

  const totalAnalyses = analyses.length;
  const highRiskCount = analyses.filter((a) => computeRiskBucket(safeNum(a.risk_score, 0)) === 'High' || computeRiskBucket(safeNum(a.risk_score, 0)) === 'Critical').length;
  const avgRiskScore = totalAnalyses ? Math.round(analyses.reduce((acc, a) => acc + safeNum(a.risk_score, 0), 0) / totalAnalyses) : 0;

  const bucketCounts = useMemo(() => {
    const buckets: Record<string, number> = { Critical: 0, High: 0, Medium: 0, Low: 0 };
    for (const a of analyses) {
      const bucket = computeRiskBucket(safeNum(a.risk_score, 0));
      buckets[bucket] = (buckets[bucket] || 0) + 1;
    }
    return Object.keys(buckets).map((k) => ({ severity: k, count: buckets[k] }));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [analyses]);

  const riskScoreSeries = useMemo(() => {
    // Create a simple time series by date buckets (YYYY-MM-DD) based on created_at.
    const map: Record<string, number> = {};
    for (const a of analyses) {
      const key = normalizeDateKey(a.created_at);
      if (!key) continue;
      map[key] = (map[key] || 0) + 1;
    }
    return Object.entries(map)
      .sort(([a], [b]) => (a < b ? -1 : 1))
      .map(([date, count]) => ({ date, count }));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [analyses]);

  return (
    <RegulationsClient
      analyses={analyses}
      totalAnalyses={totalAnalyses}
      highRiskCount={highRiskCount}
      avgRiskScore={avgRiskScore}
      bucketCounts={bucketCounts}
      riskScoreSeries={riskScoreSeries}
    />
  );
}

export function RegulationsClient({
  analyses,
  totalAnalyses,
  highRiskCount,
  avgRiskScore,
  bucketCounts,
  riskScoreSeries,
}: {
  analyses: RegulatoryAnalysisOut[];
  totalAnalyses: number;
  highRiskCount: number;
  avgRiskScore: number;
  bucketCounts: Array<{ severity: string; count: number }>;
  riskScoreSeries: Array<{ date: string; count: number }>;
}) {
  'use client';

  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState<RegulatoryAnalysisOut | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [runQuery, setRunQuery] = useState('New RBI KYC Guidelines');
  const [runResult, setRunResult] = useState<RegulatoryAnalysisOut | null>(null);
  const [error, setError] = useState<string | null>(null);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return analyses;
    return analyses.filter((a) => {
      const text = `${a.title || ''} ${a.summary || ''} ${a.impact_analysis || ''} ${a.compliance_risks?.join(' ') || ''}`.toLowerCase();
      return text.includes(q);
    });
  }, [analyses, query]);

  const criticalList = useMemo(() => {
    return analyses
      .filter((a) => {
        const bucket = computeRiskBucket(safeNum(a.risk_score, 0));
        return bucket === 'Critical' || bucket === 'High';
      })
      .slice(0, 8);
  }, [analyses]);

  const bucketChartData = bucketCounts
    .slice()
    .sort((a, b) => (severityOrder[b.severity] || 0) - (severityOrder[a.severity] || 0));

  const createdCount = riskScoreSeries.length;

  async function runAnalysis() {
    setError(null);
    setAnalyzing(true);
    setRunResult(null);
    try {
      const payload = { query: runQuery };
      const res = await apiPost<any>('/api/regulatory/analyze', payload);
      // backend returns either analysis payload directly or a wrapper; normalize
      const out = res?.analysis || res?.data || res;
      setRunResult(out as RegulatoryAnalysisOut);
      // refresh is not implemented; rely on immediate display.
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to run analysis.');
    } finally {
      setAnalyzing(false);
    }
  }

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
              <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-6xl">Regulatory Intelligence</h1>
              <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-300 lg:text-base">
                Track regulatory analyses, compliance risks, and executive-ready impact summaries.
              </p>
            </div>
            <div className="grid gap-3 text-sm text-slate-200 lg:min-w-[320px]">
              <button
                onClick={() => setModalOpen(true)}
                className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3 text-left hover:bg-white/5 transition"
              >
                Run Regulatory Analysis
                <div className="mt-1 text-xs text-slate-400">Gemini-powered analysis with persistence</div>
              </button>
            </div>
          </div>
        </header>

        {/* Metric cards */}
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <MetricCard label="Total Analyses" value={String(totalAnalyses)} tone="teal" delta="Across updates" />
          <MetricCard label="High Risk Regulations" value={String(highRiskCount)} tone="slate" delta="High + critical" />
          <MetricCard label="Compliance Actions" value={String(totalAnalyses)} tone="slate" delta="Mapped in analysis" />
          <MetricCard label="Average Risk Score" value={String(avgRiskScore)} tone="slate" delta="0-100 scale" />
        </div>

        <div className="grid gap-6 xl:grid-cols-[1.25fr_0.75fr]">
          <SectionCard title="Risk Score Distribution" eyebrow="Severity buckets">
            <div className="h-[320px] w-full">
              <ResponsiveContainer width="100%" height={320}>
                <BarChart data={bucketChartData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                  <XAxis dataKey="severity" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                  <Tooltip contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }} />
                  <Bar dataKey="count" radius={[10, 10, 0, 0]}>
                    {bucketChartData.map((entry, idx) => {
                      const color = severityColor[entry.severity] || '#94a3b8';
                      return <Cell key={idx} fill={color} />;
                    })}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </SectionCard>

          <SectionCard title="Regulations Over Time" eyebrow="Analyses timeline">
            <div className="h-[320px] w-full">
              <ResponsiveContainer width="100%" height={320}>
                <LineChart data={riskScoreSeries.slice(-30)} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                  <XAxis dataKey="date" tick={{ fill: '#94a3b8', fontSize: 11 }} hide={riskScoreSeries.length > 12} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                  <Tooltip contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }} />
                  <Line type="monotone" dataKey="count" stroke="#0ea5a5" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-3 text-sm text-slate-400">
              {createdCount ? `${createdCount} days with activity` : 'No timeline data.'}
            </div>
          </SectionCard>
        </div>

        <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
          <SectionCard title="Compliance Alerts" eyebrow="High priority">
            {criticalList.length ? (
              <div className="space-y-3">
                {criticalList.map((a) => {
                  const bucket = computeRiskBucket(safeNum(a.risk_score, 0));
                  return (
                    <button
                      key={a.id}
                      className="w-full rounded-2xl border border-white/10 bg-slate-950/30 px-4 py-3 text-left transition hover:bg-white/5"
                      onClick={() => setSelected(a)}
                    >
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <div className="flex items-center gap-2">
                            <AlertTriangle className="h-4 w-4 text-red-300" />
                            <div className="text-xs uppercase tracking-[0.25em] text-slate-400">{bucket}</div>
                          </div>
                          <div className="mt-1 text-sm text-white">{a.title || 'Regulation'}</div>
                        </div>
                        <div className="shrink-0 text-sm text-amber-200">{safeNum(a.risk_score, 0)}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">
                No high-risk regulations found.
              </div>
            )}
          </SectionCard>

          <SectionCard title="Regulation List" eyebrow="Search + inspect">
            <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search by title, risk, summary"
                  className="w-full rounded-2xl border border-white/10 bg-slate-950/30 px-10 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-teal-300/40"
                />
              </div>
              <div className="text-sm text-slate-400">Showing {filtered.length} analyses</div>
            </div>

            {filtered.length ? (
              <div className="overflow-hidden rounded-2xl border border-white/10">
                <div className="max-h-[420px] overflow-auto">
                  <table className="w-full text-left text-sm">
                    <thead className="sticky top-0 bg-slate-950/70 backdrop-blur">
                      <tr className="text-xs uppercase tracking-[0.2em] text-slate-400">
                        <th className="px-4 py-3">Title</th>
                        <th className="px-4 py-3">Risk Score</th>
                        <th className="px-4 py-3">Created</th>
                        <th className="px-4 py-3">Impact Level</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filtered.slice(0, 80).map((a) => {
                        const bucket = computeRiskBucket(safeNum(a.risk_score, 0));
                        const color = severityColor[bucket] || '#94a3b8';
                        return (
                          <tr
                            key={a.id}
                            className="cursor-pointer border-t border-white/5 hover:bg-white/5"
                            onClick={() => setSelected(a)}
                          >
                            <td className="px-4 py-3 text-slate-200">{a.title || '—'}</td>
                            <td className="px-4 py-3 text-amber-200">{safeNum(a.risk_score, 0)}</td>
                            <td className="px-4 py-3 text-slate-400">{formatDate(a.created_at)}</td>
                            <td className="px-4 py-3">
                              <span className="inline-flex items-center gap-2">
                                <span className="h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
                                <span>{bucket}</span>
                              </span>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            ) : (
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">
                No analyses match your search.
              </div>
            )}
          </SectionCard>
        </div>

        {/* Detail drawer / modal */}
        {selected && (
          <div className="fixed inset-0 z-50">
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setSelected(null)} />
            <div className="absolute right-0 top-0 h-full w-full max-w-xl bg-slate-950 border-l border-white/10">
              <div className="flex items-start justify-between gap-4 p-5">
                <div>
                  <div className="flex items-center gap-2">
                    <Info className="h-4 w-4 text-teal-300" />
                    <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Regulation Detail</p>
                  </div>
                  <h2 className="mt-2 text-lg font-semibold text-white">{selected.title || 'Regulation'}</h2>
                  <p className="mt-1 text-sm text-slate-300">
                    Risk Score: <span className="text-amber-200">{safeNum(selected.risk_score, 0)}</span>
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
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Executive Summary</p>
                  <p className="mt-2 text-sm text-slate-200">{selected.summary || '—'}</p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Impact Analysis</p>
                  <p className="mt-2 text-sm text-slate-200">{selected.impact_analysis || '—'}</p>
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Affected Areas</p>
                  {Array.isArray(selected.affected_areas) ? (
                    <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-200">
                      {selected.affected_areas.map((x, idx) => (
                        <li key={idx}>{x}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="mt-2 text-sm text-slate-200">—</p>
                  )}
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Compliance Risks</p>
                  {Array.isArray(selected.compliance_risks) ? (
                    <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-200">
                      {selected.compliance_risks.map((x, idx) => (
                        <li key={idx}>{x}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="mt-2 text-sm text-slate-200">—</p>
                  )}
                </div>

                <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Recommended Actions</p>
                  {Array.isArray(selected.recommended_actions || selected.recommendations) ? (
                    <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-200">
                      {(selected.recommended_actions || selected.recommendations)!.map((x: string, idx: number) => (
                        <li key={idx}>{x}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="mt-2 text-sm text-slate-200">{(selected.recommended_actions || selected.recommendations) ? '' : '—'}</p>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Run Analysis modal */}
        {modalOpen && (
          <div className="fixed inset-0 z-50">
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setModalOpen(false)} />
            <div className="absolute left-1/2 top-1/2 w-full max-w-xl -translate-x-1/2 -translate-y-1/2 rounded-2xl border border-white/10 bg-slate-950 p-5 shadow-soft">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Run Regulatory Analysis</p>
                  <h3 className="mt-2 text-lg font-semibold text-white">Regulation Query</h3>
                </div>
                <button
                  className="rounded-xl border border-white/10 bg-white/5 p-2 text-white hover:bg-white/10"
                  onClick={() => setModalOpen(false)}
                  aria-label="Close"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              <div className="mt-4">
                <textarea
                  value={runQuery}
                  onChange={(e) => setRunQuery(e.target.value)}
                  rows={4}
                  className="w-full resize-none rounded-2xl border border-white/10 bg-slate-950/30 px-4 py-3 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-teal-300/40"
                />
              </div>

              {error && <div className="mt-3 text-sm text-red-300">{error}</div>}

              <div className="mt-4 flex items-center justify-end gap-3">
                <button
                  className="rounded-2xl border border-white/10 bg-white/5 px-4 py-2 text-sm text-white hover:bg-white/10"
                  onClick={() => setModalOpen(false)}
                  disabled={analyzing}
                >
                  Cancel
                </button>
                <button
                  className="rounded-2xl bg-teal-300/15 px-4 py-2 text-sm text-teal-100 hover:bg-teal-300/25 disabled:opacity-60"
                  onClick={() => runAnalysis()}
                  disabled={analyzing}
                >
                  {analyzing ? 'Analyzing…' : 'Run Analysis'}
                </button>
              </div>

              {runResult && (
                <div className="mt-5 rounded-2xl border border-white/10 bg-white/5 p-4">
                  <div className="flex items-center gap-2">
                    <Info className="h-4 w-4 text-teal-300" />
                    <p className="text-xs uppercase tracking-[0.25em] text-slate-400">Result</p>
                  </div>
                  <p className="mt-2 text-sm font-semibold text-white">{runResult.title || runQuery}</p>
                  <p className="mt-2 text-sm text-slate-200">{runResult.summary || runResult.impact_analysis || '—'}</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </main>
  );
}

