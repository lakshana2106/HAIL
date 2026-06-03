import './globals.css';
import type { Metadata } from 'next';
import type { ReactNode } from 'react';

import { AppHeader } from '@/components/AppHeader';
import { AppSidebar } from '@/components/AppSidebar';
import { Providers } from '@/app/providers';

export const metadata: Metadata = {
  title: 'MarketMind BankAI',
  description: 'AI-powered Banking and FinTech Market Intelligence Platform',
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Providers>
          <div className="min-h-screen">
            <AppHeader />
            <div className="mx-auto flex max-w-7xl gap-4 px-0 lg:px-4">
              <AppSidebar />
              <div className="min-w-0 flex-1">{children}</div>
            </div>
          </div>
        </Providers>
      </body>
    </html>
  );
}





