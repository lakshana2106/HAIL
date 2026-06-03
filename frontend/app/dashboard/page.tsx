import React from 'react';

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
  LineChart,
  Line,
} from 'recharts';
import { Info } from 'lucide-react';

type ApiListResponse<T> = {
  data: T[];
  meta?: { total?: number };
};

type RiskAlert = {
  id: string;
  severity?: string;
  risk_score?: number;
  recommendations?: string[] | string;
  title?: string;
  description?: string;
  created_at?: string;
  [k: string]: unknown;
};

type TrendOut = {
  id?: string;
  trend_name?: string;
  trend_score?: number;
  growth_rate?: number;
  confidence_score?: number;
  [k: string]: unknown;
};

type CompetitorEvent = {
  id?: string;
  event_type?: string;
  title?: string;
  description?: string;
  detected_at?: string;
  [k: string]: unknown;
};

type RegulatoryAnalysisOut = {
  id?: string;
  title?: string;
  risk_score?: number;
  impact_level?: string;
  compliance_risks?: string[];
  recommended_actions?: string[];
  summary?: string;
  created_at?: string;
  [k: string]: unknown;
};

type SentimentStats = {
  positive_percent?: number;
  negative_percent?: number;
  top_complaint_categories?: string[];
  [k: string]: unknown;
};

type LatestReportOut = {
  id?: string;
  title?: string;
  summary?: string;
  report_content?: string;
  created_at?: string;
  generated_date?: string;
  [k: string]: unknown;
};

type LatestWorkflowOut = {
  status?: string;
  execution_summary?: string;
  generated_report?: { id?: string };
  [k: string]: unknown;
};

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

function statusBucket(sev?: unknown): string {
  if (typeof sev !== 'string') return 'Low';
  const s = sev.toLowerCase();
  if (s.includes('critical')) return 'Critical';
  if (s.includes('high')) return 'High';
  if (s.includes('medium')) return 'Medium';
  return 'Low';
}

const severityColor: Record<string, string> = {
  Critical: '#ef4444',
  High: '#f97316',
  Medium: '#f59e0b',
  Low: '#22c55e',
};

function computeRiskTrend(risks: RiskAlert[]) {
  const buckets: Record<string, { date: string; count: number; sum: number }> = {};
  for (const r of risks) {
    const dKey = r.created_at ? r.created_at.split('T')[0] : '';
    if (!dKey) continue;
    if (!buckets[dKey]) buckets[dKey] = { date: dKey, count: 0, sum: 0 };
    buckets[dKey].count += 1;
    buckets[dKey].sum += safeNum(r.risk_score, 0);
  }
  return Object.values(buckets)
    .sort((a, b) => (a.date < b.date ? -1 : 1))
    .map((b) => ({ date: b.date, count: b.count, avgRisk: b.count ? Math.round(b.sum / b.count) : 0 }));
}

export default async function DashboardPage() {
  let dataError: string | null = null;

  try {
    const [compEventsRes, trendsRes, risksRes, reportsRes, workflowsRes, sentimentRes, regAnalysesRes] = await Promise.all([
      apiGet<ApiListResponse<CompetitorEvent>>('/api/competitors/events'),
      apiGet<ApiListResponse<TrendOut>>('/api/trends/top'),
      apiGet<ApiListResponse<RiskAlert>>('/api/risks/high'),
      apiGet<LatestReportOut>('/api/reports/latest'),
      apiGet<LatestWorkflowOut>('/api/workflows/latest'),
      apiGet<SentimentStats>('/api/sentiment/stats'),
      apiGet<ApiListResponse<RegulatoryAnalysisOut>>('/api/regulatory/analyses?limit=200&offset=0'),
    ]);

    const competitorEvents = (compEventsRes?.data || []) as CompetitorEvent[];
    const trends = (trendsRes?.data || []) as TrendOut[];
    const highRisks = (risksRes?.data || []) as RiskAlert[];
    const regulatoryAnalyses = (regAnalysesRes?.data || []) as RegulatoryAnalysisOut[];

    const positivePercent = safeNum(sentimentRes?.positive_percent, 0);
    const negativePercent = safeNum(sentimentRes?.negative_percent, 0);
    const topComplaintCategories = (sentimentRes?.top_complaint_categories || []) as string[];

    const activeRisks = highRisks.length;
    const emergingTrends = trends.length;
    const competitorEventsCount = competitorEvents.length;
    const regulatoryAlertsCount = regulatoryAnalyses.filter((a) => safeNum(a.risk_score, 0) >= 70).length;

    const latestReportTitle = reportsRes?.title || 'Latest Report';
    const latestReportSummary = reportsRes?.summary || (reportsRes as any)?.report_content || '';
    const latestReportDate = reportsRes?.created_at || reportsRes?.generated_date || '';

    const lastRunStatus = workflowsRes?.status || '—';

    const complianceActionsCount = regulatoryAnalyses.reduce((acc, a) => {
      const arr = a.recommended_actions || [];
      return acc + (Array.isArray(arr) ? arr.length : 0);
    }, 0);

    const riskTrend = computeRiskTrend(highRisks);
    const sentimentDist = [
      { name: 'Positive', value: positivePercent },
      { name: 'Negative', value: negativePercent },
    ];

    const trendLeaderboard = trends
      .slice()
      .sort((a, b) => safeNum(b.growth_rate, 0) - safeNum(a.growth_rate, 0))
      .slice(0, 5)
      .map((t) => ({
        trend_name: t.trend_name || 'Trend',
        growth_rate: safeNum(t.growth_rate, 0),
        confidence_score: safeNum(t.confidence_score, 0),
      }));

    const topRiskRecs = highRisks.slice(0, 5);

    return (
      <main className="min-h-screen px-5 py-6 text-white lg:px-10">
        <div className="mx-auto max-w-7xl space-y-6">
          <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
              <div>
                <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
                <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-6xl">Executive Dashboard</h1>
                <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-300 lg:text-base">
                  Unified risk intelligence across regulatory, market, competitive, customer, and operational signals.
                </p>
              </div>
              <div className="grid gap-3 text-sm text-slate-200 lg:min-w-[320px]">
                <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Latest Report Status: {lastRunStatus}</div>
                <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Workflow Health: {lastRunStatus}</div>
              </div>
            </div>
          </header>

          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            <MetricCard label="Active Risks" value={String(activeRisks)} tone="teal" delta="High priority items" />
            <MetricCard label="Emerging Trends" value={String(emergingTrends)} tone="slate" delta="Top market movers" />
            <MetricCard label="Competitor Events" value={String(competitorEventsCount)} tone="slate" delta="Recent actions" />
            <MetricCard label="Regulatory Alerts" value={String(regulatoryAlertsCount)} tone="slate" delta="High-risk analyses" />
          </div>

          <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
            <SectionCard title="Latest Executive Report" eyebrow="Most recent analysis">
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                <div className="text-xs uppercase tracking-[0.25em] text-slate-400">Report Title</div>
                <div className="mt-2 text-lg font-semibold text-white">{latestReportTitle}</div>
                <div className="mt-2 text-sm text-slate-400">Generated: {formatDate(latestReportDate)}</div>
                <div className="mt-4 text-sm text-slate-200 whitespace-pre-wrap">{latestReportSummary || '—'}</div>
              </div>
            </SectionCard>

            <SectionCard title="High Risk Alerts" eyebrow="Immediate action">
              {topRiskRecs.length ? (
                <div className="space-y-3">
                  {topRiskRecs.map((r) => {
                    const bucket = statusBucket(r.severity);
                    const color = severityColor[bucket] || '#ef4444';
                    const recs = Array.isArray(r.recommendations)
                      ? r.recommendations
                      : typeof r.recommendations === 'string'
                        ? r.recommendations.split('\n')
                        : [];
                    return (
                      <div key={r.id} className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
                              <div className="text-xs uppercase tracking-[0.25em] text-slate-400">{bucket}</div>
                            </div>
                            <div className="mt-2 text-sm text-white">{r.title || 'Risk Alert'}</div>
                          </div>
                          <div className="shrink-0 text-sm text-amber-200">{safeNum(r.risk_score, 0)}</div>
                        </div>
                        <div className="mt-3 text-xs text-slate-400">Recommendation</div>
                        <div className="mt-1 text-sm text-slate-200">{(recs as string[])[0] || r.description || '—'}</div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No high risk alerts.</div>
              )}
            </SectionCard>
          </div>

          <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
            <SectionCard title="Risk Trend" eyebrow="High risk activity">
              <div className="h-[320px] w-full">
                <ResponsiveContainer width="100%" height={320}>
                  <LineChart data={riskTrend.slice(-60)} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="date" tick={{ fill: '#94a3b8', fontSize: 11 }} hide={riskTrend.length > 12} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <Tooltip contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }} />
                    <Line type="monotone" dataKey="count" stroke="#0ea5e9" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </SectionCard>

            <SectionCard title="Sentiment Distribution" eyebrow="Customer sentiment">
              <div className="h-[320px] w-full">
                <ResponsiveContainer width="100%" height={320}>
                  <BarChart data={sentimentDist} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
                    <Tooltip contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.12)' }} />
                    <Bar dataKey="value" radius={[10, 10, 0, 0]}>
                      {sentimentDist.map((_, idx) => (
                        <Cell key={idx} fill={idx === 0 ? '#22c55e' : '#ef4444'} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="mt-3 text-sm text-slate-400">
                Positive: {positivePercent}% • Negative: {negativePercent}%
              </div>
              {topComplaintCategories.length ? (
                <div className="mt-3 text-sm text-slate-200">Top complaints: {topComplaintCategories.slice(0, 3).join(', ')}</div>
              ) : null}
            </SectionCard>
          </div>

          <div className="grid gap-6 xl:grid-cols-[1fr_1fr]">
            <SectionCard title="Top Market Trends" eyebrow="Leaderboard">
              {trendLeaderboard.length ? (
                <div className="space-y-3">
                  {trendLeaderboard.map((t) => (
                    <div key={t.trend_name} className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <div className="text-sm font-semibold text-white">{t.trend_name}</div>
                          <div className="mt-1 text-xs text-slate-400">Confidence: {t.confidence_score}</div>
                        </div>
                        <div className="text-sm text-teal-200">{t.growth_rate}%</div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No trend data.</div>
              )}
            </SectionCard>

            <SectionCard title="Competitor Activity Feed" eyebrow="Recent market actions">
              {competitorEvents.length ? (
                <div className="space-y-3">
                  {competitorEvents.slice(0, 6).map((e, idx) => (
                    <div key={e.id || idx} className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                      <div className="flex items-center justify-between gap-3">
                        <div className="text-sm font-semibold text-white">{e.event_type || e.title || 'Competitor event'}</div>
                        <div className="text-xs text-slate-400">{formatDate(e.detected_at)}</div>
                      </div>
                      {e.description ? <div className="mt-2 text-sm text-slate-200">{e.description}</div> : null}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No competitor events.</div>
              )}
            </SectionCard>
          </div>

          <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
            <SectionCard title="Regulatory Alerts" eyebrow="Compliance risk signals">
              {regulatoryAnalyses.length ? (
                <div className="space-y-3">
                  {regulatoryAnalyses.slice(0, 8).map((a, idx) => {
                    const bucket = statusBucket(a.impact_level || (safeNum(a.risk_score, 0) >= 70 ? 'High' : 'Low'));
                    const color = severityColor[bucket] || '#94a3b8';
                    return (
                      <div key={a.id || idx} className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
                              <div className="text-xs uppercase tracking-[0.25em] text-slate-400">{bucket}</div>
                            </div>
                            <div className="mt-2 text-sm text-white">{a.title || 'Regulatory analysis'}</div>
                          </div>
                          <div className="shrink-0 text-sm text-amber-200">{safeNum(a.risk_score, 0)}</div>
                        </div>
                        <div className="mt-2 text-sm text-slate-200">Impact: {a.impact_level || '—'}</div>
                        <div className="mt-2 text-xs text-slate-400">Compliance Actions</div>
                        <div className="mt-1 text-sm text-slate-200">{Array.isArray(a.recommended_actions) ? a.recommended_actions.length : 0}</div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-5 text-sm text-slate-300">No regulatory analyses.</div>
              )}
            </SectionCard>

            <SectionCard title="Workflow Health" eyebrow="Orchestrator status">
              <div className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                <div className="flex items-center gap-2">
                  <Info className="h-4 w-4 text-teal-300" />
                  <div className="text-xs uppercase tracking-[0.25em] text-slate-400">Latest Run</div>
                </div>
                <div className="mt-2 text-sm text-white">{lastRunStatus}</div>
                <div className="mt-3 text-sm text-slate-200">{(workflowsRes as any)?.execution_summary || '—'}</div>
                <div className="mt-3 text-xs text-slate-400">Compliance actions in alerts: {complianceActionsCount}</div>
              </div>
            </SectionCard>
          </div>
        </div>
      </main>
    );
  } catch (e) {
    dataError = e instanceof Error ? e.message : 'Failed to load dashboard.';
  }

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
          <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-5xl">Dashboard</h1>
          <p className="mt-4 text-sm text-slate-300">{dataError}</p>
        </header>
      </div>
    </main>
  );
}

