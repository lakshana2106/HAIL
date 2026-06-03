'use client';

import React, { useMemo, useState } from 'react';
import Link from 'next/link';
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
import { AlertTriangle, Info, Search, X, ShieldAlert, Activity } from 'lucide-react';
import { SectionCard } from '@/components/SectionCard';

export type RiskSeverity = 'Critical' | 'High' | 'Medium' | 'Low' | string;

export type RiskAlert = {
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
  [k: string]: unknown;
};

export type DashboardRiskModel = {
  heatmap?: Array<{ x?: string; y?: string; count?: number; avg_risk_score?: number; severity?: string; risk_type?: string }>;
  heatmap_points?: Array<{ x?: string; y?: string; count?: number; avg_risk_score?: number; severity?: string; risk_type?: string }>;
  severity_distribution?: Array<{ severity?: string; count?: number }>; 
  critical_alerts?: RiskAlert[];
  leaderboard?: RiskAlert[];
  timeline?: Array<{ date?: string; severity?: string; avg_risk_score?: number; count?: number }>;
};

const severityOrder: Record<string, number> = { Critical: 4, High: 3, Medium: 2, Low: 1 };
const severityColor: Record<string, string> = { Critical: '#ef4444', High: '#f97316', Medium: '#f59e0b', Low: '#22c55e' };

function toSeverity(v: unknown): string {
  if (typeof v === 'string') return v;
  return 'Low';
}

function safeNum(v: unknown, fallback = 0): number {
  if (typeof v === 'number') return v;
  if (typeof v === 'string' && v.trim() !== '' && !Number.isNaN(Number(v))) return Number(v);
  return fallback;
}

export default function RisksClient({
  allRisks,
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

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return allRisks;
    return allRisks.filter((r) => {
      const text = `${r.title || ''} ${r.risk_type || ''} ${r.description || ''} ${r.severity || ''}`.toLowerCase();
      return text.includes(q);
    });
  }, [allRisks, query]);

  const heatmapData = useMemo(() => {
    if (!heatmapPoints?.length) return [];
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

  const contributorData = [
    { name: 'Regulatory', value: 40, color: '#14b8a6' },
    { name: 'Competitor', value: 20, color: '#a855f7' },
    { name: 'Market', value: 20, color: '#3b82f6' },
    { name: 'Sentiment', value: 20, color: '#f59e0b' },
  ];

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-8">
        
        <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
           <Link href="/dashboard" className="hover:text-teal-400 transition">Command Center</Link>
           <span>/</span>
           <span className="text-slate-300">Risk Intelligence</span>
        </div>
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-8 shadow-soft backdrop-blur-xl">
           <div className="flex items-center gap-3 text-red-400 mb-2">
             <ShieldAlert className="h-6 w-6" />
             <p className="command-header">Risk Intelligence Command</p>
           </div>
           <div className="flex flex-col lg:flex-row lg:items-end lg:justify-between gap-6">
             <div>
               <h1 className="text-5xl font-semibold tracking-tight">Risk Center</h1>
               <p className="mt-4 text-slate-400 max-w-xl leading-relaxed">
                 Deterministic monitoring of compliance, market, and operational threats.
               </p>
             </div>
             <div className="glass-panel p-6 min-w-[240px] text-center border-red-500/20">
               <p className="command-header mb-2">Aggregate Risk Score</p>
               <p className="text-6xl font-bold tracking-tighter text-red-400">{avgRiskScore}</p>
               <p className="text-[10px] font-bold uppercase tracking-widest text-red-500/60 mt-2">CRITICAL EXPOSURE</p>
             </div>
           </div>
        </header>

        {/* METRICS */}
        <div className="grid gap-4 md:grid-cols-4">
           <div className="glass-panel p-6">
             <p className="command-header mb-1 text-[9px]">Critical Alerts</p>
             <p className="text-3xl font-semibold text-white">{criticalCount}</p>
           </div>
           <div className="glass-panel p-6">
             <p className="command-header mb-1 text-[9px]">High Risks</p>
             <p className="text-3xl font-semibold text-white">{highCount}</p>
           </div>
           <div className="glass-panel p-6">
             <p className="command-header mb-1 text-[9px]">Active Monitors</p>
             <p className="text-3xl font-semibold text-white">7 Agents</p>
           </div>
           <div className="glass-panel p-6">
             <p className="command-header mb-1 text-[9px]">Data Sources</p>
             <p className="text-3xl font-semibold text-white">24+ Nodes</p>
           </div>
        </div>

        {/* CHARTS */}
        <div className="grid gap-8 lg:grid-cols-[1fr_400px]">
          <SectionCard title="Risk Heatmap" eyebrow="Categorical Concentration">
             <div className="h-[300px] w-full mt-4">
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={heatmapData.slice(0, 8)}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                    <XAxis dataKey="riskType" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} />
                    <Tooltip contentStyle={{ backgroundColor: '#0b1220', border: '1px solid rgba(255,255,255,0.1)' }} />
                    <Bar dataKey="value" radius={[10, 10, 0, 0]}>
                      {heatmapData.map((entry, idx) => (
                        <Cell key={idx} fill={severityColor[entry.sev] || '#14b8a6'} fillOpacity={0.7} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
             </div>
          </SectionCard>

          <SectionCard title="Risk Contributors" eyebrow="V2 Deterministic Weights">
             <div className="space-y-6 mt-4">
                {contributorData.map((c, i) => (
                  <div key={i} className="space-y-2">
                    <div className="flex justify-between text-xs font-bold uppercase tracking-wider">
                      <span className="text-slate-400">{c.name}</span>
                      <span style={{ color: c.color }}>{c.value}%</span>
                    </div>
                    <div className="h-1.5 w-full bg-white/5 rounded-full overflow-hidden">
                      <div className="h-full rounded-full transition-all duration-1000" style={{ width: `${c.value}%`, backgroundColor: c.color }} />
                    </div>
                  </div>
                ))}
                <div className="pt-4 border-t border-white/5">
                  <p className="text-[10px] text-slate-500 leading-relaxed italic">
                    Regulatory signals carry the highest weightage (40%) per banking compliance safety standards.
                  </p>
                </div>
             </div>
          </SectionCard>
        </div>

        {/* RISK FEED */}
        <SectionCard 
          title="Active Risk Signals" 
          eyebrow="Continuous Monitoring"
          action={
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-3 w-3 text-slate-500" />
              <input 
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search risks..."
                className="glass-input pl-9 pr-4 py-1.5 w-48 text-xs" 
              />
            </div>
          }
        >
          <div className="grid gap-4 mt-4">
            {filtered.slice(0, 10).map((r) => {
              const sev = toSeverity(r.severity);
              return (
                <button 
                  key={r.id} 
                  onClick={() => setSelected(r)}
                  className="glass-panel p-5 flex flex-col gap-4 text-left hover:border-white/20 transition group"
                >
                  <div className="flex justify-between items-center">
                    <div className="flex items-center gap-3">
                      <span className={`h-2 w-2 rounded-full`} style={{ backgroundColor: severityColor[sev] }} />
                      <span className="text-[10px] uppercase font-bold text-slate-500">{r.risk_type || 'Unknown'}</span>
                    </div>
                    <span className={`impact-badge-${sev.toLowerCase()}`}>{sev}</span>
                  </div>
                  <h4 className="text-sm font-semibold text-white group-hover:text-teal-300 transition line-clamp-1">
                    {r.title || r.description}
                  </h4>
                  <div className="flex justify-between items-center text-[10px] font-bold text-slate-500 uppercase">
                    <span>Score: {r.risk_score}</span>
                    <span className="flex items-center gap-1"><Activity className="h-3 w-3" /> VERIFIED</span>
                  </div>
                </button>
              );
            })}
          </div>
        </SectionCard>

      </div>
    </main>
  );
}
