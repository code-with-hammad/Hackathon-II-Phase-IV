'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { authApi } from '@/lib/api';

export default function RootPage() {
  const router = useRouter();

  useEffect(() => {
    const setupAuth = async () => {
      if (typeof window !== 'undefined') {
        // Check if we already have auth data
        const token = localStorage.getItem('auth_token');
        const userStr = localStorage.getItem('auth_user');

        // If we have valid auth data, redirect to tasks
        if (token && token !== 'mock-token-for-testing' && userStr) {
          router.push('/tasks');
          return;
        }

        // If we have mock token, try to authenticate with backend to get real token
        if (token === 'mock-token-for-testing') {
          try {
            // Attempt to login with demo credentials to get real token
            const response = await authApi.login('demo@example.com', 'password');

            if (response.data && response.data.token) {
              localStorage.setItem('auth_token', response.data.token);
              localStorage.setItem('auth_user', JSON.stringify({
                id: response.data.user_id,
                email: response.data.email
              }));

              router.push('/tasks');
              return;
            }
          } catch (error) {
            console.log('Backend authentication failed, continuing with mock data');
          }
        }

        // If no valid auth and backend is unreachable, try to login to get a real token
        if (!token || token === 'mock-token-for-testing') {
          try {
            const response = await authApi.login('demo@example.com', 'password');

            if (response.data && response.data.token) {
              localStorage.setItem('auth_token', response.data.token);
              localStorage.setItem('auth_user', JSON.stringify({
                id: response.data.user_id,
                email: response.data.email
              }));
            }
          } catch (error) {
            console.log('Using mock authentication data as fallback');
            // Fallback to mock data if backend is not available
            localStorage.setItem('auth_token', 'mock-token-for-testing');
            localStorage.setItem('auth_user', JSON.stringify({ id: '1', email: 'demo@example.com' }));
          }
        }

        // Redirect to tasks page
        router.push('/tasks');
      }
    };

    setupAuth();
  }, [router]);

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-50">
      <div className="text-center">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Task Management</h1>
        <p className="text-gray-600">Setting up environment...</p>
      </div>
    </div>
  );
}
