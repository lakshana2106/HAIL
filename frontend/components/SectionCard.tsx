import type { ReactNode } from 'react';

type Props = {
  title: string;
  eyebrow?: string;
  children: ReactNode;
  className?: string;
};

export function SectionCard({ title, eyebrow, children, className = '' }: Props) {
  return (
    <section className={`rounded-[28px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl ${className}`}>
      {eyebrow ? <p className="text-xs uppercase tracking-[0.3em] text-teal-200/80">{eyebrow}</p> : null}
      <h2 className="mt-2 text-xl font-semibold text-white">{title}</h2>
      <div className="mt-5">{children}</div>
    </section>
  );
}
