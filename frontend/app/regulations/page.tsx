import React from 'react';
import { apiGet } from '@/lib/api';
import RegulationsClient, { RegulatoryAnalysisOut } from './RegulationsClient';

type ApiListResponse<T> = {
  data: T[];
  meta?: { total?: number };
};

function safeNum(v: unknown, fallback = 0): number {
  if (typeof v === 'number') return v;
  if (typeof v === 'string' && v.trim() !== '' && !Number.isNaN(Number(v))) return Number(v);
  return fallback;
}

function normalizeDateKey(isoLike: unknown): string {
  if (!isoLike || typeof isoLike !== 'string') return '';
  const d = new Date(isoLike);
  if (Number.isNaN(d.getTime())) return isoLike;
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

  const bucketCounts = (() => {
    const buckets: Record<string, number> = { Critical: 0, High: 0, Medium: 0, Low: 0 };
    for (const a of analyses) {
      const bucket = computeRiskBucket(safeNum(a.risk_score, 0));
      buckets[bucket] = (buckets[bucket] || 0) + 1;
    }
    return Object.keys(buckets).map((k) => ({ severity: k, count: buckets[k] }));
  })();

  const riskScoreSeries = (() => {
    const map: Record<string, number> = {};
    for (const a of analyses) {
      const key = normalizeDateKey(a.created_at);
      if (!key) continue;
      map[key] = (map[key] || 0) + 1;
    }
    return Object.entries(map)
      .sort(([a], [b]) => (a < b ? -1 : 1))
      .map(([date, count]) => ({ date, count }));
  })();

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
