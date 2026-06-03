'use client';

import React from 'react';
import { usePathname } from 'next/navigation';
import { Download, Share2, Sun, Moon, Circle } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useUIStore } from '@/context/UIStore';

export function AppHeader() {
  const pathname = usePathname();
  const { theme, toggleTheme } = useUIStore();

  const getPageTitle = () => {
    const segment = pathname.split('/').pop() || 'Dashboard';
    return segment.charAt(0).toUpperCase() + segment.slice(1);
  };

  return (
    <header className="sticky top-0 z-30 flex h-[56px] w-full items-center justify-between border-b border-border bg-bg/80 px-6 backdrop-blur-md">
      <div className="flex items-center gap-3">
        <span className="text-label text-text-muted tracking-label">Overview</span>
        <span className="text-text-muted">/</span>
        <h1 className="text-section-heading font-semibold text-text-primary tracking-tight">
          {getPageTitle()}
        </h1>
        <div className="ml-4 flex items-center gap-2 rounded-full bg-success-fill px-3 py-1 text-success">
          <Circle className="h-2 w-2 fill-current animate-pulse" />
          <span className="text-label font-bold tracking-label uppercase">Live</span>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="text-label text-text-secondary pr-4 border-r border-border">
          Last synced: 2m ago
        </div>
        
        <button 
          onClick={toggleTheme}
          className="p-2 text-text-secondary hover:bg-surface rounded-md transition-colors"
          aria-label="Toggle theme"
        >
          {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
        </button>

        <button className="flex items-center gap-2 rounded-md border border-border bg-surface px-3 py-1.5 text-label font-medium text-text-primary hover:bg-page transition-colors">
          <Download size={14} />
          <span>Export</span>
        </button>
        
        <button className="p-2 text-text-secondary hover:bg-surface rounded-md transition-colors" aria-label="Share">
          <Share2 size={18} />
        </button>
      </div>
    </header>
  );
}
