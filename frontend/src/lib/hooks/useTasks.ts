import { useState, useCallback } from 'react';
import { taskApi } from '@/lib/api';
import { Task, TaskFormData } from '@/types';

export const useTasks = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);

  const fetchTasks = useCallback(async (userId: string, options: { delayAfterChat?: boolean } = {}) => {
    console.log('fetchTasks called with userId:', userId, 'options:', options); // Add logging
    setIsLoading(true);
    setError(null);

    // Check if token exists before making the request
    const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
    if (!token) {
      const errorMessage = 'No authentication token found. Please log in again.';
      setError(errorMessage);
      console.error(errorMessage);

      if (typeof window !== 'undefined') {
        window.location.href = '/login';
      }
      setIsLoading(false);
      return;
    }

    try {
      // Add delay if this is called after a chatbot task creation
      if (options.delayAfterChat) {
        console.log('Delaying before fetching tasks after chatbot action...');
        // Wait for the database transaction to complete
        await new Promise(resolve => setTimeout(resolve, 1500)); // Increased delay after chatbot action
      } else {
        // Check if a chat request is currently in flight to prevent race conditions
        const isChatRequestInFlight = typeof window !== 'undefined'
          ? localStorage.getItem('isChatRequestInFlight')
          : 'false';

        if (isChatRequestInFlight === 'true') {
          console.log('Chat request in flight, waiting before fetching tasks...');
          // Wait a bit if a chat request is in flight
          await new Promise(resolve => setTimeout(resolve, 1000));
        }
      }

      console.log('Making API call to fetch tasks...');
      const response = await taskApi.getTasks(userId);
      console.log('Received tasks from API:', response.data);

      // Remove user_id from each task (frontend doesn't need it)
      const mappedTasks = response.data.map((task: any) => ({
        id: task.id,
        title: task.title,
        description: task.description,
        completed: task.completed,
        created_at: task.created_at,
        updated_at: task.updated_at,
      }));

      console.log('Setting tasks in state:', mappedTasks);
      setTasks(mappedTasks);
    } catch (err: any) {
      // Enhanced error handling for network errors
      let errorMessage = 'Failed to load tasks';

      if (err.message && err.message.includes('No valid authentication token found')) {
        errorMessage = 'Authentication expired. Please log in again.';
        // Clear auth tokens and redirect to login
        if (typeof window !== 'undefined') {
          localStorage.removeItem('auth_token');
          localStorage.removeItem('auth_user');
          window.location.href = '/login';
        }
      } else if (err.message && err.message.includes('Network Error')) {
        errorMessage = 'Network connection error. Please check your internet connection and try again.';
      } else if (err.response?.status === 401) {
        errorMessage = 'Authentication expired. Please log in again.';
        // Clear auth tokens and redirect to login
        if (typeof window !== 'undefined') {
          localStorage.removeItem('auth_token');
          localStorage.removeItem('auth_user');
          window.location.href = '/login';
        }
      } else if (err.response?.status === 403) {
        errorMessage = 'Access forbidden. Please log in again.';
      } else if (err.response?.status >= 500) {
        errorMessage = 'Server error. Please try again later.';
      }

      setError(errorMessage);
      console.error(errorMessage, err);
    } finally {
      setIsLoading(false);
      console.log('Finished fetchTasks, isLoading set to false');
    }
  }, []);

  const createTask = useCallback(async (userId: string, data: TaskFormData) => {
    setIsSaving(true);
    setError(null);

    // Check if token exists before making the request
    const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
    if (!token) {
      const errorMessage = 'No authentication token found. Please log in again.';
      setError(errorMessage);

      if (typeof window !== 'undefined') {
        window.location.href = '/login';
      }
      setIsSaving(false);
      throw new Error(errorMessage);
    }

    try {
      const response = await taskApi.createTask(userId, {
        title: data.title,
        description: data.description || '',
      });

      const newTask: Task = {
        id: response.data.id,
        title: response.data.title,
        description: response.data.description,
        completed: response.data.completed,
        created_at: response.data.created_at,
        updated_at: response.data.updated_at,
      };

      setTasks((prev) => [newTask, ...prev]);
      return newTask;
    } catch (err: any) {
      const errorMessage = err.response?.data?.error || 'Failed to create task';
      setError(errorMessage);
      throw new Error(errorMessage);
    } finally {
      setIsSaving(false);
    }
  }, []);

  const updateTask = useCallback(
    async (userId: string, taskId: string, data: TaskFormData) => {
      setIsSaving(true);
      setError(null);
      setEditingId(taskId);

      // Check if token exists before making the request
      const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
      if (!token) {
        const errorMessage = 'No authentication token found. Please log in again.';
        setError(errorMessage);

        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
        setIsSaving(false);
        setEditingId(null);
        throw new Error(errorMessage);
      }

      try {
        const response = await taskApi.updateTask(userId, taskId, {
          title: data.title,
          description: data.description || '',
        });

        const updatedTask: Task = {
          id: response.data.id,
          title: response.data.title,
          description: response.data.description,
          completed: response.data.completed,
          created_at: response.data.created_at,
          updated_at: response.data.updated_at,
        };

        setTasks((prev) =>
          prev.map((t) => (t.id === taskId ? updatedTask : t))
        );
        return updatedTask;
      } catch (err: any) {
        const errorMessage = err.response?.data?.error || 'Failed to update task';
        setError(errorMessage);
        throw new Error(errorMessage);
      } finally {
        setIsSaving(false);
        setEditingId(null);
      }
    },
    []
  );

  const deleteTask = useCallback(async (userId: string, taskId: string) => {
    setIsSaving(true);
    setError(null);
    setEditingId(taskId);

    // Check if token exists before making the request
    const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
    if (!token) {
      const errorMessage = 'No authentication token found. Please log in again.';
      setError(errorMessage);

      if (typeof window !== 'undefined') {
        window.location.href = '/login';
      }
      setIsSaving(false);
      setEditingId(null);
      throw new Error(errorMessage);
    }

    try {
      await taskApi.deleteTask(userId, taskId);
      setTasks((prev) => prev.filter((t) => t.id !== taskId));
    } catch (err: any) {
      const errorMessage = err.response?.data?.error || 'Failed to delete task';
      setError(errorMessage);
      throw new Error(errorMessage);
    } finally {
      setIsSaving(false);
      setEditingId(null);
    }
  }, []);

  const toggleComplete = useCallback(
    async (userId: string, taskId: string, completed: boolean) => {
      // Check if token exists before making the request
      const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
      if (!token) {
        const errorMessage = 'No authentication token found. Please log in again.';
        setError(errorMessage);

        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
        throw new Error(errorMessage);
      }

      // Optimistic update
      setTasks((prev) =>
        prev.map((t) => (t.id === taskId ? { ...t, completed } : t))
      );

      try {
        await taskApi.toggleComplete(userId, taskId, completed);
      } catch (err: any) {
        // Revert optimistic update
        setTasks((prev) =>
          prev.map((t) =>
            t.id === taskId ? { ...t, completed: !completed } : t
          )
        );

        const errorMessage = err.response?.data?.error || 'Failed to update task';
        setError(errorMessage);
        throw new Error(errorMessage);
      }
    },
    []
  );

  return {
    tasks,
    isLoading,
    isSaving,
    error,
    editingId,
    fetchTasks,
    createTask,
    updateTask,
    deleteTask,
    toggleComplete,
  };
};
