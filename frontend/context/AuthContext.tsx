'use client';

import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';

import { apiGet, apiPost } from '@/lib/api';

type User = {
  id: string;
  email: string;
  full_name?: string | null;
  role: string;
};

type AuthContextValue = {
  user: User | null;
  loading: boolean;
  login: (idToken: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshMe: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshMe = useCallback(async () => {
    setLoading(true);
    try {
      const res = await apiGet<{ user: User }>('/api/auth/me');
      setUser(res?.user ?? null);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshMe();
  }, [refreshMe]);

  const login = useCallback(
    async (idToken: string) => {
      setLoading(true);
      try {
        await apiPost('/api/auth/google', { id_token: idToken });
        await refreshMe();
      } finally {
        setLoading(false);
      }
    },
    [refreshMe]
  );

  const logout = useCallback(async () => {
    setLoading(true);
    try {
      await apiPost('/api/auth/logout', {});
    } finally {
      setUser(null);
      setLoading(false);
      // Hard redirect to clear any cached protected UI
      window.location.href = '/login';
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ user, loading, login, logout, refreshMe }),
    [user, loading, login, logout, refreshMe]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}


