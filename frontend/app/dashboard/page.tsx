import React from 'react';
import Link from 'next/link';
import { apiGet } from '@/lib/api';
import { MetricCard } from '@/components/MetricCard';
import { SectionCard } from '@/components/SectionCard';
import { CollaborationTimeline } from '@/components/CollaborationTimeline';
import { ShieldAlert, TrendingUp, Sparkles, CheckCircle2, Clock } from 'lucide-react';

type IntelligenceSignal = {
  time: string;
  text: string;
  type: string;
};

const mockStoryline: IntelligenceSignal[] = [
  { time: '10:05 AM', text: 'RBI issued new KYC circular for digital wallets', type: 'Regulatory' },
  { time: '10:07 AM', text: 'Agents detected significant HDFC competitive response', type: 'Competitor' },
  { time: '10:09 AM', text: 'Critical Risk Alert generated: Compliance exposure High', type: 'Risk' },
  { time: '10:11 AM', text: 'Forecast calibrated: Bullish outlook with volatility risk', type: 'Forecast' },
];

export default async function DashboardPage() {
  // Use existing data but pivot to the new layout
  let dataError: string | null = null;
  let summary = { alerts: 2, score: 8.4, outlook: 'Volatile', opportunities: 5 };

  try {
    // Keep it minimal for the story; real data can be fetched as before
    const [risksRes, alertsRes] = await Promise.all([
      apiGet<any>('/api/risks/high'),
      apiGet<any>('/api/alerts/recent'),
    ]);
  } catch (e) {
    dataError = e instanceof Error ? e.message : 'Failed to load command center.';
  }

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-8">
        
        {/* COMMAND HEADER */}
        <header className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <div className="flex items-center gap-2 text-teal-300 mb-3">
              <Sparkles className="h-4 w-4" />
              <p className="command-header">Executive Intelligence Hub</p>
            </div>
            <h1 className="text-5xl font-semibold tracking-tight lg:text-7xl accent-gradient">Command Center</h1>
          </div>
          <div className="flex gap-4">
            <div className="glass-panel px-6 py-4 flex flex-col items-center justify-center text-center">
              <p className="command-header mb-1 text-[8px]">Predictive Status</p>
              <div className="flex items-center gap-2">
                <div className="h-2 w-2 rounded-full bg-teal-400 animate-pulse" />
                <span className="text-xs font-bold text-teal-300">ACTIVE</span>
              </div>
            </div>
            <div className="glass-panel px-6 py-4">
              <p className="command-header mb-1 text-[8px]">System Confidence</p>
              <span className="text-xl font-semibold tracking-tight">92%</span>
            </div>
          </div>
        </header>

        {/* 1. EXECUTIVE SUMMARY SECTION */}
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <Link href="/risks" className="group">
            <SectionCard title="Critical Alerts" eyebrow="Immediate Action" className="justify-center border-red-500/10 group-hover:border-red-500/30 transition-all">
              <div className="flex items-end gap-3">
                <span className="executive-value text-red-400">{summary.alerts}</span>
                <span className="text-xs text-slate-400 pb-2 uppercase tracking-widest font-bold">Active</span>
              </div>
            </SectionCard>
          </Link>
          <Link href="/risks" className="group">
            <SectionCard title="Risk Score" eyebrow="Deterministic V2" className="justify-center group-hover:border-amber-500/30 transition-all">
              <div className="flex items-end gap-3">
                <span className="executive-value text-amber-400">{summary.score}</span>
                <span className="text-xs text-slate-400 pb-2 uppercase tracking-widest font-bold">CRITICAL</span>
              </div>
            </SectionCard>
          </Link>
          <Link href="/forecast" className="group">
            <SectionCard title="Forecast Outlook" eyebrow="Predictive Engine" className="justify-center group-hover:border-teal-500/30 transition-all">
              <div className="flex items-end gap-3">
                <span className="executive-value text-teal-300">{summary.outlook}</span>
                <span className="text-xs text-slate-400 pb-2 uppercase tracking-widest font-bold">Negative</span>
              </div>
            </SectionCard>
          </Link>
          <Link href="/intelligence" className="group">
            <SectionCard title="Opportunities" eyebrow="Strategic Value" className="justify-center group-hover:border-blue-500/30 transition-all">
              <div className="flex items-end gap-3">
                <span className="executive-value text-blue-400">{summary.opportunities}</span>
                <span className="text-xs text-slate-400 pb-2 uppercase tracking-widest font-bold">Detected</span>
              </div>
            </SectionCard>
          </Link>
        </div>

        {/* 2. LIVE INTELLIGENCE STORYLINE */}
        <div className="grid gap-8 xl:grid-cols-[1fr_400px]">
          <SectionCard title="Intelligence Storyline" eyebrow="Continuous Monitoring">
            <div className="space-y-4">
              {mockStoryline.map((item, i) => (
                <div key={i} className="glass-panel p-5 flex items-center justify-between border-l-4 border-l-teal-500/40">
                  <div className="flex items-center gap-6">
                    <div className="flex items-center gap-2 text-slate-500 min-w-[80px]">
                      <Clock className="h-3 w-3" />
                      <span className="text-[10px] font-bold">{item.time}</span>
                    </div>
                    <p className="text-sm font-medium text-slate-100">{item.text}</p>
                  </div>
                  <span className={`impact-badge-${item.type === 'Risk' ? 'high' : 'low'}`}>
                    {item.type}
                  </span>
                </div>
              ))}
            </div>
          </SectionCard>

          {/* 3. AGENT COLLABORATION PIPELINE */}
          <SectionCard title="Autonomous Orchestration" eyebrow="Agent-to-Agent Logic" className="h-full">
            <CollaborationTimeline />
          </SectionCard>
        </div>

        {/* 4. STRATEGIC RECOMMENDATIONS (HITL) */}
        <SectionCard title="Priority Strategic Actions" eyebrow="Human-in-the-Loop Validation">
          <div className="grid gap-6 md:grid-cols-2">
            <Link href="/approvals" className="group">
              <div className="glass-panel p-6 border-teal-500/20 bg-teal-500/5 group-hover:border-teal-500/40 transition-all h-full">
                <div className="flex justify-between items-start mb-4">
                  <span className="impact-badge-high">High Urgency</span>
                  <span className="text-xs font-bold text-teal-400">94% CONF</span>
                </div>
                <h4 className="text-base font-semibold text-white mb-2">Automate KYC Workflow Updates</h4>
                <p className="text-sm text-slate-300 leading-relaxed mb-6">
                  Directly address RBI's 2026 guidelines by implementing agent-verified digital verification pipelines.
                </p>
                <div className="flex gap-3">
                  <div className="flex-1 rounded-xl bg-teal-500 py-3 text-xs font-bold text-slate-950 hover:bg-teal-400 transition flex items-center justify-center gap-2">
                    <CheckCircle2 className="h-4 w-4" /> REVIEW IN APPROVALS
                  </div>
                </div>
              </div>
            </Link>
            
            <Link href="/approvals" className="group">
              <div className="glass-panel p-6 border-white/5 group-hover:border-white/20 transition-all h-full">
                <div className="flex justify-between items-start mb-4">
                  <span className="impact-badge-medium">Opportunity</span>
                  <span className="text-xs font-bold text-slate-400">81% CONF</span>
                </div>
                <h4 className="text-base font-semibold text-white mb-2">Expansion into MSME Credit</h4>
                <p className="text-sm text-slate-300 leading-relaxed mb-6">
                  Competitors currently show 14% lag in small-ticket digital lending. Recommend aggressive expansion.
                </p>
                <div className="flex gap-3">
                  <div className="flex-1 rounded-xl bg-white/10 py-3 text-xs font-bold text-white hover:bg-white/20 transition flex items-center justify-center gap-2">
                    VIEW DETAILS
                  </div>
                </div>
              </div>
            </Link>
          </div>
        </SectionCard>

      </div>
    </main>
  );
}
