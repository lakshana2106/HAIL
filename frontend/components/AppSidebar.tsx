'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  LayoutDashboard, 
  Bell, 
  ShieldAlert, 
  Users, 
  Newspaper, 
  Heart, 
  TrendingUp, 
  BookOpen, 
  FileText, 
  Settings, 
  LogOut, 
  ChevronLeft,
  ChevronRight,
  Circle
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useUIStore } from '@/context/UIStore';

type Status = 'running' | 'processing' | 'alert' | 'idle';

interface NavItem {
  label: string;
  href: string;
  icon: React.ElementType;
  badge?: number;
  status?: Status;
}

interface NavGroup {
  title: string;
  items: NavItem[];
}

const navGroups: NavGroup[] = [
  {
    title: 'Overview',
    items: [
      { label: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
      { label: 'Live Alerts', href: '/risks', icon: Bell, badge: 3 },
    ]
  },
  {
    title: 'Intelligence',
    items: [
      { label: 'Regulatory', href: '/regulations', icon: ShieldAlert, status: 'running' },
      { label: 'Competitor', href: '/competitors', icon: Users, status: 'processing' },
      { label: 'News Feed', href: '/news', icon: Newspaper, status: 'idle' },
      { label: 'Sentiment', href: '/sentiment', icon: Heart, status: 'alert' },
      { label: 'Trends', href: '/trends', icon: TrendingUp, status: 'running' },
    ]
  },
  {
    title: 'Tools',
    items: [
      { label: 'Knowledge Q&A', href: '/chat', icon: BookOpen },
      { label: 'Report Generator', href: '/reports', icon: FileText },
      { label: 'Settings', href: '/settings', icon: Settings },
    ]
  }
];

const statusColors: Record<Status, string> = {
  running: 'text-success',
  processing: 'text-warning',
  alert: 'text-danger',
  idle: 'text-text-muted',
};

export function AppSidebar() {
  const pathname = usePathname();
  const { sidebarCollapsed, toggleSidebar } = useUIStore();

  return (
    <motion.aside
      initial={false}
      animate={{ width: sidebarCollapsed ? 56 : 220 }}
      transition={{ duration: 0.2, ease: 'easeOut' }}
      className="relative flex h-full flex-col border-r border-border bg-surface overflow-hidden"
    >
      {/* Brand */}
      <div className="flex h-[56px] items-center px-4 border-b border-border">
        <div className="flex items-center gap-3">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-brand text-white shadow-sm">
            <ShieldAlert size={18} />
          </div>
          {!sidebarCollapsed && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex flex-col"
            >
              <span className="text-body font-semibold text-text-primary leading-none">MarketMind AI</span>
              <span className="text-[9px] font-medium text-text-muted uppercase tracking-widest mt-1">v2.0 Beta</span>
            </motion.div>
          )}
        </div>
      </div>

      {/* Nav */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden py-4 scrollbar-hide">
        {navGroups.map((group, groupIdx) => (
          <div key={group.title} className={cn("mb-6", groupIdx === 0 && "mt-0")}>
            {!sidebarCollapsed && (
              <motion.h3
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="px-4 text-label text-text-muted tracking-label mb-2"
              >
                {group.title}
              </motion.h3>
            )}
            <div className="space-y-1">
              {group.items.map((item) => {
                const isActive = pathname === item.href || pathname.startsWith(item.href + '/');
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={cn(
                      "group relative flex h-10 items-center gap-3 px-4 transition-all duration-150",
                      isActive ? "bg-brand-fill text-brand border-l-2 border-brand" : "text-text-secondary hover:bg-bg hover:text-text-primary"
                    )}
                  >
                    <item.icon size={18} className={cn("shrink-0", isActive ? "text-brand" : "text-text-secondary group-hover:text-text-primary")} />
                    {!sidebarCollapsed && (
                      <motion.span
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="text-body font-medium whitespace-nowrap"
                      >
                        {item.label}
                      </motion.span>
                    )}
                    
                    {/* Status/Badge */}
                    {!sidebarCollapsed ? (
                      <div className="ml-auto flex items-center gap-2">
                        {item.badge && (
                          <span className="flex h-5 min-w-[20px] items-center justify-center rounded-full bg-danger px-1 text-[10px] font-bold text-white">
                            {item.badge}
                          </span>
                        )}
                        {item.status && (
                          <Circle className={cn("h-1.5 w-1.5 fill-current", statusColors[item.status])} />
                        )}
                      </div>
                    ) : (
                      item.badge && (
                        <div className="absolute right-1.5 top-1.5 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-danger px-1 text-[8px] font-bold text-white">
                          {item.badge}
                        </div>
                      )
                    )}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      {/* Footer / User */}
      <div className="mt-auto border-t border-border p-4 bg-bg">
        <div className="flex items-center gap-3">
          <div className="h-8 w-8 shrink-0 rounded-full bg-surface border border-border flex items-center justify-center text-label font-bold text-text-secondary">
            JD
          </div>
          {!sidebarCollapsed && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex flex-col min-w-0"
            >
              <span className="text-body font-medium text-text-primary truncate">Analyst</span>
              <span className="text-secondary text-text-muted truncate leading-tight">Chief Strategy</span>
            </motion.div>
          )}
          {!sidebarCollapsed && (
             <button className="ml-auto p-1.5 text-text-secondary hover:text-danger rounded-md hover:bg-danger-fill transition-colors">
               <LogOut size={16} />
             </button>
          )}
        </div>
      </div>

      {/* Collapse Toggle */}
      <button
        onClick={toggleSidebar}
        className="absolute -right-3 top-1/2 flex h-6 w-6 -translate-y-1/2 items-center justify-center rounded-full border border-border bg-bg text-text-muted shadow-sm hover:text-text-primary transition-colors z-50"
      >
        {sidebarCollapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
      </button>
    </motion.aside>
  );
}
