import { SectionCard } from '@/components/SectionCard';
import { apiPost } from '@/lib/api';
import { FileBarChart, Download, Share2 } from 'lucide-react';

async function getReport() {
  try {
    return await apiPost<any>('/api/reports/weekly', {});
  } catch {
    return {
      title: 'Weekly Market Intelligence Report',
      sections: ['Market Summary', 'Competitor Activity', 'Customer Sentiment', 'Emerging Trends', 'Risk Assessment', 'Strategic Recommendations'],
    };
  }
}

export default async function ReportsPage() {
  const report = await getReport();

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        <SectionCard title="Executive Reports" eyebrow="Business-ready output">
          <div className="grid gap-4 lg:grid-cols-[1.1fr_0.9fr]">
            <div className="rounded-3xl border border-white/10 bg-slate-950/40 p-5">
              <div className="flex items-center gap-2 text-sm text-slate-300">
                <FileBarChart className="h-4 w-4 text-teal-300" />
                Report Preview
              </div>
              <h3 className="mt-4 text-2xl font-semibold text-white">{report.title}</h3>
              <ul className="mt-4 space-y-2 text-sm text-slate-300">
                {report.sections.map((section: string) => (
                  <li key={section} className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3">{section}</li>
                ))}
              </ul>
            </div>
            <div className="rounded-3xl border border-white/10 bg-white/5 p-5">
              <div className="space-y-3 text-sm text-slate-300">
                <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3 flex items-center gap-2"><Download className="h-4 w-4" /> Generate PDF</div>
                <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3 flex items-center gap-2"><Download className="h-4 w-4" /> Download Report</div>
                <div className="rounded-2xl border border-white/10 bg-slate-950/40 px-4 py-3 flex items-center gap-2"><Share2 className="h-4 w-4" /> Share Report</div>
              </div>
            </div>
          </div>
        </SectionCard>
      </div>
    </main>
  );
}
