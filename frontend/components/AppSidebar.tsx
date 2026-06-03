'use client';

import React, { useMemo, useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { ChevronLeft, Menu, X } from 'lucide-react';

type NavItem = { label: string; href: string };

const navItems: NavItem[] = [
  { label: 'Dashboard', href: '/dashboard' },
  { label: 'Competitors', href: '/competitors' },
  { label: 'News', href: '/news' },
  { label: 'Sentiment', href: '/sentiment' },
  { label: 'Regulations', href: '/regulations' },
  { label: 'Trends', href: '/trends' },
  { label: 'Risks', href: '/risks' },
  { label: 'Reports', href: '/reports' },
  { label: 'Workflows', href: '/workflows' },
  { label: 'Chat', href: '/chat' },
];

function cx(...classes: Array<string | false | undefined | null>) {
  return classes.filter(Boolean).join(' ');
}

export function AppSidebar() {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const activeHref = useMemo(() => {
    // Exact match first
    const exact = navItems.find((i) => i.href === pathname);
    if (exact) return exact.href;

    // Fallback for nested routes
    const best = navItems.find((i) => pathname.startsWith(i.href));
    return best?.href;
  }, [pathname]);

  return (
    <>
      {/* Mobile top bar */}
      <div className="sticky top-0 z-40 flex items-center gap-2 border-b border-white/10 bg-[#07111f]/80 px-4 py-3 backdrop-blur lg:hidden">
        <button
          aria-label="Open menu"
          className="inline-flex items-center justify-center rounded-xl border border-white/10 bg-white/5 p-2 text-slate-200"
          onClick={() => setMobileOpen(true)}
        >
          <Menu className="h-5 w-5" />
        </button>
        <div className="text-sm font-semibold text-white">MarketMind</div>
      </div>

      {/* Mobile drawer */}
      {mobileOpen ? (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div className="absolute inset-0 bg-black/60" onClick={() => setMobileOpen(false)} />
          <aside className="absolute left-0 top-0 h-full w-[320px] border-r border-white/10 bg-[#07111f] p-4 backdrop-blur-xl">
            <div className="flex items-center justify-between">
              <div className="text-sm font-semibold text-white">MarketMind</div>
              <button
                aria-label="Close menu"
                className="inline-flex items-center justify-center rounded-xl border border-white/10 bg-white/5 p-2 text-slate-200"
                onClick={() => setMobileOpen(false)}
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <nav className="mt-6 flex flex-col gap-1">
              {navItems.map((item) => {
                const active = activeHref === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileOpen(false)}
                    className={cx(
                      'rounded-2xl border px-3 py-2 text-sm transition-colors',
                      active
                        ? 'border-white/15 bg-white/10 text-white'
                        : 'border-transparent text-slate-200 hover:border-white/10 hover:bg-white/5'
                    )}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </nav>

            <div className="mt-6 rounded-3xl border border-white/10 bg-white/5 p-4">
              <div className="text-xs uppercase tracking-[0.25em] text-slate-400">User</div>
              <div className="mt-2 text-sm font-semibold text-white">Analyst</div>
              <div className="mt-1 text-xs text-slate-300">risk@marketmind.ai</div>
            </div>
          </aside>
        </div>
      ) : null}

      {/* Desktop sidebar */}
      <aside className="hidden lg:flex lg:w-[280px] lg:flex-col lg:rounded-[32px] lg:border lg:border-white/10 lg:bg-white/5 lg:p-3 lg:shadow-soft lg:backdrop-blur-xl">
        <div className="flex items-center justify-between rounded-[24px] border border-white/10 bg-[#07111f]/30 p-3">
          <div className="flex items-center gap-2">
            <div className="h-9 w-9 rounded-2xl bg-gradient-to-br from-teal-500/25 to-cyan-500/10 border border-teal-400/20" />
            {!collapsed ? <div className="text-sm font-semibold text-white">MarketMind</div> : null}
          </div>
          <button
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            onClick={() => setCollapsed((v) => !v)}
            className="inline-flex items-center justify-center rounded-xl border border-white/10 bg-white/5 p-2 text-slate-200"
          >
            <ChevronLeft className={cx('h-4 w-4 transition-transform', collapsed ? 'rotate-180' : 'rotate-0')} />
          </button>
        </div>

        <nav className="mt-3 flex flex-col gap-1">
          {navItems.map((item) => {
            const active = activeHref === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cx(
                  'group flex items-center gap-3 rounded-[24px] border px-3 py-2 transition-colors',
                  active
                    ? 'border-white/15 bg-white/10 text-white'
                    : 'border-transparent text-slate-200 hover:border-white/10 hover:bg-white/5'
                )}
              >
                <span className="h-2 w-2 rounded-full bg-teal-300/80 opacity-0 transition-opacity group-hover:opacity-100" />
                {!collapsed ? <span className="text-sm">{item.label}</span> : null}
              </Link>
            );
          })}
        </nav>

        <div className="mt-auto rounded-[28px] border border-white/10 bg-white/5 p-4">
          <div className="text-xs uppercase tracking-[0.25em] text-slate-400">User</div>
          <div className={cx('mt-2 text-sm font-semibold text-white', collapsed ? 'hidden' : 'block')}>
            Analyst
          </div>
          <div className={cx('mt-1 text-xs text-slate-300', collapsed ? 'hidden' : 'block')}>
            risk@marketmind.ai
          </div>
        </div>
      </aside>
    </>
  );
}

