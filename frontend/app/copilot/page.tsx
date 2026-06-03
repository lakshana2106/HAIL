'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Sparkles, ShieldAlert, TrendingUp, Search, History, ChevronRight } from 'lucide-react';
import { apiPost } from '@/lib/api';
import { SectionCard } from '@/components/SectionCard';

type Message = {
  role: 'bot' | 'user';
  text: string;
  sources?: any[];
  intent?: string;
  time: string;
};

export default function CopilotPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'bot',
      text: "MarketMind AI Copilot online. I have analyzed 14 new regulatory signals and 5 competitor moves in the last 24 hours. How can I assist your strategy today?",
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  async function handleSend() {
    if (!input.trim() || loading) return;
    
    const userMsg = input.trim();
    const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    setInput('');
    setMessages(prev => [...prev, { role: 'user', text: userMsg, time: now }]);
    setLoading(true);

    try {
      const res = await apiPost<any>('/api/copilot/chat', { message: userMsg });
      setMessages(prev => [...prev, { 
        role: 'bot', 
        text: res.reply, 
        sources: res.sources,
        intent: res.intent,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } catch (e) {
      setMessages(prev => [...prev, { role: 'bot', text: "Secure link interrupted. Please re-authenticate and try again.", time: now }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen px-5 py-6 text-white lg:px-10">
      <div className="mx-auto max-w-6xl space-y-8">
        
        {/* COPILOT HEADER */}
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-8 shadow-soft backdrop-blur-xl">
           <div className="flex items-center gap-4">
             <div className="h-14 w-14 rounded-2xl bg-teal-500/20 border border-teal-500/30 flex items-center justify-center shadow-[0_0_20px_rgba(20,184,166,0.2)]">
               <Bot className="h-8 w-8 text-teal-400" />
             </div>
             <div>
               <div className="flex items-center gap-2 mb-1">
                 <Sparkles className="h-3 w-3 text-teal-300" />
                 <p className="command-header">Agentic Assistant</p>
               </div>
               <h1 className="text-4xl font-semibold tracking-tight">Executive Copilot</h1>
             </div>
           </div>
        </header>

        <div className="grid gap-8 lg:grid-cols-[1fr_320px]">
          
          {/* CHAT INTERFACE */}
          <SectionCard title="Secure Strategy Link" eyebrow="Encrypted Session" className="h-[650px] flex flex-col p-0 overflow-hidden">
            <div className="flex-1 space-y-6 overflow-y-auto p-8 scrollbar-hide">
              {messages.map((m, i) => (
                <div key={i} className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div className={`max-w-[85%] rounded-3xl p-6 ${
                    m.role === 'user' 
                      ? 'bg-teal-500 text-slate-950 shadow-[0_4px_15px_rgba(20,184,166,0.2)]' 
                      : 'glass-panel bg-slate-900/80 border-white/10'
                  }`}>
                    <div className="flex items-center justify-between mb-3 opacity-60">
                       <div className="flex items-center gap-2">
                         {m.role === 'user' ? <User className="h-3 w-3" /> : <Bot className="h-3 w-3" />}
                         <span className="text-[9px] font-black uppercase tracking-widest">{m.role}</span>
                       </div>
                       <span className="text-[9px] font-bold">{m.time}</span>
                    </div>
                    <p className="text-sm font-medium leading-relaxed whitespace-pre-wrap">{m.text}</p>
                    
                    {m.sources && m.sources.length > 0 && (
                      <div className="mt-6 space-y-3 border-t border-white/5 pt-4">
                        <p className="text-[9px] font-black uppercase text-teal-400 tracking-[0.2em]">Verified Citations</p>
                        {m.sources.map((s: any, si: number) => (
                          <div key={si} className="glass-panel p-3 bg-white/5 border-white/5 flex items-center justify-between group cursor-pointer hover:border-teal-500/30 transition">
                            <span className="text-[10px] text-slate-300 line-clamp-1 italic">"{s.text.substring(0, 60)}..."</span>
                            <ChevronRight className="h-3 w-3 text-slate-600 group-hover:text-teal-400 transition" />
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex flex-col items-start">
                  <div className="glass-panel p-6 border-teal-500/20 bg-teal-500/5 animate-pulse">
                    <div className="flex items-center gap-3">
                      <div className="h-1.5 w-1.5 rounded-full bg-teal-400 animate-bounce" />
                      <div className="h-1.5 w-1.5 rounded-full bg-teal-400 animate-bounce delay-150" />
                      <div className="h-1.5 w-1.5 rounded-full bg-teal-400 animate-bounce delay-300" />
                      <span className="text-[10px] font-bold text-teal-400 uppercase tracking-widest ml-2">Agents Collaborating...</span>
                    </div>
                  </div>
                </div>
              )}
              <div ref={scrollRef} />
            </div>

            <div className="p-6 bg-slate-950/40 border-t border-white/5">
              <div className="relative group">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                  placeholder="Ask a strategic inquiry..."
                  className="w-full glass-panel bg-slate-900/60 py-4 pl-6 pr-16 text-sm font-medium focus:border-teal-500/40 transition-all outline-none"
                />
                <button
                  onClick={handleSend}
                  className="absolute right-2 top-1/2 -translate-y-1/2 h-10 w-10 rounded-xl bg-teal-500 flex items-center justify-center text-slate-950 shadow-lg hover:bg-teal-400 transition"
                >
                  <Send className="h-4 w-4" />
                </button>
              </div>
            </div>
          </SectionCard>

          {/* SIDEBAR TOOLS */}
          <div className="space-y-6">
            <SectionCard title="Quick Inquiries" eyebrow="Context-Aware">
              <div className="space-y-2">
                {[
                  "What are today's biggest risks?",
                  "Which competitor is gaining momentum?",
                  "What RBI changes matter most?",
                  "Opportunities in digital lending?"
                ].map((q, i) => (
                  <button
                    key={i}
                    onClick={() => setInput(q)}
                    className="w-full glass-panel p-4 text-left text-[11px] font-bold text-slate-400 hover:text-white hover:border-teal-500/30 transition group flex items-center justify-between"
                  >
                    <span>{q}</span>
                    <ChevronRight className="h-3 w-3 opacity-0 group-hover:opacity-100 group-hover:translate-x-1 transition-all" />
                  </button>
                ))}
              </div>
            </SectionCard>

            <SectionCard title="Agent Calibration" eyebrow="Active Streams">
              <div className="space-y-4">
                <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-widest text-slate-500 border-b border-white/5 pb-2">
                   <span>Stream</span>
                   <span>Status</span>
                </div>
                {[
                  { label: 'Regulatory Scan', status: 'Syncing', color: 'text-teal-400' },
                  { label: 'Competitor Radar', status: 'Active', color: 'text-purple-400' },
                  { label: 'Risk Engine V2', status: 'Deterministic', color: 'text-red-400' },
                  { label: 'Forecast Agent', status: 'Predictive', color: 'text-amber-400' },
                ].map((s, i) => (
                  <div key={i} className="flex items-center justify-between">
                    <span className="text-[10px] font-bold text-slate-300">{s.label}</span>
                    <span className={`text-[9px] font-black uppercase ${s.color}`}>{s.status}</span>
                  </div>
                ))}
              </div>
            </SectionCard>
            
            <div className="glass-panel p-6 border-white/5 flex items-center gap-4 group cursor-pointer hover:bg-white/5 transition">
               <History className="h-5 w-5 text-slate-600 group-hover:text-teal-400 transition" />
               <div>
                 <p className="text-[10px] font-black uppercase tracking-widest text-white">Session History</p>
                 <p className="text-[9px] font-bold text-slate-500 uppercase mt-0.5">24 archived transcripts</p>
               </div>
            </div>
          </div>

        </div>
      </div>
    </main>
  );
}
