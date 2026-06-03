'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { apiGet, apiPost } from '@/lib/api';
import {
  SmilePlus,
  Frown,
  Meh,
  BarChart2,
  Tags,
  Sparkles,
  RefreshCw,
  Upload,
  AlertCircle,
  Star,
  ChevronDown,
  ChevronUp,
  Activity,
} from 'lucide-react';

// ─── Types ────────────────────────────────────────────────────────────────────

interface TopicCount { topic: string; count: number }
interface ReviewSentiment {
  id: string; sentiment: string;
  confidence_score: number | null; detected_topics: string[] | null;
}
interface Review {
  id: string; company_name: string; source: string;
  rating: number | null; review_text: string;
  review_date: string | null; sentiment: ReviewSentiment | null;
}
interface CompanyStats {
  company_name: string; total: number; analyzed: number;
  distribution: Record<string, number> | null;
  sentiment_pct: Record<string, number> | null;
  avg_rating: number | null; top_topics: TopicCount[];
}
interface Insight {
  id: string; company_name: string; overall_sentiment: string | null;
  positive_themes: string[] | null; negative_themes: string[] | null;
  emerging_issues: string[] | null; recommendations: string[] | null;
  summary: string | null; review_count: string | null; generated_at: string | null;
}
interface Distribution {
  distribution: Record<string, number>;
  percentages: Record<string, number>;
  total: number;
}

// ─── Constants ────────────────────────────────────────────────────────────────

const SENT_BG: Record<string, string> = {
  positive: 'bg-emerald-500/20 border-emerald-500/30 text-emerald-300',
  negative: 'bg-red-500/20 border-red-500/30 text-red-300',
  neutral:  'bg-amber-500/20 border-amber-500/30 text-amber-300',
};
const SENT_BAR: Record<string, string> = {
  positive: 'bg-emerald-500', negative: 'bg-red-500', neutral: 'bg-amber-500',
};

// ─── Helpers ──────────────────────────────────────────────────────────────────

function SentBadge({ s }: { s: string }) {
  return (
    <span className={`inline-block rounded-full border px-2 py-0.5 text-xs font-medium ${SENT_BG[s] ?? SENT_BG['neutral']}`}>
      {s}
    </span>
  );
}

function StarRating({ rating }: { rating: number | null }) {
  if (rating == null) return null;
  return (
    <span className="flex items-center gap-0.5 text-xs text-amber-400">
      <Star className="h-3 w-3 fill-amber-400" />
      {rating.toFixed(1)}
    </span>
  );
}

function DistBar({ label, pct, color }: { label: string; pct: number; color: string }) {
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs">
        <span className="capitalize text-slate-300">{label}</span>
        <span className="text-slate-400">{pct.toFixed(1)}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
        <div className={`h-full rounded-full transition-all duration-500 ${color}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

function fmtDate(iso: string | null) {
  if (!iso) return '—';
  return new Date(iso).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

// ─── Company card ─────────────────────────────────────────────────────────────

function CompanyCard({ stats, onInsight, insight, generating }: {
  stats: CompanyStats;
  onInsight: (name: string) => void;
  insight: Insight | null;
  generating: boolean;
}) {
  const [open, setOpen] = useState(false);
  const pct = stats.sentiment_pct ?? {};
  const overallSent = pct.positive != null
    ? (pct.positive > 55 ? 'positive' : (pct.negative ?? 0) > 40 ? 'negative' : 'neutral')
    : 'neutral';

  return (
    <div className={`rounded-2xl border transition-colors ${open ? 'border-indigo-500/40 bg-indigo-950/20' : 'border-white/10 bg-slate-950/40'}`}>
      <button
        className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left"
        onClick={() => setOpen(!open)}
      >
        <div className="flex items-center gap-3 min-w-0">
          {open
            ? <ChevronUp className="h-4 w-4 shrink-0 text-slate-400" />
            : <ChevronDown className="h-4 w-4 shrink-0 text-slate-400" />}
          <span className="font-semibold text-white truncate">{stats.company_name}</span>
          <SentBadge s={overallSent} />
        </div>
        <div className="flex items-center gap-3 shrink-0">
          <StarRating rating={stats.avg_rating} />
          <span className="text-xs text-slate-400">{stats.total} reviews</span>
          <button
            onClick={(e) => { e.stopPropagation(); onInsight(stats.company_name); }}
            disabled={generating}
            className="flex items-center gap-1 rounded-full border border-indigo-500/30 bg-indigo-600/20 px-3 py-1 text-xs text-indigo-300 hover:bg-indigo-600/40 transition-colors disabled:opacity-50"
          >
            <Sparkles className="h-3 w-3" />
            {generating ? 'Analyzing…' : 'AI Insight'}
          </button>
        </div>
      </button>

      {open && (
        <div className="border-t border-white/10 px-5 py-4 space-y-4">
          {/* Sentiment bars */}
          {Object.keys(pct).length > 0 && (
            <div className="space-y-2">
              {(['positive', 'neutral', 'negative'] as const).map((s) => (
                <DistBar key={s} label={s} pct={pct[s] ?? 0} color={SENT_BAR[s]} />
              ))}
            </div>
          )}

          {/* Topics */}
          {stats.top_topics.length > 0 && (
            <div>
              <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-500">Top Topics</p>
              <div className="flex flex-wrap gap-1.5">
                {stats.top_topics.map((t) => (
                  <span key={t.topic} className="rounded-full border border-white/10 bg-white/5 px-2.5 py-0.5 text-xs text-slate-300">
                    {t.topic} <span className="text-slate-500">{t.count}</span>
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* AI Insight panel */}
          {generating && (
            <div className="rounded-xl border border-indigo-500/30 bg-indigo-950/30 p-4 text-center text-xs text-indigo-300">
              <Sparkles className="mx-auto mb-1 h-4 w-4 animate-pulse" />
              Generating intelligence insight…
            </div>
          )}
          {insight && !generating && (
            <div className="rounded-xl border border-indigo-500/30 bg-indigo-950/30 p-4 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-indigo-300">AI Insight</span>
                {insight.overall_sentiment && <SentBadge s={insight.overall_sentiment} />}
              </div>
              {insight.summary && (
                <p className="text-xs leading-relaxed text-slate-300">{insight.summary}</p>
              )}
              <div className="grid gap-3 sm:grid-cols-2">
                {insight.positive_themes && insight.positive_themes.length > 0 && (
                  <div>
                    <p className="mb-1 text-[10px] font-semibold uppercase tracking-wider text-emerald-400">Positive Themes</p>
                    <ul className="space-y-0.5">
                      {insight.positive_themes.map((t, i) => <li key={i} className="text-xs text-slate-300">• {t}</li>)}
                    </ul>
                  </div>
                )}
                {insight.negative_themes && insight.negative_themes.length > 0 && (
                  <div>
                    <p className="mb-1 text-[10px] font-semibold uppercase tracking-wider text-red-400">Negative Themes</p>
                    <ul className="space-y-0.5">
                      {insight.negative_themes.map((t, i) => <li key={i} className="text-xs text-slate-300">• {t}</li>)}
                    </ul>
                  </div>
                )}
                {insight.emerging_issues && insight.emerging_issues.length > 0 && (
                  <div>
                    <p className="mb-1 text-[10px] font-semibold uppercase tracking-wider text-amber-400">Emerging Issues</p>
                    <ul className="space-y-0.5">
                      {insight.emerging_issues.map((t, i) => <li key={i} className="text-xs text-slate-300">• {t}</li>)}
                    </ul>
                  </div>
                )}
                {insight.recommendations && insight.recommendations.length > 0 && (
                  <div>
                    <p className="mb-1 text-[10px] font-semibold uppercase tracking-wider text-indigo-400">Recommendations</p>
                    <ul className="space-y-0.5">
                      {insight.recommendations.map((r, i) => <li key={i} className="text-xs text-slate-200">→ {r}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ─── Review feed ──────────────────────────────────────────────────────────────

function ReviewFeed({ reviews }: { reviews: Review[] }) {
  if (reviews.length === 0) {
    return (
      <div className="py-12 text-center space-y-2">
        <Upload className="mx-auto h-8 w-8 text-slate-600" />
        <p className="text-sm text-slate-400">No reviews yet</p>
        <p className="text-xs text-slate-500">Upload a CSV with columns: company_name, review_text, rating, source</p>
      </div>
    );
  }
  return (
    <div className="space-y-2 max-h-[500px] overflow-y-auto pr-1">
      {reviews.map((r) => (
        <div key={r.id} className="rounded-xl border border-white/10 bg-slate-950/40 p-3 space-y-1.5">
          <div className="flex items-center justify-between gap-2 flex-wrap">
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold text-white">{r.company_name}</span>
              <span className="text-[10px] text-slate-500">{r.source}</span>
            </div>
            <div className="flex items-center gap-2">
              <StarRating rating={r.rating} />
              {r.sentiment && <SentBadge s={r.sentiment.sentiment} />}
              <span className="text-[10px] text-slate-600">{fmtDate(r.review_date)}</span>
            </div>
          </div>
          <p className="text-xs leading-relaxed text-slate-300 line-clamp-2">{r.review_text}</p>
          {r.sentiment?.detected_topics && r.sentiment.detected_topics.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {r.sentiment.detected_topics.map((t) => (
                <span key={t} className="rounded-full bg-white/5 px-2 py-0.5 text-[10px] text-slate-400">{t}</span>
              ))}
            </div>
          )}
          {r.sentiment?.confidence_score != null && (
            <div className="flex items-center gap-1.5">
              <div className="h-1 w-14 overflow-hidden rounded-full bg-white/10">
                <div
                  className={`h-full rounded-full ${SENT_BAR[r.sentiment.sentiment] ?? 'bg-slate-500'}`}
                  style={{ width: `${Math.round(r.sentiment.confidence_score * 100)}%` }}
                />
              </div>
              <span className="text-[10px] text-slate-500">
                {Math.round(r.sentiment.confidence_score * 100)}% conf
              </span>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

// ─── Page ─────────────────────────────────────────────────────────────────────

export default function SentimentPage() {
  const [companyStats, setCompanyStats] = useState<CompanyStats[]>([]);
  const [distribution, setDistribution] = useState<Distribution | null>(null);
  const [topics, setTopics] = useState<TopicCount[]>([]);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [insights, setInsights] = useState<Record<string, Insight>>({});
  const [generatingFor, setGeneratingFor] = useState<string | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadMsg, setUploadMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const fileRef = useRef<HTMLInputElement>(null);

  const load = useCallback(async () => {
    try {
      const [stats, dist, top, revs, ins] = await Promise.all([
        apiGet<CompanyStats[]>('/api/sentiment/stats'),
        apiGet<Distribution>('/api/sentiment/distribution'),
        apiGet<TopicCount[]>('/api/sentiment/topics?limit=15'),
        apiGet<Review[]>('/api/sentiment/reviews?limit=30'),
        apiGet<Insight[]>('/api/sentiment/insights?limit=50'),
      ]);
      setCompanyStats(Array.isArray(stats) ? stats : []);
      setDistribution(dist ?? null);
      setTopics(Array.isArray(top) ? top : []);
      setReviews(Array.isArray(revs) ? revs : []);
      if (Array.isArray(ins)) {
        const map: Record<string, Insight> = {};
        // Keep most recent per company (list is already newest-first)
        for (const i of ins) {
          if (!map[i.company_name]) map[i.company_name] = i;
        }
        setInsights(map);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const handleAnalyze = async () => {
    setAnalyzing(true);
    try {
      await apiPost('/api/sentiment/analyze', {});
      await load();
    } catch (e) { console.error(e); }
    finally { setAnalyzing(false); }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setUploadMsg(null);
    try {
      const form = new FormData();
      form.append('file', file);
      const base = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://127.0.0.1:8000';
      const res = await fetch(`${base}/api/sentiment/upload`, { method: 'POST', body: form });
      if (!res.ok) throw new Error(await res.text());
      const data = await res.json();
      setUploadMsg(`+${data.inserted} inserted · ${data.skipped} duplicates skipped`);
      await load();
    } catch (err: any) {
      setUploadMsg(`Upload failed: ${err.message}`);
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  };

  const handleGenerateInsight = async (company: string) => {
    setGeneratingFor(company);
    try {
      const result = await apiPost<Insight>('/api/sentiment/insights/generate', { company_name: company });
      setInsights((prev) => ({ ...prev, [company]: result }));
    } catch (e) { console.error(e); }
    finally { setGeneratingFor(null); }
  };

  const totalReviews  = companyStats.reduce((s, c) => s + c.total, 0);
  const totalAnalyzed = companyStats.reduce((s, c) => s + c.analyzed, 0);
  const posPct = distribution?.percentages?.positive ?? 0;
  const negPct = distribution?.percentages?.negative ?? 0;
  const maxTopicCount = Math.max(...topics.map((t) => t.count), 1);
  const highNegCompanies = companyStats.filter(s => (s.sentiment_pct?.negative ?? 0) > 35);

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">

        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold">Customer Sentiment Intelligence</h1>
            <p className="mt-0.5 text-sm text-slate-400">FinBERT-powered analysis across 9 banking & fintech apps</p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {uploadMsg && (
              <span className="rounded-full border border-teal-500/30 bg-teal-900/20 px-3 py-1 text-xs text-teal-300">
                {uploadMsg}
              </span>
            )}
            <input ref={fileRef} type="file" accept=".csv" className="hidden" onChange={handleUpload} />
            <button
              onClick={() => fileRef.current?.click()}
              disabled={uploading}
              className="flex items-center gap-2 rounded-full border border-white/20 bg-white/5 px-4 py-2 text-sm hover:bg-white/10 transition-colors disabled:opacity-50"
            >
              <Upload className={`h-4 w-4 ${uploading ? 'animate-bounce' : ''}`} />
              {uploading ? 'Uploading…' : 'Upload CSV'}
            </button>
            <button
              onClick={handleAnalyze}
              disabled={analyzing}
              className="flex items-center gap-2 rounded-full border border-teal-500/30 bg-teal-600/20 px-4 py-2 text-sm text-teal-300 hover:bg-teal-600/40 transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`h-4 w-4 ${analyzing ? 'animate-spin' : ''}`} />
              {analyzing ? 'Analyzing…' : 'Run FinBERT'}
            </button>
          </div>
        </div>

        {/* Metric cards */}
        <div className="grid gap-4 sm:grid-cols-4">
          {[
            { icon: Activity,  label: 'Total Reviews', value: totalReviews,            color: 'text-teal-300' },
            { icon: SmilePlus, label: 'Positive',       value: `${posPct.toFixed(0)}%`, color: 'text-emerald-400' },
            { icon: Frown,     label: 'Negative',       value: `${negPct.toFixed(0)}%`, color: 'text-red-400' },
            { icon: BarChart2, label: 'Analyzed',       value: totalAnalyzed,           color: 'text-purple-400' },
          ].map(({ icon: Icon, label, value, color }) => (
            <div key={label} className="rounded-3xl border border-white/10 bg-white/5 p-5">
              <Icon className={`h-5 w-5 ${color}`} />
              <p className={`mt-3 text-2xl font-bold ${color}`}>{loading ? '…' : value}</p>
              <p className="mt-0.5 text-xs text-slate-400">{label}</p>
            </div>
          ))}
        </div>

        {/* Main layout */}
        <div className="grid gap-6 lg:grid-cols-[1fr_300px]">

          {/* Left: company breakdown */}
          <div className="space-y-3">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Company Breakdown</p>
            {loading ? (
              <div className="rounded-2xl border border-white/10 bg-white/5 py-16 text-center text-sm text-slate-500">
                Loading…
              </div>
            ) : companyStats.length === 0 ? (
              <div className="rounded-2xl border border-dashed border-white/20 bg-white/5 py-16 text-center space-y-3">
                <Upload className="mx-auto h-8 w-8 text-slate-600" />
                <p className="text-sm text-slate-400">No reviews yet</p>
                <p className="text-xs text-slate-500">
                  Upload a CSV with columns: company_name, review_text, rating, source
                </p>
              </div>
            ) : (
              companyStats.map((s) => (
                <CompanyCard
                  key={s.company_name}
                  stats={s}
                  onInsight={handleGenerateInsight}
                  insight={insights[s.company_name] ?? null}
                  generating={generatingFor === s.company_name}
                />
              ))
            )}
          </div>

          {/* Right sidebar */}
          <div className="space-y-4">

            {/* Overall sentiment */}
            {distribution && distribution.total > 0 && (
              <div className="rounded-3xl border border-white/10 bg-slate-950/40 p-5">
                <div className="mb-4 flex items-center gap-2">
                  <Meh className="h-4 w-4 text-amber-300" />
                  <h3 className="text-sm font-semibold">Overall Sentiment</h3>
                </div>
                <div className="space-y-3">
                  {(['positive', 'neutral', 'negative'] as const).map((s) => (
                    <DistBar key={s} label={s} pct={distribution.percentages[s] ?? 0} color={SENT_BAR[s]} />
                  ))}
                </div>
                <p className="mt-3 text-xs text-slate-500">{distribution.total.toLocaleString()} reviews analyzed</p>
              </div>
            )}

            {/* Topic frequency */}
            {topics.length > 0 && (
              <div className="rounded-3xl border border-white/10 bg-slate-950/40 p-5">
                <div className="mb-4 flex items-center gap-2">
                  <Tags className="h-4 w-4 text-purple-300" />
                  <h3 className="text-sm font-semibold">Topic Analysis</h3>
                </div>
                <div className="space-y-2">
                  {topics.map((t) => (
                    <div key={t.topic} className="space-y-0.5">
                      <div className="flex justify-between text-xs">
                        <span className="text-slate-300">{t.topic}</span>
                        <span className="text-slate-500">{t.count}</span>
                      </div>
                      <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                        <div
                          className="h-full rounded-full bg-purple-500 transition-all duration-500"
                          style={{ width: `${(t.count / maxTopicCount) * 100}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Complaint alerts */}
            {highNegCompanies.length > 0 && (
              <div className="rounded-3xl border border-red-500/20 bg-red-950/20 p-5">
                <div className="mb-3 flex items-center gap-2">
                  <AlertCircle className="h-4 w-4 text-red-400" />
                  <h3 className="text-sm font-semibold text-red-200">Complaint Alerts</h3>
                </div>
                <div className="space-y-2">
                  {highNegCompanies
                    .sort((a, b) => (b.sentiment_pct?.negative ?? 0) - (a.sentiment_pct?.negative ?? 0))
                    .slice(0, 5)
                    .map((s) => (
                      <div key={s.company_name} className="flex items-center justify-between text-xs">
                        <span className="text-slate-300">{s.company_name}</span>
                        <span className="font-semibold text-red-400">
                          {(s.sentiment_pct?.negative ?? 0).toFixed(0)}% negative
                        </span>
                      </div>
                    ))}
                </div>
              </div>
            )}

          </div>
        </div>

        {/* Review feed */}
        <div className="rounded-3xl border border-white/10 bg-slate-950/40">
          <div className="flex items-center gap-2 border-b border-white/10 px-5 py-4">
            <Activity className="h-4 w-4 text-teal-300" />
            <h2 className="text-sm font-semibold">Recent Reviews</h2>
            <span className="ml-auto text-xs text-slate-500">{reviews.length} shown</span>
          </div>
          <div className="p-4">
            <ReviewFeed reviews={reviews} />
          </div>
        </div>

      </div>
    </main>
  );
}
