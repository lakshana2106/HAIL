'use client';

import React, { useState, useMemo } from 'react';
import Link from 'next/link';
import { SectionCard } from '@/components/SectionCard';
import { Newspaper, Building2, ShieldAlert, MessageSquare, Search, Filter, Clock, ChevronRight } from 'lucide-react';

type FeedItem = {
  id: string;
  type: 'News' | 'Regulation' | 'Competitor' | 'Sentiment';
  title: string;
  summary: string;
  impact: 'High' | 'Medium' | 'Low';
  time: string;
};

const mockFeed: FeedItem[] = [
  { id: '1', type: 'Regulation', title: 'RBI Digital Lending Phase 2', summary: 'New disclosure mandates for fintech partners and NBFCs.', impact: 'High', time: '2h ago' },
  { id: '2', type: 'Competitor', title: 'HDFC Instant Loan Launch', summary: 'AI-driven instant credit approval for salary account holders.', impact: 'Medium', time: '4h ago' },
  { id: '3', type: 'News', title: 'Global UPI Expansion', summary: 'NPCI partners with EU banks for cross-border payments.', impact: 'Low', time: '6h ago' },
  { id: '4', type: 'Sentiment', title: 'ICICI App Downtime Backlash', summary: '14% spike in negative sentiment following 2-hour outage.', impact: 'High', time: '1d ago' },
];

export default function IntelligenceFeedPage() {
  const [filter, setFilter] = useState('All');
  const [query, setQuery] = useState('');

  const filtered = useMemo(() => {
    return mockFeed.filter(item => {
      const typeMatch = filter === 'All' || item.type === filter;
      const textMatch = item.title.toLowerCase().includes(query.toLowerCase()) || 
                         item.summary.toLowerCase().includes(query.toLowerCase());
      return typeMatch && textMatch;
    });
  }, [filter, query]);

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        
        <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">
           <Link href="/dashboard" className="hover:text-teal-400 transition">Command Center</Link>
           <span>/</span>
           <span className="text-slate-300">Intelligence Feed</span>
        </div>

        <header className="rounded-[32px] border border-white/10 bg-white/5 p-8 shadow-soft backdrop-blur-xl">
          <p className="command-header mb-2">Market Data Stream</p>
          <h1 className="text-4xl font-semibold tracking-tight">Intelligence Feed</h1>
        </header>

        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div className="flex items-center gap-2 overflow-x-auto pb-2 md:pb-0">
            {['All', 'News', 'Regulation', 'Competitor', 'Sentiment'].map(f => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={`rounded-xl px-4 py-2 text-xs font-bold transition ${
                  filter === f ? 'bg-teal-500 text-slate-950' : 'bg-white/5 text-slate-400 hover:bg-white/10'
                }`}
              >
                {f}
              </button>
            ))}
          </div>
          <div className="relative">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-500" />
            <input
              type="text"
              placeholder="Search signals..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="glass-input pl-11 pr-4 py-2 w-full md:w-64"
            />
          </div>
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          {filtered.map(item => (
            <div key={item.id} className="glass-panel p-6 flex flex-col gap-4 hover:border-white/20 transition group">
              <div className="flex justify-between items-start">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-white/5 group-hover:bg-teal-500/10 transition">
                    {item.type === 'News' && <Newspaper className="h-4 w-4 text-blue-400" />}
                    {item.type === 'Regulation' && <ShieldAlert className="h-4 w-4 text-red-400" />}
                    {item.type === 'Competitor' && <Building2 className="h-4 w-4 text-purple-400" />}
                    {item.type === 'Sentiment' && <MessageSquare className="h-4 w-4 text-amber-400" />}
                  </div>
                  <span className="text-[10px] uppercase font-bold text-slate-500">{item.type}</span>
                </div>
                <span className={`impact-badge-${item.impact.toLowerCase()}`}>{item.impact} Impact</span>
              </div>
              <div>
                <h4 className="text-lg font-semibold text-white mb-2 group-hover:text-teal-300 transition">{item.title}</h4>
                <p className="text-sm text-slate-400 leading-relaxed">{item.summary}</p>
              </div>
              <div className="flex items-center justify-between mt-2 pt-4 border-t border-white/5">
                <div className="flex items-center gap-2 text-[10px] font-bold text-slate-500 uppercase">
                  <Clock className="h-3 w-3" />
                  <span>{item.time}</span>
                </div>
                <button className="flex items-center gap-1 text-[10px] font-bold text-teal-400 hover:text-teal-300 uppercase tracking-widest group/btn">
                  Analyze <ChevronRight className="h-3 w-3 group-hover/btn:translate-x-1 transition-transform" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </main>
  );
}
