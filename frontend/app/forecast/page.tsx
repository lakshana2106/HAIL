import React from 'react';
import Link from 'next/link';
import { SectionCard } from '@/components/SectionCard';
import { TrendingUp, Sparkles, AlertTriangle, Target, Activity } from 'lucide-react';

export default function ForecastCenterPage() {
  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-8">
        <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
           <Link href="/dashboard" className="hover:text-teal-400 transition">Command Center</Link>
           <span>/</span>
           <span className="text-slate-300">Predictive Modeling</span>
        </div>
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-8 shadow-soft backdrop-blur-xl">
          <div className="flex items-center gap-3 text-teal-300 mb-2">
            <Sparkles className="h-5 w-5" />
            <p className="command-header">Predictive Modeling</p>
          </div>
          <h1 className="text-4xl font-semibold tracking-tight">Forecast Center</h1>
        </header>

        <div className="grid gap-6 md:grid-cols-2">
          <SectionCard title="30-Day Market Outlook" eyebrow="Short-Term Projection">
            <div className="glass-panel p-8 flex flex-col items-center justify-center text-center space-y-4">
              <div className="h-16 w-16 rounded-full bg-teal-500/10 flex items-center justify-center border border-teal-500/20">
                <TrendingUp className="h-8 w-8 text-teal-400" />
              </div>
              <div>
                <p className="text-4xl font-bold text-white tracking-tighter">+4.2%</p>
                <p className="text-xs uppercase font-bold text-teal-400 tracking-widest mt-1">Growth (Bullish)</p>
              </div>
              <p className="text-sm text-slate-400 max-w-xs leading-relaxed">
                Driven by accelerated digital adoption and new UPI cross-border partnerships.
              </p>
            </div>
          </SectionCard>

          <SectionCard title="90-Day Risk Exposure" eyebrow="Mid-Term Projection">
            <div className="glass-panel p-8 flex flex-col items-center justify-center text-center space-y-4 border-amber-500/10">
              <div className="h-16 w-16 rounded-full bg-amber-500/10 flex items-center justify-center border border-amber-500/20">
                <AlertTriangle className="h-8 w-8 text-amber-400" />
              </div>
              <div>
                <p className="text-4xl font-bold text-white tracking-tighter">High</p>
                <p className="text-xs uppercase font-bold text-amber-400 tracking-widest mt-1">Volatility Expected</p>
              </div>
              <p className="text-sm text-slate-400 max-w-xs leading-relaxed">
                Potential regulatory adjustments in digital lending likely to increase compliance overhead.
              </p>
            </div>
          </SectionCard>
        </div>

        <div className="grid gap-6 xl:grid-cols-3">
          <SectionCard title="Predicted Opportunities" eyebrow="Agent Signals">
            <div className="space-y-3">
              {[
                { title: 'MSME Credit Expansion', conf: '91%' },
                { title: 'Digital Gold Adoption', conf: '84%' },
                { title: 'Tier 3 UPI Growth', conf: '76%' }
              ].map((opp, i) => (
                <div key={i} className="glass-panel p-4 flex justify-between items-center">
                  <span className="text-sm font-medium text-slate-200">{opp.title}</span>
                  <span className="text-xs font-bold text-teal-400">{opp.conf}</span>
                </div>
              ))}
            </div>
          </SectionCard>

          <SectionCard title="System Confidence" eyebrow="Model Reliability">
            <div className="h-full flex flex-col justify-center items-center py-6">
               <div className="relative h-32 w-32 flex items-center justify-center">
                 <div className="absolute inset-0 rounded-full border-4 border-white/5" />
                 <div className="absolute inset-0 rounded-full border-4 border-teal-500 border-t-transparent animate-spin-slow" />
                 <span className="text-3xl font-bold text-white">88%</span>
               </div>
               <p className="mt-4 text-[10px] uppercase font-bold text-slate-500 tracking-widest">Aggregate Score</p>
            </div>
          </SectionCard>

          <SectionCard title="Recommended Strategy" eyebrow="Executive Action">
            <div className="glass-panel p-5 bg-teal-500/5 border-teal-500/20">
              <p className="text-sm text-slate-200 leading-relaxed italic mb-4">
                "We recommend pre-emptive automation of digital verification flows to offset 90-day compliance cost risks."
              </p>
              <button className="w-full rounded-xl bg-teal-500 py-3 text-[10px] font-bold text-slate-950 uppercase tracking-widest">
                Initiate Preparation
              </button>
            </div>
          </SectionCard>
        </div>
      </div>
    </main>
  );
}
