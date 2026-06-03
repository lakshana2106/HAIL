'use client';

import React from 'react';

export function AppHeader() {
  return (
    <div className="sticky top-0 z-30 w-full border-b border-white/10 bg-[#07111f]/70 px-4 py-3 backdrop-blur-xl lg:hidden">
      <div className="mx-auto max-w-7xl flex items-center justify-between">
        <div className="text-sm font-semibold text-white">MarketMind</div>
      </div>
    </div>
  );
}

