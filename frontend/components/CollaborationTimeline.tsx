import React from 'react';
import { Newspaper, Building2, ShieldAlert, TrendingUp, Zap } from 'lucide-react';

type Step = {
  agent: string;
  output: string;
  icon: any;
  color: string;
};

const steps: Step[] = [
  { agent: 'News Agent', output: 'Detected RBI KYC Guideline Update', icon: Newspaper, color: 'text-blue-400' },
  { agent: 'Competitor Agent', output: 'HDFC & ICICI product mapping complete', icon: Building2, color: 'text-purple-400' },
  { agent: 'Risk Agent', output: 'Compliance Risk score adjusted to 8.4', icon: ShieldAlert, color: 'text-red-400' },
  { agent: 'Forecast Agent', output: '90D Outlook: Volatile (Negative)', icon: TrendingUp, color: 'text-amber-400' },
  { agent: 'Executive Agent', output: 'Approval requested for KYC automation', icon: Zap, color: 'text-teal-400' },
];

export function CollaborationTimeline() {
  return (
    <div className="relative">
      <div className="absolute left-6 top-0 bottom-0 w-px bg-white/10" />
      <div className="space-y-8">
        {steps.map((step, idx) => (
          <div key={idx} className="relative flex items-start gap-6 pl-2">
            <div className={`z-10 flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border border-white/10 bg-slate-900/80 ${step.color}`}>
              <step.icon className="h-5 w-5" />
            </div>
            <div className="flex-1 pt-1 border-b border-white/5 pb-6 last:border-0">
              <p className="command-header mb-1">{step.agent}</p>
              <p className="text-sm font-medium text-slate-200">{step.output}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
