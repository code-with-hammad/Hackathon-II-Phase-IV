'use client';

import { useEffect, useState } from 'react';
import { useTasks } from '@/lib/hooks/useTasks';
import { useToast } from '@/components/common/Toast';
import { TaskList } from '@/components/tasks/TaskList';
import { TaskForm } from '@/components/tasks/TaskForm';
import { TaskDeleteConfirm } from '@/components/tasks/TaskDeleteConfirm';
import { Modal } from '@/components/common/Modal';
import { ErrorAlert } from '@/components/common/ErrorAlert';
import { Task } from '@/types';
import type { TaskFormData } from '@/lib/validation';

export default function TasksPage() {
  const [userId, setUserId] = useState<string | null>(null);
  const {
    tasks,
    isLoading,
    error,
    fetchTasks,
    createTask,
    updateTask,
    deleteTask,
    toggleComplete,
    isSaving,
  } = useTasks();
  const { addToast } = useToast();

  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [deletingTask, setDeletingTask] = useState<Task | null>(null);
  const [formError, setFormError] = useState<string | null>(null);
  const [togglingTaskId, setTogglingTaskId] = useState<string | undefined>();
  const [deletingTaskId, setDeletingTaskId] = useState<string | undefined>();

  useEffect(() => {
    const validateAndFetchTasks = async () => {
      const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
      const userStr = typeof window !== 'undefined' ? localStorage.getItem('auth_user') : null;

      // Validate token before proceeding
      if (token) {
        try {
          // Decode and validate the token
          const tokenParts = token.split('.');
          if (tokenParts.length === 3) {
            let payloadString = tokenParts[1];
            while (payloadString.length % 4) {
              payloadString += '=';
            }

            const decodedPayload = atob(payloadString);
            const payload = JSON.parse(decodedPayload);
            const currentTime = Math.floor(Date.now() / 1000);

            if (payload.exp && payload.exp < currentTime) {
              // Token expired, clear auth and redirect
              localStorage.removeItem('auth_token');
              localStorage.removeItem('auth_user');
              if (typeof window !== 'undefined') {
                window.location.href = '/login';
              }
              return;
            }
          }
        } catch (e) {
          console.error('Error validating token:', e);
          localStorage.removeItem('auth_token');
          localStorage.removeItem('auth_user');
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
          return;
        }
      }

      if (token && userStr) {
        try {
          const user = JSON.parse(userStr);
          setUserId(user.id);

          // Wait briefly to ensure token is properly set before fetching tasks
          setTimeout(() => {
            fetchTasks(user.id, {});
          }, 50);
        } catch (e) {
          console.error('Failed to parse user from localStorage', e);
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
        }
      } else {
        // If no token or user, redirect to login
        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
      }
    };

    validateAndFetchTasks();

    // Listen for tasksModified event to refresh tasks when they're updated via chat
    const handleTasksModified = () => {
      console.log('tasksModified event received'); // Add logging for debugging
      const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null;
      const userStr = typeof window !== 'undefined' ? localStorage.getItem('auth_user') : null;

      if (token && userStr) {
        try {
          const user = JSON.parse(userStr);
          // Use delay option when refreshing after chatbot action
          // Check if there's a chat request in flight before fetching tasks
          const isChatRequestInFlight = typeof window !== 'undefined'
            ? window.localStorage.getItem('isChatRequestInFlight')
            : 'false';

          console.log('Chat request in flight:', isChatRequestInFlight); // Add logging

          if (!isChatRequestInFlight || isChatRequestInFlight === 'false') {
            fetchTasks(user.id, { delayAfterChat: true });
          } else {
            // If chat request is in flight, wait a bit before fetching
            setTimeout(() => {
              fetchTasks(user.id, { delayAfterChat: true });
            }, 1000);
          }
        } catch (e) {
          console.error('Failed to parse user from localStorage', e);
        }
      }
    };

    window.addEventListener('tasksModified', handleTasksModified);

    // Cleanup listener on component unmount
    return () => {
      window.removeEventListener('tasksModified', handleTasksModified);
    };
  }, [fetchTasks]);

  const handleCreateTask = async (data: TaskFormData) => {
    if (!userId) return;

    setFormError(null);
    try {
      await createTask(userId, data);
      setIsCreateModalOpen(false);
      addToast('Task created successfully!', 'success');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to create task';
      setFormError(message);
    }
  };

  const handleEditTask = (task: Task) => {
    setEditingTask(task);
    setFormError(null);
  };

  const handleSaveEdit = async (data: TaskFormData) => {
    if (!userId || !editingTask) return;

    setFormError(null);
    try {
      await updateTask(userId, editingTask.id, data);
      setEditingTask(null);
      addToast('Task updated successfully!', 'success');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to update task';
      setFormError(message);
    }
  };

  const handleDeleteClick = (taskId: string) => {
    const taskToDelete = tasks.find(task => task.id === taskId);
    if (taskToDelete) {
      setDeletingTask(taskToDelete);
    }
  };

  const handleConfirmDelete = async () => {
    if (!userId || !deletingTask || !deletingTask.id) return;

    setDeletingTaskId(deletingTask.id);
    try {
      await deleteTask(userId, deletingTask.id);
      setDeletingTask(null);
      addToast('Task deleted successfully!', 'success');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to delete task';
      addToast(message, 'error');
    } finally {
      setDeletingTaskId(undefined);
    }
  };

  const handleToggleComplete = async (taskId: string, completed: boolean) => {
    if (!userId) return;

    setTogglingTaskId(taskId);
    try {
      await toggleComplete(userId, taskId, completed);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to update task';
      addToast(message, 'error');
    } finally {
      setTogglingTaskId(undefined);
    }
  };

  return (
    <div className="space-y-6">
      {error && <ErrorAlert message={error} onDismiss={() => fetchTasks(userId!, {})} />}

      {/* Add link to AI Chatbot */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-medium text-blue-900">Need help managing your tasks?</h3>
            <p className="text-sm text-blue-700">Use our AI assistant to add, update, and manage tasks with natural language.</p>
          </div>
          <a
            href="/chat"
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium"
          >
            Open AI Assistant
          </a>
        </div>
      </div>

      <TaskList
        tasks={tasks}
        onNewTask={() => setIsCreateModalOpen(true)}
        onEdit={handleEditTask}
        onDelete={handleDeleteClick}
        onToggleComplete={handleToggleComplete}
        isTogglingComplete={!!togglingTaskId}
        isDeletingTaskId={deletingTaskId}
        isLoading={isLoading}
      />

      {/* Create Task Modal */}
      <Modal
        isOpen={isCreateModalOpen}
        title="Create New Task"
        onClose={() => {
          setIsCreateModalOpen(false);
          setFormError(null);
        }}
        closeOnEscape={!isSaving}
        closeOnBackdrop={!isSaving}
      >
        <TaskForm
          mode="create"
          onSubmit={handleCreateTask}
          onCancel={() => {
            setIsCreateModalOpen(false);
            setFormError(null);
          }}
          isSubmitting={isSaving}
          error={formError || undefined}
        />
      </Modal>

      {/* Edit Task Modal */}
      {editingTask && (
        <Modal
          isOpen={!!editingTask}
          title="Edit Task"
          onClose={() => {
            setEditingTask(null);
            setFormError(null);
          }}
          closeOnEscape={!isSaving}
          closeOnBackdrop={!isSaving}
        >
          <TaskForm
            mode="edit"
            task={editingTask}
            onSubmit={handleSaveEdit}
            onCancel={() => {
              setEditingTask(null);
              setFormError(null);
            }}
            isSubmitting={isSaving}
            error={formError || undefined}
          />
        </Modal>
      )}

      {/* Delete Confirmation Modal */}
      <TaskDeleteConfirm
        isOpen={!!deletingTask}
        taskTitle={deletingTask?.title || ''}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeletingTask(null)}
        isDeleting={!!deletingTaskId}
      />
    </div>
  );
}
