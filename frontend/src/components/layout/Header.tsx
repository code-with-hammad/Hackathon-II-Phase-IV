'use client';

import { useRouter, usePathname } from 'next/navigation';
import { Button } from '@/components/common/Button';
import { useState, useEffect } from 'react';
import Link from 'next/link';

export function Header() {
  const router = useRouter();
  const pathname = usePathname();
  const [isLoggingOut, setIsLoggingOut] = useState(false);
  const [userEmail, setUserEmail] = useState<string>('');

  // Get user email from localStorage on mount
  useEffect(() => {
    const userStr = typeof window !== 'undefined' ? localStorage.getItem('auth_user') : null;
    if (userStr) {
      try {
        const user = JSON.parse(userStr);
        setUserEmail(user.email);
      } catch (e) {
        console.error('Failed to parse user from localStorage', e);
      }
    }
  }, []);

  const handleLogout = async () => {
    setIsLoggingOut(true);
    try {
      localStorage.removeItem('auth_token');
      localStorage.removeItem('auth_user');
      router.push('/login');
    } catch (error) {
      console.error('Logout error:', error);
      setIsLoggingOut(false);
    }
  };

  // Determine active tab based on current path
  const isActiveTab = (path: string) => {
    if (path === '/') return pathname === '/';
    return pathname.startsWith(path);
  };

  return (
    <header className="bg-white border-b border-gray-200 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-10">
            <h1 className="text-2xl font-bold text-blue-600">Task Manager</h1>

            {/* Navigation Links */}
            <nav className="flex space-x-6">
              <Link
                href="/tasks"
                className={`text-sm font-medium ${
                  isActiveTab('/tasks')
                    ? 'text-blue-600 border-b-2 border-blue-600 pb-1'
                    : 'text-gray-500 hover:text-gray-700'
                }`}
              >
                Tasks
              </Link>
              <Link
                href="/chat"
                className={`text-sm font-medium ${
                  isActiveTab('/chat')
                    ? 'text-blue-600 border-b-2 border-blue-600 pb-1'
                    : 'text-gray-500 hover:text-gray-700'
                }`}
              >
                AI Assistant
              </Link>
            </nav>
          </div>

          <div className="flex items-center gap-4">
            {userEmail && (
              <span className="text-sm text-gray-600">
                Logged in as <span className="font-medium">{userEmail}</span>
              </span>
            )}
            <Button variant="secondary" loading={isLoggingOut} onClick={handleLogout}>
              Logout
            </Button>
          </div>
        </div>
      </div>
    </header>
  );
}
