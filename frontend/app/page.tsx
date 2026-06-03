import { MetricCard } from '@/components/MetricCard';
import { SectionCard } from '@/components/SectionCard';
import { apiGet } from '@/lib/api';
import { ArrowRight, BellRing, BrainCircuit, ShieldAlert, Sparkles } from 'lucide-react';

async function getDashboard() {
  try {
    return await apiGet<any>('/api/dashboard');
  } catch {
    return {
      metrics: {
        competitors_tracked: 25,
        news_articles_today: 142,
        risk_alerts: 4,
        market_opportunities: 7,
      },
      trend_chart: ['Agentic AI', 'Open Banking', 'Digital Lending', 'CBDC'],
      risk_alerts: [
        { severity: 'High', description: 'New RBI KYC Regulation' },
        { severity: 'Medium', description: 'Competitor Product Launch' },
      ],
      latest_market_events: [
        'PhonePe launched AI Credit Scoring',
        'HDFC launched Smart Lending Platform',
        'RBI issued Digital Lending Circular',
      ],
    };
  }
}

export default async function DashboardPage() {
  const dashboard = await getDashboard();
  const metrics = dashboard.metrics;

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
              <h1 className="mt-3 text-4xl font-semibold tracking-tight lg:text-6xl">
                Banking and FinTech intelligence, turned into action.
              </h1>
              <p className="mt-4 max-w-2xl text-sm leading-6 text-slate-300 lg:text-base">
                Track competitors, news, sentiment, trends, risks, and regulatory changes from one executive cockpit.
              </p>
            </div>
            <div className="grid gap-3 text-sm text-slate-200 lg:min-w-[280px]">
              <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Live intelligence feeds</div>
              <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">RAG assistant ready</div>
              <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">Regulatory impact summaries</div>
            </div>
          </div>
        </header>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <MetricCard label="Competitors Tracked" value={String(metrics.competitors_tracked)} tone="teal" delta="HDFC, ICICI, PhonePe, Paytm + more" />
          <MetricCard label="News Articles Today" value={String(metrics.news_articles_today)} tone="gold" delta="RBI, funding, partnerships, launches" />
          <MetricCard label="Risk Alerts" value={String(metrics.risk_alerts)} tone="slate" delta="Fraud, cybersecurity, market threats" />
          <MetricCard label="Market Opportunities" value={String(metrics.market_opportunities)} tone="teal" delta="Areas worth strategic investment" />
        </div>

        <div className="grid gap-6 xl:grid-cols-[1.3fr_0.7fr]">
          <SectionCard title="Trend Radar" eyebrow="Phase 1 signals">
            <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
              {dashboard.trend_chart.map((item: string) => (
                <div key={item} className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-5 text-center text-sm text-slate-200">
                  {item}
                </div>
              ))}
            </div>
          </SectionCard>
          <SectionCard title="Risk Alerts" eyebrow="Operational watchlist">
            <div className="space-y-3">
              {dashboard.risk_alerts.map((item: any) => (
                <div key={item.description} className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3">
                  <div className="text-xs uppercase tracking-[0.25em] text-slate-400">{item.severity}</div>
                  <div className="mt-1 text-sm text-white">{item.description}</div>
                </div>
              ))}
            </div>
          </SectionCard>
        </div>

        <div className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
          <SectionCard title="Latest Market Events" eyebrow="News intelligence">
            <ul className="space-y-3 text-sm text-slate-200">
              {dashboard.latest_market_events.map((event: string) => (
                <li key={event} className="flex items-start gap-3 rounded-2xl border border-white/10 bg-slate-950/30 px-4 py-3">
                  <Sparkles className="mt-0.5 h-4 w-4 text-amber-300" />
                  <span>{event}</span>
                </li>
              ))}
            </ul>
          </SectionCard>

          <SectionCard title="Workflow" eyebrow="What the platform does">
            <div className="grid gap-3 md:grid-cols-2">
              {[
                ['News agent', 'Detect launches, partnerships, acquisitions, funding, and RBI updates.'],
                ['Competitor agent', 'Monitor products, pricing, rates, and feature gaps.'],
                ['Sentiment agent', 'Read app reviews and comments for complaints and praise.'],
                ['RAG assistant', 'Ask questions over connected market research.'],
              ].map(([title, text]) => (
                <div key={title} className="rounded-2xl border border-white/10 bg-slate-950/30 p-4">
                  <div className="flex items-center gap-2 text-sm font-medium text-white">
                    <BrainCircuit className="h-4 w-4 text-teal-300" />
                    {title}
                  </div>
                  <p className="mt-2 text-sm text-slate-300">{text}</p>
                </div>
              ))}
            </div>
          </SectionCard>
        </div>

        <div className="flex flex-wrap gap-3 text-sm text-slate-200">
          {[
            ['Competitor Intelligence', '/competitors'],
            ['News Intelligence', '/news'],
            ['Customer Sentiment', '/sentiment'],
            ['AI Assistant', '/chat'],
            ['Executive Reports', '/reports'],
          ].map(([label, href]) => (
            <a key={href} href={href} className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-2 transition hover:bg-white/10">
              {label}
              <ArrowRight className="h-4 w-4" />
            </a>
          ))}
        </div>
      </div>
    </main>
  );
}
