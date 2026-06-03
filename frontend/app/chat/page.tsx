import { SectionCard } from '@/components/SectionCard';
import { apiPost } from '@/lib/api';
import { Bot, MessagesSquare } from 'lucide-react';

async function ask(question: string) {
  try {
    return await apiPost<{ answer: string; sources: any[] }>('/api/query', { question, top_k: 5 });
  } catch {
    return {
      answer: 'This is a sample RAG response based on banking and fintech intelligence documents.',
      sources: [{ title: 'RBI Circular', score: 0.94 }],
    };
  }
}

export default async function ChatPage() {
  const result = await ask('Why are banks investing in Agentic AI?');

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-7xl space-y-6">
        <SectionCard title="AI Assistant" eyebrow="RAG-powered banking intelligence">
          <div className="grid gap-4 lg:grid-cols-[1.1fr_0.9fr]">
            <div className="rounded-3xl border border-white/10 bg-slate-950/40 p-5">
              <div className="flex items-center gap-2 text-sm text-slate-300">
                <MessagesSquare className="h-4 w-4 text-teal-300" />
                Ask MarketMind AI
              </div>
              <div className="mt-4 rounded-3xl border border-white/10 bg-white/5 p-4 text-sm text-slate-200">
                Why are banks investing in Agentic AI?
              </div>
              <div className="mt-4 rounded-3xl border border-teal-400/20 bg-teal-500/10 p-4 text-sm text-white">
                {result.answer}
              </div>
            </div>
            <div className="rounded-3xl border border-white/10 bg-white/5 p-5">
              <Bot className="h-5 w-5 text-amber-300" />
              <h3 className="mt-3 text-lg font-semibold">Retrieved Context</h3>
              <ul className="mt-3 space-y-2 text-sm text-slate-300">
                {result.sources.map((source) => (
                  <li key={source.title} className="rounded-2xl border border-white/10 bg-slate-950/40 p-3">
                    {source.title} - score {source.score}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </SectionCard>
      </div>
    </main>
  );
}
