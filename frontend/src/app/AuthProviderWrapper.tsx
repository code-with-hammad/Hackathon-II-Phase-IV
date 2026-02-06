'use client';

import { AuthProvider } from '@/components/common/AuthProvider';

export function AuthProviderWrapper({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      {children}
    </AuthProvider>
  );
}