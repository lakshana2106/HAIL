import { SectionCard } from '@/components/SectionCard';
import { apiPost } from '@/lib/api';
import { FileBarChart, Download, Share2, Sparkles, FileText, ChevronRight } from 'lucide-react';

async function getReport() {
  try {
    return await apiPost<any>('/api/reports/weekly', {});
  } catch (e) {
    return null;
  }
}

export default async function ReportsPage() {
  const report = await getReport();

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-8">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-8 shadow-soft backdrop-blur-xl">
           <div className="flex items-center gap-3 text-teal-300 mb-2">
             <FileBarChart className="h-5 w-5" />
             <p className="command-header">Strategic Synthesis</p>
           </div>
           <h1 className="text-4xl font-semibold tracking-tight">Executive Reports</h1>
        </header>

        <div className="grid gap-8 lg:grid-cols-[1fr_350px]">
          <div className="space-y-8">
            <SectionCard 
              title="Latest Intelligence Synthesis" 
              eyebrow="Agent-Generated Summary"
              action={
                <div className="flex gap-2">
                  <button className="glass-panel px-4 py-2 text-[10px] font-bold uppercase tracking-widest text-slate-300 hover:bg-white/5 transition flex items-center gap-2">
                    <Share2 className="h-3 w-3" /> Share
                  </button>
                  <button className="glass-panel px-4 py-2 text-[10px] font-bold uppercase tracking-widest text-teal-400 hover:bg-teal-500/10 transition flex items-center gap-2 border-teal-500/20">
                    <Download className="h-3 w-3" /> PDF
                  </button>
                </div>
              }
            >
              <div className="glass-panel p-8 bg-slate-900/60 border-white/10">
                <div className="flex items-center gap-2 mb-6 text-teal-300">
                  <Sparkles className="h-4 w-4" />
                  <span className="text-xs font-bold uppercase tracking-[0.2em]">Verified by 7 Intelligence Agents</span>
                </div>
                
                {report ? (
                  <div className="space-y-6">
                    <h2 className="text-2xl font-semibold text-white tracking-tight">{report.title || 'Market Intelligence Report'}</h2>
                    <p className="text-base text-slate-300 leading-relaxed">
                      {report.executive_summary || report.summary || 'Summary generation in progress...'}
                    </p>
                    <div className="pt-6 border-t border-white/5">
                       <h4 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-4">Key Opportunities</h4>
                       <ul className="space-y-3">
                         {(report.opportunities || []).slice(0, 3).map((opp: any, i: number) => (
                           <li key={i} className="flex items-center gap-3 text-sm text-slate-200">
                             <div className="h-1.5 w-1.5 rounded-full bg-teal-400" />
                             {typeof opp === 'string' ? opp : opp.title}
                           </li>
                         ))}
                       </ul>
                    </div>
                  </div>
                ) : (
                  <div className="p-12 text-center text-slate-500 italic">
                    Report data temporarily unavailable. Please run the Intelligence Graph.
                  </div>
                )}
              </div>
            </SectionCard>
          </div>

          <div className="space-y-6">
             <SectionCard title="Report Archive" eyebrow="Audit Trail">
                <div className="space-y-3">
                  {[
                    { title: 'Weekly Synthesis Q2-W22', date: 'June 01, 2026' },
                    { title: 'Monthly Market Review', date: 'May 24, 2026' },
                    { title: 'Competitor Deep Dive', date: 'May 18, 2026' },
                  ].map((doc, i) => (
                    <button key={i} className="glass-panel p-4 w-full flex items-center justify-between group hover:border-white/20 transition text-left">
                       <div className="flex items-center gap-3">
                         <div className="p-2 rounded-lg bg-white/5 group-hover:bg-white/10 transition text-slate-400 group-hover:text-white">
                           <FileText className="h-4 w-4" />
                         </div>
                         <div>
                           <p className="text-xs font-semibold text-white">{doc.title}</p>
                           <p className="text-[9px] text-slate-500 font-bold uppercase mt-0.5">{doc.date}</p>
                         </div>
                       </div>
                       <ChevronRight className="h-4 w-4 text-slate-600 group-hover:text-teal-400 transition" />
                    </button>
                  ))}
                </div>
             </SectionCard>

             <div className="glass-panel p-6 border-teal-500/10 bg-teal-500/5">
                <p className="command-header mb-4 text-[8px]">Automation active</p>
                <p className="text-xs text-teal-200/70 leading-relaxed font-medium">
                  Next scheduled synthesis in <span className="text-teal-300 font-black">4h 12m</span>.
                  Agents are currently processing 14 new regulatory signals.
                </p>
             </div>
          </div>
        </div>
      </div>
    </main>
  );
}
