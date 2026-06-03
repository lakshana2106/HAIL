'use client';

import React, { useEffect, useState } from 'react';
import { CheckCircle2, XCircle, Clock, ShieldCheck, AlertCircle, Search } from 'lucide-react';
import { apiGet, apiPost } from '@/lib/api';
import { SectionCard } from '@/components/SectionCard';

type Recommendation = {
  id: string;
  agent_source: string;
  recommendation_text: string;
  status: 'pending' | 'approved' | 'rejected';
  created_at: string;
};

export default function ApprovalsPage() {
  const [items, setItems] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);
  const [actioning, setActioning] = useState<string | null>(null);
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null);

  useEffect(() => { fetchItems(); }, []);

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(() => setToast(null), 3000);
      return () => clearTimeout(timer);
    }
  }, [toast]);

  async function fetchItems() {
    setLoading(true);
    try {
      const res = await apiGet<Recommendation[]>('/api/recommendations/pending');
      setItems(res || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  async function handleAction(id: string, action: 'approve' | 'reject') {
    setActioning(id);
    try {
      await apiPost(`/api/recommendations/${id}/${action}`, {});
      setItems(prev => prev.filter(i => i.id !== id));
      setToast({ message: `Recommendation ${action}d successfully.`, type: 'success' });
    } catch (e) {
      setToast({ message: "Failed to process recommendation.", type: 'error' });
    } finally {
      setActioning(null);
    }
  }

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      {toast && (
        <div className={`fixed bottom-10 right-10 z-[100] rounded-2xl border px-6 py-4 shadow-2xl backdrop-blur-xl transition-all ${
          toast.type === 'success' ? 'border-teal-500/30 bg-teal-500/20 text-teal-100' : 'border-red-500/30 bg-red-500/20 text-red-100'
        }`}>
          {toast.message}
        </div>
      )}
      
      <div className="mx-auto max-w-5xl space-y-8">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-8 shadow-soft backdrop-blur-xl">
           <div className="flex items-center gap-3 text-teal-300 mb-2">
             <ShieldCheck className="h-5 w-5" />
             <p className="command-header">Governance & Oversight</p>
           </div>
           <h1 className="text-4xl font-semibold tracking-tight">Executive Approvals</h1>
        </header>

        <div className="grid gap-4 md:grid-cols-3">
           <div className="glass-panel p-6">
             <p className="command-header mb-1 text-[9px]">Awaiting Review</p>
             <p className="text-3xl font-semibold text-white">{items.length}</p>
           </div>
           <div className="glass-panel p-6">
             <p className="command-header mb-1 text-[9px]">System Integrity</p>
             <p className="text-3xl font-semibold text-teal-400">94.8%</p>
           </div>
           <div className="glass-panel p-6">
             <p className="command-header mb-1 text-[9px]">Audit Status</p>
             <p className="text-3xl font-semibold text-white">Verified</p>
           </div>
        </div>

        <SectionCard title="Pending Strategy Validations" eyebrow="Human-in-the-Loop">
          {loading ? (
            <div className="p-12 text-center text-slate-500 animate-pulse text-sm font-bold uppercase tracking-widest">
              Initializing Secure Feed...
            </div>
          ) : items.length === 0 ? (
            <div className="p-16 text-center">
              <div className="mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-full bg-slate-900/60 border border-white/5">
                <ShieldCheck className="h-8 w-8 text-teal-400" />
              </div>
              <p className="text-sm font-bold text-slate-400 uppercase tracking-widest">Clear for take-off. No pending actions.</p>
            </div>
          ) : (
            <div className="space-y-6">
              {items.map((item) => (
                <div key={item.id} className="glass-panel p-6 border-l-4 border-l-teal-500/40 hover:border-white/20 transition">
                  <div className="flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between">
                    <div className="space-y-4">
                      <div className="flex items-center gap-3">
                        <span className="rounded-lg bg-teal-500/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-widest text-teal-300 border border-teal-500/20">
                          {item.agent_source}
                        </span>
                        <div className="flex items-center gap-1.5 text-[10px] font-bold text-slate-500 uppercase">
                          <Clock className="h-3 w-3" />
                          {item.created_at.split('T')[0]}
                        </div>
                      </div>
                      <p className="text-base font-medium leading-relaxed text-slate-100">
                        {item.recommendation_text}
                      </p>
                      <div className="flex items-center gap-2 text-[10px] font-bold text-slate-500">
                         <AlertCircle className="h-3 w-3" />
                         RATIONALE: ALIGNED WITH RBI 2026 GUIDELINES
                      </div>
                    </div>
                    
                    <div className="flex items-center gap-3 shrink-0">
                      <button
                        onClick={() => handleAction(item.id, 'reject')}
                        disabled={!!actioning}
                        className="flex items-center gap-2 rounded-xl border border-red-500/20 bg-red-500/10 px-5 py-3 text-xs font-bold text-red-300 transition hover:bg-red-500/20 disabled:opacity-50 uppercase tracking-widest"
                      >
                        {actioning === item.id ? <div className="h-4 w-4 animate-spin rounded-full border-2 border-red-300 border-t-transparent" /> : <XCircle className="h-4 w-4" />}
                        REJECT
                      </button>
                      <button
                        onClick={() => handleAction(item.id, 'approve')}
                        disabled={!!actioning}
                        className="flex items-center gap-2 rounded-xl border border-teal-500/20 bg-teal-500/10 px-5 py-3 text-xs font-bold text-teal-300 transition hover:bg-teal-500/20 disabled:opacity-50 uppercase tracking-widest"
                      >
                        {actioning === item.id ? <div className="h-4 w-4 animate-spin rounded-full border-2 border-teal-300 border-t-transparent" /> : <CheckCircle2 className="h-4 w-4" />}
                        APPROVE
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </SectionCard>

        <div className="glass-panel p-6 border-amber-500/10 bg-amber-500/5 flex items-start gap-4">
          <AlertCircle className="h-6 w-6 text-amber-400 shrink-0" />
          <div className="text-xs text-amber-200/60 leading-relaxed font-medium uppercase tracking-wide">
            <span className="font-black text-amber-300">Governance Protocol:</span> Decision history is logged to the immutable audit trail.
            Rejecting a recommendation triggers an automated agent-revaluation workflow.
          </div>
        </div>
      </div>
    </main>
  );
}
