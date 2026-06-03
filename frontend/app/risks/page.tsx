import React from 'react';
import { apiGet } from '@/lib/api';
import RisksClient, { RiskAlert, DashboardRiskModel } from './RisksClient';

type ApiListResponse<T> = {
  data: T[];
  meta?: { total?: number };
};

const severityOrder: Record<string, number> = {
  Critical: 4,
  High: 3,
  Medium: 2,
  Low: 1,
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

export default async function RisksPage() {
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
