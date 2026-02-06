'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import ChatUI from '@/components/chat/ChatUI';

export default function ChatPage() {
  const router = useRouter();
  const [userId, setUserId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check authentication and get user ID
    const token = localStorage.getItem('auth_token');
    const userStr = localStorage.getItem('auth_user');

    if (!token || !userStr) {
      // Redirect to login if not authenticated
      router.push('/login');
      return;
    }

    try {
      const user = JSON.parse(userStr);
      setUserId(user.id);
    } catch (e) {
      console.error('Failed to parse user from localStorage', e);
      router.push('/login');
    } finally {
      setLoading(false);
    }
  }, [router]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500 mb-4"></div>
          <p className="text-gray-600">Loading chat interface...</p>
        </div>
      </div>
    );
  }

  if (!userId) {
    return null; // Redirect effect will handle this
  }

  // Function to trigger a refresh of tasks in the parent context if needed
  const handleTasksModified = () => {
    // This could dispatch an event or use a global state management solution
    // For now, we'll dispatch a custom event that other components can listen for
    window.dispatchEvent(new CustomEvent('tasksModified'));
  };

  return (
    <div className="max-w-4xl mx-auto p-4">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">AI Task Assistant</h1>
        <p className="text-gray-600">Manage your tasks with natural language</p>
      </div>

      <div className="bg-white rounded-lg shadow-md border border-gray-200 h-[calc(100vh-200px)] min-h-[500px]">
        <ChatUI userId={userId} onTasksModified={handleTasksModified} />
      </div>
    </div>
  );
}