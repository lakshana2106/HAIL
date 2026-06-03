'use client';

import { useEffect, useState } from 'react';
import { apiGet, apiPost } from '@/lib/api';
import {
  Building2,
  Zap,
  TrendingUp,
  AlertTriangle,
  RefreshCw,
  ChevronDown,
  ChevronUp,
  Sparkles,
  Activity,
} from 'lucide-react';

// ─── Types ───────────────────────────────────────────────────────────────────

interface Product {
  id: string;
  product_name: string;
  category: string | null;
  interest_rate: number | null;
  features: string[] | null;
  last_updated: string | null;
}

interface Competitor {
  id: string;
  company_name: string;
  website: string | null;
  sector: string | null;
  description: string | null;
  created_at: string | null;
  products: Product[];
}

interface CompetitorEvent {
  id: string;
  competitor_id: string;
  event_type: string;
  title: string;
  description: string | null;
  detected_at: string | null;
}

interface Analysis {
  competitor: string;
  market_position: string;
  feature_gaps: string[];
  pricing_insights: string[];
  opportunities: string[];
  threats: string[];
  recommendations: string[];
}

// ─── Helpers ─────────────────────────────────────────────────────────────────

const EVENT_META: Record<string, { label: string; color: string }> = {
  new_product:              { label: 'New Product',    color: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30' },
  pricing_change:           { label: 'Pricing Change', color: 'bg-amber-500/20 text-amber-300 border-amber-500/30' },
  feature_addition:         { label: 'Feature Added',  color: 'bg-blue-500/20 text-blue-300 border-blue-500/30' },
  product_removal:          { label: 'Removed',        color: 'bg-red-500/20 text-red-300 border-red-500/30' },
  strategic_announcement:   { label: 'Strategic',      color: 'bg-purple-500/20 text-purple-300 border-purple-500/30' },
  scrape:                   { label: 'Synced',         color: 'bg-slate-500/20 text-slate-300 border-slate-500/30' },
};

function EventBadge({ type }: { type: string }) {
  const meta = EVENT_META[type] ?? { label: type, color: 'bg-slate-500/20 text-slate-300 border-slate-500/30' };
  return (
    <span className={`inline-block rounded-full border px-2 py-0.5 text-xs font-medium ${meta.color}`}>
      {meta.label}
    </span>
  );
}

function fmtDate(iso: string | null) {
  if (!iso) return '—';
  return new Date(iso).toLocaleString('en-IN', { dateStyle: 'short', timeStyle: 'short' });
}

// ─── Fallback data ────────────────────────────────────────────────────────────

const FALLBACK_COMPETITORS: Competitor[] = [
  { id: '1', company_name: 'HDFC Bank',         website: 'https://www.hdfcbank.com', sector: 'Banking',  description: 'Large private sector bank.',   created_at: null, products: [] },
  { id: '2', company_name: 'ICICI Bank',         website: 'https://www.icicibank.com', sector: 'Banking', description: 'Digital-first private bank.',  created_at: null, products: [] },
  { id: '3', company_name: 'Axis Bank',          website: 'https://www.axisbank.com', sector: 'Banking',  description: 'Third largest private bank.',  created_at: null, products: [] },
  { id: '4', company_name: 'SBI',                website: 'https://sbi.co.in',         sector: 'Banking',  description: 'Largest public sector bank.',  created_at: null, products: [] },
  { id: '5', company_name: 'Kotak Mahindra Bank',website: 'https://www.kotak.com',     sector: 'Banking',  description: 'Wealth & digital savings.',    created_at: null, products: [] },
  { id: '6', company_name: 'Paytm',              website: 'https://paytm.com',          sector: 'FinTech',  description: 'Super-app payments platform.', created_at: null, products: [] },
  { id: '7', company_name: 'PhonePe',            website: 'https://www.phonepe.com',   sector: 'FinTech',  description: 'UPI & financial services.',    created_at: null, products: [] },
  { id: '8', company_name: 'Razorpay',           website: 'https://razorpay.com',      sector: 'FinTech',  description: 'B2B payments infrastructure.', created_at: null, products: [] },
  { id: '9', company_name: 'CRED',               website: 'https://cred.club',         sector: 'FinTech',  description: 'Credit card rewards platform.', created_at: null, products: [] },
];

// ─── Sub-components ───────────────────────────────────────────────────────────

function CompetitorRow({ comp, onAnalyze }: { comp: Competitor; onAnalyze: (id: string) => void }) {
  const [open, setOpen] = useState(false);
  const topProduct = comp.products[0];

  return (
    <>
      <tr
        className="cursor-pointer border-t border-white/10 transition-colors hover:bg-white/5"
        onClick={() => setOpen(!open)}
      >
        <td className="px-4 py-3">
          <div className="flex items-center gap-2">
            {open ? <ChevronUp className="h-4 w-4 text-slate-400" /> : <ChevronDown className="h-4 w-4 text-slate-400" />}
            <span className="font-semibold text-white">{comp.company_name}</span>
          </div>
        </td>
        <td className="px-4 py-3">
          <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${comp.sector === 'FinTech' ? 'bg-purple-500/20 text-purple-300' : 'bg-teal-500/20 text-teal-300'}`}>
            {comp.sector ?? '—'}
          </span>
        </td>
        <td className="px-4 py-3 text-slate-300">{topProduct?.product_name ?? '—'}</td>
        <td className="px-4 py-3 text-slate-300">
          {topProduct?.interest_rate != null ? `${topProduct.interest_rate}%` : '—'}
        </td>
        <td className="px-4 py-3 text-slate-400 text-xs">{comp.products.length} products</td>
        <td className="px-4 py-3">
          <button
            onClick={(e) => { e.stopPropagation(); onAnalyze(comp.id); }}
            className="flex items-center gap-1 rounded-full bg-indigo-600/30 px-3 py-1 text-xs text-indigo-300 hover:bg-indigo-600/50 transition-colors border border-indigo-500/30"
          >
            <Sparkles className="h-3 w-3" /> Analyze
          </button>
        </td>
      </tr>
      {open && comp.products.length > 0 && (
        <tr className="border-t border-white/5 bg-slate-950/60">
          <td colSpan={6} className="px-6 py-4">
            <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
              {comp.products.map((p) => (
                <div key={p.id} className="rounded-2xl border border-white/10 bg-white/5 p-3">
                  <p className="text-sm font-semibold text-white">{p.product_name}</p>
                  {p.interest_rate != null && (
                    <p className="mt-1 text-xs text-teal-300">{p.interest_rate}% p.a.</p>
                  )}
                  {p.features && p.features.length > 0 && (
                    <ul className="mt-2 space-y-0.5">
                      {p.features.slice(0, 4).map((f, i) => (
                        <li key={i} className="text-xs text-slate-400 truncate">• {f}</li>
                      ))}
                    </ul>
                  )}
                  <p className="mt-2 text-[10px] text-slate-600">Updated {fmtDate(p.last_updated)}</p>
                </div>
              ))}
            </div>
          </td>
        </tr>
      )}
    </>
  );
}

function AnalysisPanel({ analysis, onClose }: { analysis: Analysis; onClose: () => void }) {
  return (
    <div className="rounded-3xl border border-indigo-500/30 bg-indigo-950/40 p-6 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-indigo-300" />
          <h3 className="text-lg font-semibold text-white">AI Analysis: {analysis.competitor}</h3>
        </div>
        <button onClick={onClose} className="text-slate-400 hover:text-white text-sm">✕</button>
      </div>

      {analysis.market_position && (
        <p className="text-sm text-slate-300 leading-relaxed">{analysis.market_position}</p>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        {[
          { title: 'Feature Gaps',       items: analysis.feature_gaps,      color: 'text-amber-300' },
          { title: 'Pricing Insights',   items: analysis.pricing_insights,  color: 'text-teal-300' },
          { title: 'Opportunities',      items: analysis.opportunities,     color: 'text-emerald-300' },
          { title: 'Threats',            items: analysis.threats,           color: 'text-red-300' },
        ].map(({ title, items, color }) =>
          items.length > 0 ? (
            <div key={title}>
              <p className={`mb-1 text-xs font-semibold uppercase tracking-wider ${color}`}>{title}</p>
              <ul className="space-y-1">
                {items.map((item, i) => <li key={i} className="text-xs text-slate-300">• {item}</li>)}
              </ul>
            </div>
          ) : null,
        )}
      </div>

      {analysis.recommendations.length > 0 && (
        <div className="rounded-2xl border border-indigo-500/20 bg-indigo-900/20 p-4">
          <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-indigo-300">Recommendations</p>
          <ul className="space-y-1">
            {analysis.recommendations.map((r, i) => <li key={i} className="text-xs text-slate-200">→ {r}</li>)}
          </ul>
        </div>
      )}
    </div>
  );
}

// ─── Page ─────────────────────────────────────────────────────────────────────

export default function CompetitorsPage() {
  const [competitors, setCompetitors] = useState<Competitor[]>([]);
  const [events, setEvents] = useState<CompetitorEvent[]>([]);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [syncing, setSyncing] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const [compsRes, eventsRes] = await Promise.all([
        apiGet<Competitor[]>('/api/competitors'),
        apiGet<CompetitorEvent[]>('/api/competitors/events'),
      ]);
      setCompetitors(Array.isArray(compsRes) ? compsRes : FALLBACK_COMPETITORS);
      setEvents(Array.isArray(eventsRes) ? eventsRes : []);
    } catch {
      setCompetitors(FALLBACK_COMPETITORS);
      setEvents([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const handleSyncAll = async () => {
    setSyncing(true);
    try {
      await apiPost('/api/competitors/sync-all', {});
      await load();
    } catch (e) {
      console.error(e);
    } finally {
      setSyncing(false);
    }
  };

  const handleAnalyze = async (competitorId: string) => {
    setAnalyzing(true);
    setAnalysis(null);
    try {
      const result = await apiPost<Analysis>('/api/competitors/analyze', { competitor_id: competitorId });
      setAnalysis(result);
    } catch (e) {
      console.error(e);
    } finally {
      setAnalyzing(false);
    }
  };

  const bankingCount = competitors.filter((c) => c.sector === 'Banking').length;
  const fintechCount = competitors.filter((c) => c.sector === 'FinTech').length;
  const totalProducts = competitors.reduce((s, c) => s + c.products.length, 0);

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">

        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">Competitor Intelligence</h1>
            <p className="text-sm text-slate-400 mt-0.5">Real-time monitoring of banking & fintech competitors</p>
          </div>
          <button
            onClick={handleSyncAll}
            disabled={syncing}
            className="flex items-center gap-2 rounded-full bg-teal-600/30 border border-teal-500/30 px-4 py-2 text-sm text-teal-300 hover:bg-teal-600/50 transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${syncing ? 'animate-spin' : ''}`} />
            {syncing ? 'Syncing…' : 'Sync All'}
          </button>
        </div>

        {/* Metric cards */}
        <div className="grid gap-4 sm:grid-cols-4">
          {[
            { icon: Building2, label: 'Banks Tracked',    value: bankingCount,   color: 'text-teal-300' },
            { icon: Zap,        label: 'FinTechs Tracked', value: fintechCount,   color: 'text-purple-300' },
            { icon: TrendingUp, label: 'Products Indexed', value: totalProducts,  color: 'text-amber-300' },
            { icon: Activity,   label: 'Recent Events',    value: events.length,  color: 'text-red-300' },
          ].map(({ icon: Icon, label, value, color }) => (
            <div key={label} className="rounded-3xl border border-white/10 bg-white/5 p-5">
              <Icon className={`h-5 w-5 ${color}`} />
              <p className="mt-3 text-2xl font-bold text-white">{loading ? '…' : value}</p>
              <p className="text-xs text-slate-400 mt-0.5">{label}</p>
            </div>
          ))}
        </div>

        {/* Main grid */}
        <div className="grid gap-6 lg:grid-cols-[1fr_340px]">

          {/* Competitor table */}
          <div className="space-y-6">
            <div className="overflow-hidden rounded-3xl border border-white/10 bg-slate-950/40">
              <div className="px-5 py-4 border-b border-white/10">
                <h2 className="text-base font-semibold">Competitor Overview</h2>
                <p className="text-xs text-slate-400 mt-0.5">Click a row to expand products · Click Analyze for AI insights</p>
              </div>
              {loading ? (
                <div className="py-16 text-center text-slate-500 text-sm">Loading competitors…</div>
              ) : (
                <table className="w-full text-left text-sm">
                  <thead className="bg-white/5 text-slate-400 text-xs uppercase tracking-wider">
                    <tr>
                      <th className="px-4 py-3">Competitor</th>
                      <th className="px-4 py-3">Sector</th>
                      <th className="px-4 py-3">Top Product</th>
                      <th className="px-4 py-3">Rate</th>
                      <th className="px-4 py-3">Products</th>
                      <th className="px-4 py-3">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {competitors.map((comp) => (
                      <CompetitorRow key={comp.id} comp={comp} onAnalyze={handleAnalyze} />
                    ))}
                  </tbody>
                </table>
              )}
            </div>

            {/* Analysis panel */}
            {analyzing && (
              <div className="rounded-3xl border border-indigo-500/30 bg-indigo-950/40 p-6 text-center text-indigo-300 text-sm">
                <Sparkles className="h-5 w-5 animate-pulse mx-auto mb-2" />
                Generating AI analysis…
              </div>
            )}
            {analysis && !analyzing && (
              <AnalysisPanel analysis={analysis} onClose={() => setAnalysis(null)} />
            )}
          </div>

          {/* Activity feed */}
          <div className="rounded-3xl border border-white/10 bg-slate-950/40 flex flex-col">
            <div className="px-5 py-4 border-b border-white/10 flex items-center gap-2">
              <Activity className="h-4 w-4 text-teal-300" />
              <h2 className="text-base font-semibold">Recent Activity</h2>
            </div>
            <div className="flex-1 overflow-y-auto divide-y divide-white/5 max-h-[600px]">
              {events.length === 0 ? (
                <div className="py-12 text-center text-slate-500 text-sm px-4">
                  No events yet. Run Sync All to detect competitor changes.
                </div>
              ) : (
                events.slice(0, 30).map((ev) => {
                  const comp = competitors.find((c) => c.id === ev.competitor_id);
                  return (
                    <div key={ev.id} className="px-4 py-3 space-y-1 hover:bg-white/5 transition-colors">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-white truncate">{comp?.company_name ?? 'Unknown'}</span>
                        <EventBadge type={ev.event_type} />
                      </div>
                      <p className="text-xs text-slate-300 line-clamp-2">{ev.title}</p>
                      <p className="text-[10px] text-slate-500">{fmtDate(ev.detected_at)}</p>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </div>

      </div>
    </main>
  );
}
