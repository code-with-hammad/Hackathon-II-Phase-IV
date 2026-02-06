import type { Metadata } from 'next';
import '@/styles/globals.css';
import { ToastProvider } from '@/components/common/Toast';
import { ErrorBoundary } from '@/components/common/ErrorBoundary';
import { NetworkStatusBanner } from '@/components/common/NetworkStatusBanner';
import { AuthProviderWrapper } from './AuthProviderWrapper';

export const metadata: Metadata = {
  title: 'Phase II Todo - Task Management',
  description: 'A modern, multi-user task management application',
};

export const viewport = {
  width: 'device-width',
  initialScale: 1,
  maximumScale: 1,
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <ErrorBoundary>
          <AuthProviderWrapper>
            <NetworkStatusBanner />
            <ToastProvider>{children}</ToastProvider>
          </AuthProviderWrapper>
        </ErrorBoundary>
      </body>
    </html>
  );
}
