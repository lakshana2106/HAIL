'use client';

import React, { useCallback, useEffect, useMemo, useState } from 'react';

import { useAuth } from '@/context/AuthContext';

export function GoogleLoginButton() {
  const { login } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const clientId = process.env.NEXT_PUBLIC_GOOGLE_OAUTH_CLIENT_ID;

  const ensureScript = useCallback(async () => {
    if (typeof window === 'undefined') return;
    if ((window as any).__googleGisReady) return;

    await new Promise<void>((resolve, reject) => {
      const existing = document.querySelector('script[data-google-gis="true"]') as HTMLScriptElement | null;
      if (existing) {
        existing.addEventListener('load', () => resolve());
        existing.addEventListener('error', () => reject(new Error('Failed to load Google GIS')));
        return;
      }

      const script = document.createElement('script');
      script.src = 'https://accounts.google.com/gsi/client';
      script.async = true;
      script.defer = true;
      script.dataset.googleGis = 'true';
      script.onload = () => resolve();
      script.onerror = () => reject(new Error('Failed to load Google GIS'));
      document.head.appendChild(script);
    });

    (window as any).__googleGisReady = true;
  }, []);

  useEffect(() => {
    if (!clientId) return;

    (async () => {
      try {
        await ensureScript();

        const g = (window as any).google;
        if (!g?.accounts?.oauth2?.initTokenClient) return;

        const tokenClient = g.accounts.oauth2.initTokenClient({
          client_id: clientId,
          scope: 'openid email profile',
          callback: async (resp: any) => {
            const idToken = resp?.id_token;
            if (!idToken) {
              setError('Google did not return an id_token.');
              return;
            }

            setLoading(true);
            setError(null);
            try {
              await login(idToken);
            } catch (e: any) {
              setError(e?.message ?? 'Login failed');
            } finally {
              setLoading(false);
            }
          },
        });

        (window as any).__mmTokenClient = tokenClient;
      } catch (e: any) {
        setError(e?.message ?? 'Failed to initialize Google sign-in');
      }
    })();
  }, [clientId, ensureScript, login]);

  const onClick = useCallback(() => {
    setError(null);
    const tokenClient = (window as any).__mmTokenClient;
    if (!tokenClient) {
      setError('Google sign-in not ready yet.');
      return;
    }
    tokenClient.requestAccessToken({ prompt: 'select_account' });
  }, []);

  if (!clientId) {
    return (
      <div className="rounded-2xl border border-white/10 bg-white/5 p-5 text-sm text-red-200">
        Missing NEXT_PUBLIC_GOOGLE_OAUTH_CLIENT_ID.
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <button
        type="button"
        disabled={loading}
        onClick={onClick}
        className="w-full rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm font-medium text-white transition hover:bg-white/10 disabled:opacity-60"
      >
        {loading ? 'Signing in…' : 'Continue with Google'}
      </button>
      {error ? <div className="text-sm text-red-200">{error}</div> : null}
    </div>
  );
}

