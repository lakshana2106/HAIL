'use client';

import { useEffect, useState, useMemo } from 'react';
import { apiGet, apiPost } from '@/lib/api';
import {
  Newspaper,
  Zap,
  ShieldAlert,
  TrendingUp,
  RefreshCw,
  Sparkles,
  Radio,
  BarChart2,
  AlertTriangle,
  Activity,
  ExternalLink,
} from 'lucide-react';

// ─── Types ────────────────────────────────────────────────────────────────────

interface NewsEntity { id: string; entity_name: string; entity_type: string }
interface NewsEventItem { id: string; article_id: string; event_type: string; title: string; summary: string | null; impact_level: string | null; detected_at: string | null }
interface NewsArticle {
  id: string; title: string; source: string | null; url: string | null;
  content: string | null; published_date: string | null; category: string | null;
  sentiment: string | null; impact_score: number | null; created_at: string | null;
  entities: NewsEntity[]; events: NewsEventItem[];
}
interface SourceStat { source: string | null; count: number }
interface TrendingTopic { entity: string; type: string; mentions: number }
interface Analysis {
  summary: string; impact_level: string; affected_entities: string[];
  opportunities: string[]; risks: string[]; recommendations: string[];
}
interface SyncResult { inserted: number; skipped: number; sources_collected: number }

// ─── Helpers ──────────────────────────────────────────────────────────────────

const CATEGORY_COLOR: Record<string, string> = {
  'Regulation':        'bg-purple-500/20 text-purple-300 border-purple-500/30',
  'Product Launch':    'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
  'Partnership':       'bg-blue-500/20 text-blue-300 border-blue-500/30',
  'Acquisition':       'bg-amber-500/20 text-amber-300 border-amber-500/30',
  'Funding Round':     'bg-teal-500/20 text-teal-300 border-teal-500/30',
  'Security Incident': 'bg-red-500/20 text-red-300 border-red-500/30',
  'Market Expansion':  'bg-indigo-500/20 text-indigo-300 border-indigo-500/30',
  'Banking':           'bg-sky-500/20 text-sky-300 border-sky-500/30',
  'FinTech':           'bg-violet-500/20 text-violet-300 border-violet-500/30',
  'General':           'bg-slate-500/20 text-slate-300 border-slate-500/30',
};
const IMPACT_COLOR: Record<string, string> = {
  High: 'text-red-300', Medium: 'text-amber-300', Low: 'text-emerald-300',
};
const SENTIMENT_COLOR: Record<string, string> = {
  positive: 'text-emerald-400', negative: 'text-red-400', neutral: 'text-slate-400',
};
const ENTITY_TYPE_COLOR: Record<string, string> = {
  Bank: 'bg-teal-500/20 text-teal-300', FinTech: 'bg-purple-500/20 text-purple-300',
  Regulation: 'bg-amber-500/20 text-amber-300', Technology: 'bg-blue-500/20 text-blue-300',
  Organization: 'bg-slate-500/20 text-slate-300', Product: 'bg-emerald-500/20 text-emerald-300',
};

function CategoryBadge({ cat }: { cat: string | null }) {
  const c = CATEGORY_COLOR[cat ?? ''] ?? CATEGORY_COLOR['General'];
  return <span className={`inline-block rounded-full border px-2 py-0.5 text-xs font-medium ${c}`}>{cat ?? 'General'}</span>;
}

function ImpactBar({ score }: { score: number | null }) {
  const pct = Math.round((score ?? 0) * 100);
  const color = pct >= 80 ? 'bg-red-500' : pct >= 60 ? 'bg-amber-500' : 'bg-emerald-500';
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-24 overflow-hidden rounded-full bg-white/10">
        <div className={`h-full rounded-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs text-slate-400">{pct}%</span>
    </div>
  );
}

function fmtDate(iso: string | null) {
  if (!iso) return '—';
  return new Date(iso).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

// ─── Fallback data ────────────────────────────────────────────────────────────

const FALLBACK: NewsArticle[] = [
  { id: '1', title: 'PhonePe launches AI-based credit scoring', source: 'FinTech Blog', url: null, content: 'PhonePe introduced an AI-based credit scoring model to speed up small-ticket lending decisions.', published_date: new Date().toISOString(), category: 'Product Launch', sentiment: 'positive', impact_score: 0.92, created_at: null, entities: [{ id: 'e1', entity_name: 'PhonePe', entity_type: 'FinTech' }], events: [] },
  { id: '2', title: 'RBI issues updated digital lending guidance', source: 'RBI', url: null, content: 'The RBI released updated guidance for digital lending and disclosure practices.', published_date: new Date().toISOString(), category: 'Regulation', sentiment: 'neutral', impact_score: 0.97, created_at: null, entities: [{ id: 'e2', entity_name: 'RBI', entity_type: 'Regulation' }], events: [] },
  { id: '3', title: 'HDFC Bank partners with AI document verification startup', source: 'Banking News', url: null, content: 'A partnership aims to reduce onboarding time for retail customers.', published_date: new Date().toISOString(), category: 'Partnership', sentiment: 'positive', impact_score: 0.81, created_at: null, entities: [{ id: 'e3', entity_name: 'HDFC Bank', entity_type: 'Bank' }], events: [] },
];

// ─── Article card ──────────────────────────────────────────────────────────────

function ArticleCard({ article, onAnalyze, active }: { article: NewsArticle; onAnalyze: (id: string) => void; active: boolean }) {
  return (
    <article className={`rounded-2xl border p-4 transition-colors cursor-pointer ${active ? 'border-indigo-500/50 bg-indigo-950/30' : 'border-white/10 bg-slate-950/40 hover:bg-white/5'}`}>
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <CategoryBadge cat={article.category} />
            {article.sentiment && (
              <span className={`text-xs font-medium ${SENTIMENT_COLOR[article.sentiment] ?? 'text-slate-400'}`}>
                {article.sentiment}
              </span>
            )}
            {article.source && <span className="text-xs text-slate-500">{article.source}</span>}
            <span className="text-xs text-slate-600">{fmtDate(article.published_date)}</span>
          </div>
          <h3 className="text-sm font-semibold text-white leading-snug">{article.title}</h3>
          {article.content && (
            <p className="mt-1 text-xs text-slate-400 line-clamp-2">{article.content}</p>
          )}
          <div className="mt-2 flex flex-wrap gap-1">
            {article.entities.slice(0, 4).map((e) => (
              <span key={e.id} className={`rounded-full px-2 py-0.5 text-[10px] font-medium ${ENTITY_TYPE_COLOR[e.entity_type] ?? 'bg-slate-500/20 text-slate-300'}`}>
                {e.entity_name}
              </span>
            ))}
          </div>
        </div>
        <div className="flex flex-col items-end gap-2 shrink-0">
          <ImpactBar score={article.impact_score} />
          <div className="flex items-center gap-1">
            {article.url && (
              <a href={article.url} target="_blank" rel="noopener noreferrer" onClick={(e) => e.stopPropagation()} className="rounded-full p-1 text-slate-400 hover:text-white transition-colors">
                <ExternalLink className="h-3.5 w-3.5" />
              </a>
            )}
            <button onClick={() => onAnalyze(article.id)} className="flex items-center gap-1 rounded-full bg-indigo-600/30 border border-indigo-500/30 px-2.5 py-1 text-xs text-indigo-300 hover:bg-indigo-600/50 transition-colors">
              <Sparkles className="h-3 w-3" /> AI
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}

// ─── Analysis panel ───────────────────────────────────────────────────────────

function AnalysisPanel({ analysis, title, onClose }: { analysis: Analysis; title: string; onClose: () => void }) {
  const impactColor = IMPACT_COLOR[analysis.impact_level] ?? 'text-slate-300';
  return (
    <div className="rounded-3xl border border-indigo-500/30 bg-indigo-950/40 p-5 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Sparkles className="h-4 w-4 text-indigo-300" />
          <h3 className="text-sm font-semibold text-white line-clamp-1">{title}</h3>
        </div>
        <div className="flex items-center gap-3">
          <span className={`text-xs font-semibold ${impactColor}`}>{analysis.impact_level} Impact</span>
          <button onClick={onClose} className="text-slate-400 hover:text-white text-sm">✕</button>
        </div>
      </div>
      {analysis.summary && <p className="text-xs text-slate-300 leading-relaxed">{analysis.summary}</p>}
      <div className="grid gap-3 sm:grid-cols-2">
        {[
          { label: 'Affected Entities', items: analysis.affected_entities, color: 'text-sky-300' },
          { label: 'Opportunities',     items: analysis.opportunities,     color: 'text-emerald-300' },
          { label: 'Risks',             items: analysis.risks,             color: 'text-red-300' },
        ].map(({ label, items, color }) => items.length > 0 && (
          <div key={label}>
            <p className={`mb-1 text-[10px] font-semibold uppercase tracking-wider ${color}`}>{label}</p>
            <ul className="space-y-0.5">{items.map((it, i) => <li key={i} className="text-xs text-slate-300">• {it}</li>)}</ul>
          </div>
        ))}
      </div>
      {analysis.recommendations.length > 0 && (
        <div className="rounded-2xl border border-indigo-500/20 bg-indigo-900/20 p-3">
          <p className="mb-1.5 text-[10px] font-semibold uppercase tracking-wider text-indigo-300">Recommendations</p>
          <ul className="space-y-0.5">{analysis.recommendations.map((r, i) => <li key={i} className="text-xs text-slate-200">→ {r}</li>)}</ul>
        </div>
      )}
    </div>
  );
}

// ─── Page ─────────────────────────────────────────────────────────────────────

const CATEGORIES = ['All', 'Regulation', 'Product Launch', 'Partnership', 'Acquisition', 'Funding Round', 'Security Incident', 'Market Expansion'];

export default function NewsPage() {
  const [articles, setArticles] = useState<NewsArticle[]>([]);
  const [events, setEvents] = useState<NewsEventItem[]>([]);
  const [stats, setStats] = useState<SourceStat[]>([]);
  const [trending, setTrending] = useState<TrendingTopic[]>([]);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [analysisTitle, setAnalysisTitle] = useState('');
  const [activeId, setActiveId] = useState<string | null>(null);
  const [syncing, setSyncing] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [filterCat, setFilterCat] = useState('All');
  const [syncResult, setSyncResult] = useState<SyncResult | null>(null);

  const load = async () => {
    try {
      const [arts, evts, st, tr] = await Promise.all([
        apiGet<NewsArticle[]>('/api/news?limit=50'),
        apiGet<NewsEventItem[]>('/api/news/events?limit=30'),
        apiGet<SourceStat[]>('/api/news/stats'),
        apiGet<TrendingTopic[]>('/api/news/trending?limit=8'),
      ]);
      setArticles(Array.isArray(arts) ? arts : FALLBACK);
      setEvents(Array.isArray(evts) ? evts : []);
      setStats(Array.isArray(st) ? st : []);
      setTrending(Array.isArray(tr) ? tr : []);
    } catch {
      setArticles(FALLBACK);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const handleSync = async () => {
    setSyncing(true);
    setSyncResult(null);
    try {
      const r = await apiPost<SyncResult>('/api/news/sync', {});
      setSyncResult(r);
      await load();
    } catch (e) { console.error(e); }
    finally { setSyncing(false); }
  };

  const handleAnalyze = async (id: string, title: string) => {
    setActiveId(id);
    setAnalyzing(true);
    setAnalysis(null);
    setAnalysisTitle(title);
    try {
      const r = await apiPost<Analysis>('/api/news/analyze', { article_id: id });
      setAnalysis(r);
    } catch (e) { console.error(e); }
    finally { setAnalyzing(false); }
  };

  const filtered = useMemo(() =>
    filterCat === 'All' ? articles : articles.filter((a) => a.category === filterCat),
    [articles, filterCat],
  );

  const highImpact = articles.filter((a) => (a.impact_score ?? 0) >= 0.85);
  const totalEvents = events.length;
  const maxCount = Math.max(...stats.map((s) => s.count), 1);

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">

        {/* Header */}
        <div className="flex items-center justify-between flex-wrap gap-3">
          <div>
            <h1 className="text-2xl font-bold">News Intelligence</h1>
            <p className="text-sm text-slate-400 mt-0.5">RBI · Banking · FinTech across 7 live sources</p>
          </div>
          <div className="flex items-center gap-3">
            {syncResult && (
              <span className="text-xs text-teal-300 bg-teal-900/30 border border-teal-500/30 rounded-full px-3 py-1">
                +{syncResult.inserted} new · {syncResult.skipped} dupes
              </span>
            )}
            <button onClick={handleSync} disabled={syncing}
              className="flex items-center gap-2 rounded-full bg-teal-600/30 border border-teal-500/30 px-4 py-2 text-sm text-teal-300 hover:bg-teal-600/50 transition-colors disabled:opacity-50">
              <RefreshCw className={`h-4 w-4 ${syncing ? 'animate-spin' : ''}`} />
              {syncing ? 'Syncing…' : 'Sync Sources'}
            </button>
          </div>
        </div>

        {/* Metric cards */}
        <div className="grid gap-4 sm:grid-cols-4">
          {[
            { icon: Newspaper,   label: 'Articles',       value: articles.length,  color: 'text-teal-300' },
            { icon: Zap,         label: 'Events Detected', value: totalEvents,      color: 'text-purple-300' },
            { icon: AlertTriangle, label: 'High Impact',   value: highImpact.length, color: 'text-red-300' },
            { icon: Activity,    label: 'Sources Live',    value: 7,                color: 'text-amber-300' },
          ].map(({ icon: Icon, label, value, color }) => (
            <div key={label} className="rounded-3xl border border-white/10 bg-white/5 p-5">
              <Icon className={`h-5 w-5 ${color}`} />
              <p className="mt-3 text-2xl font-bold">{loading ? '…' : value}</p>
              <p className="text-xs text-slate-400 mt-0.5">{label}</p>
            </div>
          ))}
        </div>

        {/* Main layout */}
        <div className="grid gap-6 lg:grid-cols-[1fr_320px]">

          {/* Left: feed + filter */}
          <div className="space-y-4">
            {/* Category filter */}
            <div className="flex flex-wrap gap-2">
              {CATEGORIES.map((cat) => (
                <button key={cat} onClick={() => setFilterCat(cat)}
                  className={`rounded-full border px-3 py-1 text-xs font-medium transition-colors ${filterCat === cat ? 'bg-teal-600/40 border-teal-500/50 text-teal-200' : 'border-white/10 text-slate-400 hover:border-white/20 hover:text-white'}`}>
                  {cat}
                </button>
              ))}
            </div>

            {/* Article list */}
            <div className="space-y-3">
              {loading ? (
                <div className="rounded-2xl border border-white/10 bg-white/5 py-16 text-center text-slate-500 text-sm">Loading news…</div>
              ) : filtered.length === 0 ? (
                <div className="rounded-2xl border border-white/10 bg-white/5 py-12 text-center text-slate-500 text-sm">
                  No articles in this category. Try Sync Sources.
                </div>
              ) : (
                filtered.map((a) => (
                  <ArticleCard key={a.id} article={a} active={activeId === a.id} onAnalyze={(id) => handleAnalyze(id, a.title)} />
                ))
              )}
            </div>

            {/* Analysis panel */}
            {analyzing && (
              <div className="rounded-3xl border border-indigo-500/30 bg-indigo-950/40 p-6 text-center text-indigo-300 text-sm">
                <Sparkles className="h-5 w-5 animate-pulse mx-auto mb-2" />
                Generating intelligence analysis…
              </div>
            )}
            {analysis && !analyzing && (
              <AnalysisPanel analysis={analysis} title={analysisTitle} onClose={() => { setAnalysis(null); setActiveId(null); }} />
            )}
          </div>

          {/* Right sidebar */}
          <div className="space-y-4">

            {/* Event timeline */}
            <div className="rounded-3xl border border-white/10 bg-slate-950/40">
              <div className="flex items-center gap-2 px-5 py-4 border-b border-white/10">
                <Radio className="h-4 w-4 text-teal-300" />
                <h2 className="text-sm font-semibold">Event Timeline</h2>
              </div>
              <div className="divide-y divide-white/5 max-h-64 overflow-y-auto">
                {events.length === 0 ? (
                  <p className="px-4 py-8 text-center text-xs text-slate-500">No events yet — sync news first</p>
                ) : events.slice(0, 20).map((ev) => (
                  <div key={ev.id} className="px-4 py-3 space-y-1">
                    <div className="flex items-center justify-between gap-2">
                      <CategoryBadge cat={ev.event_type} />
                      {ev.impact_level && (
                        <span className={`text-[10px] font-semibold ${IMPACT_COLOR[ev.impact_level] ?? 'text-slate-400'}`}>{ev.impact_level}</span>
                      )}
                    </div>
                    <p className="text-xs text-slate-300 line-clamp-2">{ev.title}</p>
                    <p className="text-[10px] text-slate-600">{fmtDate(ev.detected_at)}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Trending topics */}
            <div className="rounded-3xl border border-white/10 bg-slate-950/40">
              <div className="flex items-center gap-2 px-5 py-4 border-b border-white/10">
                <TrendingUp className="h-4 w-4 text-amber-300" />
                <h2 className="text-sm font-semibold">Trending Entities</h2>
              </div>
              <div className="p-4 space-y-2">
                {trending.length === 0 ? (
                  <p className="text-center text-xs text-slate-500 py-4">Sync news to populate trends</p>
                ) : trending.map((t) => (
                  <div key={t.entity} className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-1.5 min-w-0">
                      <span className={`shrink-0 rounded-full px-1.5 py-0.5 text-[9px] font-medium ${ENTITY_TYPE_COLOR[t.type] ?? 'bg-slate-500/20 text-slate-300'}`}>{t.type}</span>
                      <span className="text-xs text-slate-200 truncate">{t.entity}</span>
                    </div>
                    <span className="text-xs text-slate-400 shrink-0">{t.mentions}×</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Source stats */}
            <div className="rounded-3xl border border-white/10 bg-slate-950/40">
              <div className="flex items-center gap-2 px-5 py-4 border-b border-white/10">
                <BarChart2 className="h-4 w-4 text-purple-300" />
                <h2 className="text-sm font-semibold">Source Statistics</h2>
              </div>
              <div className="p-4 space-y-3">
                {stats.length === 0 ? (
                  <p className="text-center text-xs text-slate-500 py-4">No data yet</p>
                ) : stats.map((s) => (
                  <div key={s.source} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="text-slate-300 truncate">{s.source ?? 'Unknown'}</span>
                      <span className="text-slate-400 shrink-0 ml-2">{s.count}</span>
                    </div>
                    <div className="h-1 w-full rounded-full bg-white/10 overflow-hidden">
                      <div className="h-full rounded-full bg-teal-500" style={{ width: `${(s.count / maxCount) * 100}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Impact alerts */}
            {highImpact.length > 0 && (
              <div className="rounded-3xl border border-red-500/20 bg-red-950/20">
                <div className="flex items-center gap-2 px-5 py-4 border-b border-red-500/20">
                  <ShieldAlert className="h-4 w-4 text-red-300" />
                  <h2 className="text-sm font-semibold text-red-200">Impact Alerts</h2>
                </div>
                <div className="divide-y divide-red-500/10">
                  {highImpact.slice(0, 5).map((a) => (
                    <div key={a.id} className="px-4 py-3">
                      <p className="text-xs font-semibold text-white line-clamp-2">{a.title}</p>
                      <div className="mt-1 flex items-center gap-2">
                        <ImpactBar score={a.impact_score} />
                        <span className="text-[10px] text-slate-500">{a.source}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

          </div>
        </div>
      </div>
    </main>
  );
}
