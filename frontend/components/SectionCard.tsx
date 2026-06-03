import React from 'react';

type SectionCardProps = {
  title: string;
  eyebrow?: string;
  children: React.ReactNode;
  className?: string;
  action?: React.ReactNode;
};

export function SectionCard({ title, eyebrow, children, className = '', action }: SectionCardProps) {
  return (
    <section className={`glass-card p-6 flex flex-col ${className}`}>
      <div className="flex items-start justify-between mb-6">
        <div>
          {eyebrow && <p className="command-header mb-2">{eyebrow}</p>}
          <h3 className="text-lg font-semibold text-white tracking-tight">{title}</h3>
        </div>
        {action && <div className="shrink-0">{action}</div>}
      </div>
      <div className="flex-1">{children}</div>
    </section>
  );
}
