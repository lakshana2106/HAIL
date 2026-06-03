'use client';

import React, { useEffect } from 'react';
import { useRouter } from 'next/navigation';

import { GoogleLoginButton } from '@/components/GoogleLoginButton';
import { useAuth } from '@/context/AuthContext';

export default function LoginPage() {
  const router = useRouter();
  const { user, loading } = useAuth();

  useEffect(() => {
    if (!loading && user) router.replace('/dashboard');
  }, [loading, user, router]);

  return (
    <main className="min-h-screen px-5 py-10 text-white lg:px-10">
      <div className="mx-auto max-w-xl space-y-6">
        <header className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <p className="text-xs uppercase tracking-[0.4em] text-teal-200/80">MarketMind BankAI</p>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight lg:text-4xl">Sign in</h1>
          <p className="mt-4 text-sm text-slate-300">
            Secure access for banking & FinTech intelligence workflows.
          </p>
        </header>

        <section className="rounded-[32px] border border-white/10 bg-white/5 p-6 shadow-soft backdrop-blur-xl lg:p-8">
          <div className="space-y-2">
            <div className="text-sm text-slate-200">Use your Google account to continue.</div>
            <div className="text-xs text-slate-400">
              Your session is stored securely in an HttpOnly cookie.
            </div>
          </div>

          <div className="mt-6">
            <GoogleLoginButton />
          </div>

          <div className="mt-6 text-xs text-slate-400">
            {loading ? 'Checking session…' : 'If you are already signed in, you’ll be redirected automatically.'}
          </div>
        </section>
      </div>
    </main>
  );
}

