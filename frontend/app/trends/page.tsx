'use client';

import { useCallback, useEffect, useState } from 'react';
import { apiGet, apiPost } from '@/lib/api';
import {
  TrendingUp,
  Zap,
  BarChart2,
  Sparkles,
  RefreshCw,
  Target,
  Activity,
  ChevronDown,
  ChevronUp,
  ArrowUpRight,
} from 'lucide-react';

// ─── Types ────────────────────────────────────────────────────────────────────

interface MarketTrend {
  id: string; trend_name: string; trend_category: string | null;
  trend_score: number | null; growth_rate: number | null;
  confidence_score: number | null; summary: string | null;
  market_impact: string | null; opportunities: string[] | null;
  risks: string[] | null; recommendations: string[] | null;
  detected_date: string | null;
}
interface LeaderboardItem {
  rank: number; trend_name: string; trend_category: string | null;
  trend_score: number; growth_rate: number; confidence_score: number;
  signal_sources: string[];
}
interface TrendAnalysis {
  trend_name: string; summary: string; market_impact: string;
  opportunities: string[]; risks: string[]; recommendations: string[];
}
interface RunResult { trends_detected: number; signals_collected: number; top_trend: string | null }
interface ForecastData { trend: string; forecast_30d: number; forecast_90d: number; history: number[]; confidence_interval: number[] }

// ─── Constants ────────────────────────────────────────────────────────────────

const CATEGORY_COLOR: Record<string, string> = {
  Technology: 'bg-teal-500/20 text-teal-300 border-teal-500/30',
  Regulatory: 'bg-purple-500/20 text-purple-300 border-purple-500/30',
  Product:    'bg-blue-500/20 text-blue-300 border-blue-500/30',
  Customer:   'bg-amber-500/20 text-amber-300 border-amber-500/30',
  Market:     'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
};
const SOURCE_COLOR: Record<string, string> = {
  news:       'bg-sky-500/20 text-sky-300',
  competitor: 'bg-orange-500/20 text-orange-300',
  sentiment:  'bg-pink-500/20 text-pink-300',
  regulatory: 'bg-purple-500/20 text-purple-300',
};
const HEATMAP_COLORS = [
  'bg-teal-900/40', 'bg-teal-700/50', 'bg-teal-600/60',
  'bg-teal-500/70', 'bg-teal-400/80',
];

const FALLBACK_TRENDS: MarketTrend[] = [
  { id: '1', trend_name: 'Agentic AI', trend_category: 'Technology', trend_score: 0.91, growth_rate: 42.0, confidence_score: 0.85, summary: 'AI agents are automating complex banking workflows.', market_impact: 'Transformational shift in banking operations.', opportunities: ['Build AI-powered loan processing'], risks: ['Regulatory lag'], recommendations: ['Pilot agentic workflows Q3'], detected_date: null },
  { id: '2', trend_name: 'Digital Lending', trend_category: 'Product', trend_score: 0.88, growth_rate: 31.0, confidence_score: 0.80, summary: 'Instant digital loan approvals are becoming standard.', market_impact: 'Disruptive pressure on traditional lending.', opportunities: ['Launch instant personal loans'], risks: ['NPA risk from rapid approvals'], recommendations: ['Strengthen credit scoring models'], detected_date: null },
  { id: '3', trend_name: 'Open Banking', trend_category: 'Regulatory', trend_score: 0.84, growth_rate: 35.0, confidence_score: 0.78, summary: 'Account aggregator ecosystem is maturing rapidly.', market_impact: 'New data sharing revenue streams.', opportunities: ['Launch AA-powered products'], risks: ['Data privacy compliance'], recommendations: ['Integrate AA framework by Q4'], detected_date: null },
  { id: '4', trend_name: 'UPI Innovation', trend_category: 'Product', trend_score: 0.86, growth_rate: 28.0, confidence_score: 0.82, summary: 'UPI credit, UPI Lite, and UPI Circle expanding use cases.', market_impact: 'Deeper financial inclusion.', opportunities: ['UPI credit line products'], risks: ['Margin compression'], recommendations: ['Launch UPI credit partnerships'], detected_date: null },
];

// ─── Helpers ──────────────────────────────────────────────────────────────────

function CategoryBadge({ cat }: { cat: string | null }) {
  const c = CATEGORY_COLOR[cat ?? ''] ?? 'bg-slate-500/20 text-slate-300 border-slate-500/30';
  return <span className={`inline-block rounded-full border px-2 py-0.5 text-xs font-medium ${c}`}>{cat ?? '—'}</span>;
}

function ScoreBar({ value, color = 'bg-teal-500' }: { value: number | null; color?: string }) {
  const pct = Math.round((value ?? 0) * 100);
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-24 overflow-hidden rounded-full bg-white/10">
        <div className={`h-full rounded-full ${color} transition-all duration-700`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs text-slate-400">{pct}%</span>
    </div>
  );
}

function MiniSparkline({ data }: { data: number[] }) {
  if (!data.length) return null;
  const min = Math.min(...data);
  const max = Math.max(...data);
  const range = max - min || 1;
  const w = 80;
  const h = 28;
  const pts = data.map((v, i) => `${(i / (data.length - 1)) * w},${h - ((v - min) / range) * h}`).join(' ');
  return (
    <svg width={w} height={h} className="overflow-visible">
      <polyline fill="none" stroke="#2dd4bf" strokeWidth="1.5" strokeLinejoin="round" points={pts} />
      <circle cx={Number(pts.split(' ').pop()!.split(',')[0])} cy={Number(pts.split(' ').pop()!.split(',')[1])} r="2.5" fill="#2dd4bf" />
    </svg>
  );
}

function fmtScore(v: number | null) {
  return v != null ? v.toFixed(2) : '—';
}

// ─── Trend card (expandable) ──────────────────────────────────────────────────

function TrendCard({ trend, onAnalyze, analysis, analyzing }: {
  trend: MarketTrend;
  onAnalyze: (id: string) => void;
  analysis: TrendAnalysis | null;
  analyzing: boolean;
}) {
  const [open, setOpen] = useState(false);
  const score = trend.trend_score ?? 0;
  const growth = trend.growth_rate ?? 0;

  return (
    <div className={`rounded-2xl border transition-colors ${open ? 'border-teal-500/40 bg-teal-950/20' : 'border-white/10 bg-slate-950/40'}`}>
      <button className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left" onClick={() => setOpen(!open)}>
        <div className="flex items-center gap-3 min-w-0">
          {open ? <ChevronUp className="h-4 w-4 shrink-0 text-slate-400" /> : <ChevronDown className="h-4 w-4 shrink-0 text-slate-400" />}
          <span className="font-semibold text-white truncate">{trend.trend_name}</span>
          <CategoryBadge cat={trend.trend_category} />
        </div>
        <div className="flex items-center gap-4 shrink-0">
          <div className="text-right hidden sm:block">
            <p className="text-xs text-slate-500">Score</p>
            <p className="text-sm font-bold text-teal-300">{fmtScore(trend.trend_score)}</p>
          </div>
          <div className="text-right hidden sm:block">
            <p className="text-xs text-slate-500">Growth</p>
            <p className="text-sm font-bold text-emerald-400">+{growth.toFixed(1)}%</p>
          </div>
          <button
            onClick={(e) => { e.stopPropagation(); onAnalyze(trend.id); }}
            disabled={analyzing}
            className="flex items-center gap-1 rounded-full border border-teal-500/30 bg-teal-600/20 px-3 py-1 text-xs text-teal-300 hover:bg-teal-600/40 transition-colors disabled:opacity-50"
          >
            <Sparkles className="h-3 w-3" />
            {analyzing ? 'Analyzing…' : 'AI Deep Dive'}
          </button>
        </div>
      </button>

      {open && (
        <div className="border-t border-white/10 px-5 py-4 space-y-4">
          <div className="grid gap-4 sm:grid-cols-3">
            {[
              { label: 'Trend Score',  value: trend.trend_score,  color: 'bg-teal-500' },
              { label: 'Growth Rate',  value: (trend.growth_rate ?? 0) / 100, color: 'bg-emerald-500' },
              { label: 'Confidence',   value: trend.confidence_score, color: 'bg-indigo-500' },
            ].map(({ label, value, color }) => (
              <div key={label}>
                <p className="mb-1 text-xs text-slate-500">{label}</p>
                <ScoreBar value={value} color={color} />
              </div>
            ))}
          </div>

          {trend.summary && <p className="text-xs leading-relaxed text-slate-300">{trend.summary}</p>}
          {trend.market_impact && (
            <p className="text-xs text-slate-400 italic">{trend.market_impact}</p>
          )}

          {analyzing && (
            <div className="rounded-xl border border-teal-500/20 bg-teal-950/30 p-4 text-center text-xs text-teal-300">
              <Sparkles className="mx-auto mb-1 h-4 w-4 animate-pulse" />
              Generating deep-dive analysis…
            </div>
          )}

          {analysis && !analyzing && (
            <div className="rounded-xl border border-teal-500/20 bg-teal-950/20 p-4 space-y-3">
              <p className="text-xs font-semibold text-teal-300">AI Analysis</p>
              {analysis.summary && <p className="text-xs leading-relaxed text-slate-300">{analysis.summary}</p>}
              <div className="grid gap-3 sm:grid-cols-3">
                {[
                  { label: 'Opportunities', items: analysis.opportunities, color: 'text-emerald-400' },
                  { label: 'Risks',         items: analysis.risks,         color: 'text-red-400' },
                  { label: 'Actions',       items: analysis.recommendations, color: 'text-teal-400' },
                ].map(({ label, items, color }) => items?.length > 0 && (
                  <div key={label}>
                    <p className={`mb-1 text-[10px] font-semibold uppercase tracking-wider ${color}`}>{label}</p>
                    <ul className="space-y-0.5">
                      {items.map((it, i) => <li key={i} className="text-xs text-slate-300">• {it}</li>)}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ─── Heatmap ──────────────────────────────────────────────────────────────────

function TrendHeatmap({ trends }: { trends: MarketTrend[] }) {
  const maxScore = Math.max(...trends.map(t => t.trend_score ?? 0), 0.01);
  return (
    <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
      {trends.slice(0, 12).map((t) => {
        const ratio = (t.trend_score ?? 0) / maxScore;
        const colorIdx = Math.min(Math.floor(ratio * HEATMAP_COLORS.length), HEATMAP_COLORS.length - 1);
        return (
          <div key={t.id} className={`rounded-xl p-3 ${HEATMAP_COLORS[colorIdx]} border border-white/10`}>
            <p className="text-xs font-semibold text-white leading-tight line-clamp-2">{t.trend_name}</p>
            <p className="mt-1 text-[10px] text-teal-300">{fmtScore(t.trend_score)}</p>
            {t.trend_category && (
              <p className="mt-0.5 text-[9px] text-slate-400">{t.trend_category}</p>
            )}
          </div>
        );
      })}
    </div>
  );
}

// ─── Opportunity cards ────────────────────────────────────────────────────────

function OpportunityCards({ trends }: { trends: MarketTrend[] }) {
  if (!trends.length) return (
    <p className="py-8 text-center text-xs text-slate-500">Run analysis to generate opportunity trends</p>
  );
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {trends.map((t) => (
        <div key={t.id} className="rounded-2xl border border-emerald-500/20 bg-emerald-950/20 p-4 space-y-2">
          <div className="flex items-start justify-between gap-2">
            <span className="font-semibold text-white text-sm">{t.trend_name}</span>
            <ArrowUpRight className="h-4 w-4 shrink-0 text-emerald-400" />
          </div>
          <CategoryBadge cat={t.trend_category} />
          {t.summary && <p className="text-xs text-slate-400 line-clamp-2">{t.summary}</p>}
          {t.opportunities && t.opportunities.length > 0 && (
            <ul className="space-y-0.5">
              {t.opportunities.slice(0, 2).map((o, i) => (
                <li key={i} className="text-xs text-emerald-300">→ {o}</li>
              ))}
            </ul>
          )}
          <div className="flex items-center gap-3 pt-1">
            <ScoreBar value={t.trend_score} color="bg-emerald-500" />
            <span className="text-xs text-slate-500">+{(t.growth_rate ?? 0).toFixed(1)}%</span>
          </div>
        </div>
      ))}
    </div>
  );
}

// ─── Page ─────────────────────────────────────────────────────────────────────

export default function TrendsPage() {
  const [trends, setTrends] = useState<MarketTrend[]>([]);
  const [leaderboard, setLeaderboard] = useState<LeaderboardItem[]>([]);
  const [opportunities, setOpportunities] = useState<MarketTrend[]>([]);
  const [forecast, setForecast] = useState<ForecastData | null>(null);
  const [analyses, setAnalyses] = useState<Record<string, TrendAnalysis>>({});
  const [analyzingId, setAnalyzingId] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const [runResult, setRunResult] = useState<RunResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'leaderboard' | 'heatmap' | 'opportunities'>('leaderboard');

  const load = useCallback(async () => {
    try {
      const [tr, lb, opp, fc] = await Promise.all([
        apiGet<MarketTrend[]>('/api/trends?limit=12'),
        apiGet<LeaderboardItem[]>('/api/trends/leaderboard?limit=12'),
        apiGet<MarketTrend[]>('/api/trends/opportunities?limit=6'),
        apiGet<ForecastData>('/api/trends/forecast?trend=Agentic+AI'),
      ]);
      setTrends(Array.isArray(tr) && tr.length > 0 ? tr : FALLBACK_TRENDS);
      setLeaderboard(Array.isArray(lb) ? lb : []);
      setOpportunities(Array.isArray(opp) ? opp : []);
      setForecast(fc ?? null);
    } catch {
      setTrends(FALLBACK_TRENDS);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const handleRun = async () => {
    setRunning(true);
    setRunResult(null);
    try {
      const r = await apiPost<RunResult>('/api/trends/analyze', {});
      setRunResult(r);
      await load();
    } catch (e) { console.error(e); }
    finally { setRunning(false); }
  };

  const handleAnalyze = async (id: string) => {
    setAnalyzingId(id);
    try {
      const r = await apiPost<TrendAnalysis>(`/api/trends/analyze/${id}`, {});
      setAnalyses(prev => ({ ...prev, [id]: r }));
      await load();
    } catch (e) { console.error(e); }
    finally { setAnalyzingId(null); }
  };

  const topTrend = trends[0];
  const avgGrowth = trends.reduce((s, t) => s + (t.growth_rate ?? 0), 0) / Math.max(trends.length, 1);
  const highConf = trends.filter(t => (t.confidence_score ?? 0) > 0.6).length;

  const TABS = [
    { key: 'leaderboard', label: 'Leaderboard', icon: BarChart2 },
    { key: 'heatmap', label: 'Heatmap', icon: Activity },
    { key: 'opportunities', label: 'Opportunities', icon: Target },
  ] as const;

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">

        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold">Trend Intelligence</h1>
            <p className="mt-0.5 text-sm text-slate-400">
              Cross-agent signals from News · Competitor · Sentiment · Regulatory
            </p>
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            {runResult && (
              <span className="rounded-full border border-teal-500/30 bg-teal-900/20 px-3 py-1 text-xs text-teal-300">
                {runResult.trends_detected} trends · {runResult.signals_collected} signals
                {runResult.top_trend && ` · Top: ${runResult.top_trend}`}
              </span>
            )}
            <button
              onClick={handleRun}
              disabled={running}
              className="flex items-center gap-2 rounded-full border border-teal-500/30 bg-teal-600/20 px-4 py-2 text-sm text-teal-300 hover:bg-teal-600/40 transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`h-4 w-4 ${running ? 'animate-spin' : ''}`} />
              {running ? 'Detecting…' : 'Run Detection'}
            </button>
          </div>
        </div>

        {/* Metric cards */}
        <div className="grid gap-4 sm:grid-cols-4">
          {[
            { icon: TrendingUp, label: 'Trends Tracked',  value: trends.length,          color: 'text-teal-300' },
            { icon: Zap,        label: 'Top Trend',        value: topTrend?.trend_name ?? '—', color: 'text-amber-300', small: true },
            { icon: BarChart2,  label: 'Avg Growth Rate',  value: `+${avgGrowth.toFixed(1)}%`, color: 'text-emerald-400' },
            { icon: Activity,   label: 'High Confidence',  value: highConf,               color: 'text-purple-400' },
          ].map(({ icon: Icon, label, value, color, small }) => (
            <div key={label} className="rounded-3xl border border-white/10 bg-white/5 p-5">
              <Icon className={`h-5 w-5 ${color}`} />
              <p className={`mt-3 font-bold ${color} ${small ? 'text-base' : 'text-2xl'}`}>
                {loading ? '…' : value}
              </p>
              <p className="mt-0.5 text-xs text-slate-400">{label}</p>
            </div>
          ))}
        </div>

        {/* Main layout */}
        <div className="grid gap-6 lg:grid-cols-[1fr_300px]">

          {/* Left: trend list */}
          <div className="space-y-3">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">All Trends</p>
            {loading ? (
              <div className="rounded-2xl border border-white/10 bg-white/5 py-16 text-center text-sm text-slate-500">Loading…</div>
            ) : (
              trends.map(t => (
                <TrendCard
                  key={t.id}
                  trend={t}
                  onAnalyze={handleAnalyze}
                  analysis={analyses[t.id] ?? null}
                  analyzing={analyzingId === t.id}
                />
              ))
            )}
          </div>

          {/* Right sidebar */}
          <div className="space-y-4">

            {/* Tab switcher */}
            <div className="flex rounded-xl border border-white/10 bg-white/5 p-1 gap-1">
              {TABS.map(({ key, label, icon: Icon }) => (
                <button
                  key={key}
                  onClick={() => setActiveTab(key)}
                  className={`flex-1 flex items-center justify-center gap-1.5 rounded-lg py-1.5 text-xs font-medium transition-colors ${activeTab === key ? 'bg-white/10 text-white' : 'text-slate-400 hover:text-white'}`}
                >
                  <Icon className="h-3 w-3" /> {label}
                </button>
              ))}
            </div>

            {/* Leaderboard */}
            {activeTab === 'leaderboard' && (
              <div className="rounded-3xl border border-white/10 bg-slate-950/40">
                <div className="flex items-center gap-2 border-b border-white/10 px-4 py-3">
                  <BarChart2 className="h-4 w-4 text-teal-300" />
                  <h3 className="text-sm font-semibold">Trend Leaderboard</h3>
                </div>
                <div className="divide-y divide-white/5">
                  {(leaderboard.length > 0 ? leaderboard : trends.slice(0, 10).map((t, i) => ({
                    rank: i + 1, trend_name: t.trend_name, trend_category: t.trend_category,
                    trend_score: t.trend_score ?? 0, growth_rate: t.growth_rate ?? 0,
                    confidence_score: t.confidence_score ?? 0, signal_sources: [],
                  }))).map((item) => (
                    <div key={item.trend_name} className="flex items-center gap-3 px-4 py-3">
                      <span className="w-5 shrink-0 text-center text-xs font-bold text-slate-500">
                        {item.rank}
                      </span>
                      <div className="flex-1 min-w-0">
                        <p className="text-xs font-semibold text-white truncate">{item.trend_name}</p>
                        <div className="mt-0.5 flex items-center gap-1.5">
                          {item.signal_sources.slice(0, 3).map(s => (
                            <span key={s} className={`rounded px-1 py-0.5 text-[9px] font-medium ${SOURCE_COLOR[s] ?? 'bg-slate-500/20 text-slate-400'}`}>{s}</span>
                          ))}
                        </div>
                      </div>
                      <div className="text-right shrink-0">
                        <p className="text-xs font-bold text-teal-300">{item.trend_score.toFixed(2)}</p>
                        <p className="text-[10px] text-emerald-400">+{item.growth_rate.toFixed(0)}%</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Heatmap */}
            {activeTab === 'heatmap' && (
              <div className="rounded-3xl border border-white/10 bg-slate-950/40 p-4 space-y-3">
                <div className="flex items-center gap-2 mb-2">
                  <Activity className="h-4 w-4 text-teal-300" />
                  <h3 className="text-sm font-semibold">Trend Heatmap</h3>
                </div>
                <TrendHeatmap trends={trends} />
                <div className="flex items-center justify-between text-[10px] text-slate-500 pt-1">
                  <span>Low signal</span>
                  <div className="flex gap-0.5">
                    {HEATMAP_COLORS.map((c, i) => (
                      <div key={i} className={`h-2 w-4 rounded-sm ${c}`} />
                    ))}
                  </div>
                  <span>High signal</span>
                </div>
              </div>
            )}

            {/* Opportunities */}
            {activeTab === 'opportunities' && (
              <div className="rounded-3xl border border-white/10 bg-slate-950/40 p-4 space-y-3">
                <div className="flex items-center gap-2 mb-2">
                  <Target className="h-4 w-4 text-emerald-300" />
                  <h3 className="text-sm font-semibold">Opportunity Trends</h3>
                </div>
                <OpportunityCards trends={opportunities.length > 0 ? opportunities : trends.filter(t => (t.trend_score ?? 0) > 0.7).slice(0, 4)} />
              </div>
            )}

            {/* Forecast panel */}
            {forecast && (
              <div className="rounded-3xl border border-white/10 bg-slate-950/40 p-5 space-y-3">
                <div className="flex items-center gap-2">
                  <TrendingUp className="h-4 w-4 text-amber-300" />
                  <h3 className="text-sm font-semibold">Forecast: {forecast.trend}</h3>
                </div>
                <div className="flex items-end gap-4">
                  <MiniSparkline data={forecast.history} />
                  <div className="space-y-1">
                    <div className="flex items-center justify-between gap-4 text-xs">
                      <span className="text-slate-400">30d</span>
                      <span className="font-bold text-teal-300">{forecast.forecast_30d}</span>
                    </div>
                    <div className="flex items-center justify-between gap-4 text-xs">
                      <span className="text-slate-400">90d</span>
                      <span className="font-bold text-teal-300">{forecast.forecast_90d}</span>
                    </div>
                  </div>
                </div>
                <p className="text-[10px] text-slate-500">
                  CI: [{forecast.confidence_interval[0]}, {forecast.confidence_interval[1]}]
                </p>
              </div>
            )}

          </div>
        </div>

      </div>
    </main>
  );
}
