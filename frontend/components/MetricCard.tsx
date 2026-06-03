type Props = {
  label: string;
  value: string;
  delta?: string;
  tone?: 'teal' | 'gold' | 'slate';
};

const tones = {
  teal: 'from-teal-500/20 to-cyan-500/10 border-teal-400/20',
  gold: 'from-amber-500/20 to-orange-500/10 border-amber-400/20',
  slate: 'from-slate-500/20 to-slate-400/10 border-slate-400/20',
};

export function MetricCard({ label, value, delta, tone = 'teal' }: Props) {
  return (
    <div className={`rounded-3xl border bg-gradient-to-br ${tones[tone]} p-5 shadow-soft backdrop-blur-xl`}>
      <div className="text-sm uppercase tracking-[0.25em] text-slate-300/80">{label}</div>
      <div className="mt-3 text-3xl font-semibold text-white">{value}</div>
      {delta ? <div className="mt-2 text-sm text-slate-300">{delta}</div> : null}
    </div>
  );
}
