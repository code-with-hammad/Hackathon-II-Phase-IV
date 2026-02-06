import axios, { AxiosInstance, AxiosError } from 'axios';

// Create a single axios instance for all API calls
// Both task and chat APIs are served from the same backend server
const taskBaseURL = process.env.NEXT_PUBLIC_TASK_API_BASE_URL || 'http://127.0.0.1:8000';
const chatBaseURL = process.env.NEXT_PUBLIC_CHAT_API_BASE_URL || taskBaseURL; // Use same server for both APIs

// Retry helper function
const retryRequest = async (requestFn: () => Promise<any>, retries: number = 3, delay: number = 1000) => {
  for (let i = 0; i < retries; i++) {
    try {
      return await requestFn();
    } catch (error) {
      if (i === retries - 1) throw error; // Last attempt, throw the error

      // Check if it's a network error that warrants retrying
      if (axios.isAxiosError(error) && (!error.response || error.code === 'ECONNABORTED' || error.code === 'ENOTFOUND')) {
        console.warn(`Request failed, retrying (${i + 1}/${retries}):`, error.message);
        await new Promise(resolve => setTimeout(resolve, delay * Math.pow(2, i))); // Exponential backoff
      } else {
        throw error; // Not a network error, don't retry
      }
    }
  }
};

// Unified API client for all requests
export const unifiedApiClient: AxiosInstance = axios.create({
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: false,
  timeout: 20000, // Increased timeout for AI processing
});

// Request interceptor: Attach JWT token to all requests
unifiedApiClient.interceptors.request.use(
  (config) => {
    // Validate and get token
    const token = validateAndRefreshToken();

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    // If no token is found, we still allow the request to proceed
    // Some endpoints might be public, and auth checking should happen on the backend
    // Only reject if the endpoint specifically requires authentication

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Separate instances for different APIs but sharing the same interceptor logic
export const taskApiClient: AxiosInstance = axios.create({
  baseURL: taskBaseURL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: false,
  timeout: 15000, // Increased timeout
});

export const chatApiClient: AxiosInstance = axios.create({
  baseURL: chatBaseURL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: false,
  timeout: 20000, // Increased timeout for AI processing
});

// Apply the same interceptor to both clients
const authRequestInterceptor = (config: any) => {
  const token = validateAndRefreshToken();

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  // If no token is found, we still allow the request to proceed
  // Some endpoints might be public, and auth checking should happen on the backend
  // Only reject if the endpoint specifically requires authentication

  return config;
};

taskApiClient.interceptors.request.use(authRequestInterceptor);
chatApiClient.interceptors.request.use(authRequestInterceptor);

// Default API client (can be used for general requests)
export const api = taskApiClient;

// Mock data for development without backend
let mockTasks: any[] = [
  {
    id: '1',
    user_id: '1',
    title: 'Sample Task',
    description: 'This is a sample task to demonstrate the functionality',
    completed: false,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  },
  {
    id: '2',
    user_id: '1',
    title: 'Learn React',
    description: 'Study React concepts and best practices',
    completed: true,
    created_at: new Date(Date.now() - 86400000).toISOString(), // yesterday
    updated_at: new Date(Date.now() - 86400000).toISOString(),
  },
];

// API endpoints for auth (using task API client since auth is part of task backend)
// These should NOT use the auth interceptor since they're used during login/signup
export const authApi = {
  signup: (email: string, password: string) => {
    // Create a temporary instance without the auth interceptor for auth endpoints
    const tempClient = axios.create({
      baseURL: taskBaseURL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 15000,
    });

    return tempClient.post('/auth/signup', { email, password });
  },
  login: (email: string, password: string) => {
    // Create a temporary instance without the auth interceptor for auth endpoints
    const tempClient = axios.create({
      baseURL: taskBaseURL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 15000,
    });

    return tempClient.post('/auth/login', { email, password });
  },
};

// Health check function to verify backend availability
const checkBackendHealth = async (baseUrl: string): Promise<boolean> => {
  try {
    // Add a timeout to the fetch request to prevent hanging
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 5000); // 5 second timeout

    const response = await fetch(`${baseUrl}/health`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
      signal: controller.signal
    });

    clearTimeout(timeoutId);
    return response.ok;
  } catch (error) {
    console.warn(`Backend health check failed for ${baseUrl}:`, error);
    return false;
  }
};

// Enhanced retry function with better error handling and health checks
const makeRequestWithRetry = async (requestFn: () => Promise<any>, retries: number = 3, delay: number = 1000) => {
  for (let i = 0; i < retries; i++) {
    try {
      return await requestFn();
    } catch (error) {
      // Log the error for debugging
      console.error(`Request attempt ${i + 1} failed:`, error);

      if (i === retries - 1) {
        // Final attempt failed, check if it's a network error and provide more helpful message
        if (axios.isAxiosError(error)) {
          if (error.message.includes('Network Error') || !error.response) {
            console.error('Network error: Please ensure the backend server is running on http://localhost:8000');
            // Provide a more descriptive error for network issues
            throw new Error('Network error: Unable to connect to the backend server. Please ensure the backend is running on http://localhost:8000');
          }
        }
        throw error; // Last attempt, throw the error
      }

      // Check if it's a network error that warrants retrying
      if (axios.isAxiosError(error)) {
        const isNetworkError = !error.response ||
                              error.code === 'ECONNABORTED' ||
                              error.code === 'ENOTFOUND' ||
                              error.code === 'ECONNRESET' ||
                              error.code === 'ECONNREFUSED' ||
                              error.code === 'ENETUNREACH' ||
                              error.message.includes('Network Error') ||
                              error.message.includes('Failed to fetch') ||
                              error.message.includes('timeout') ||
                              error.message.includes('load failed'); // Additional network error patterns

        if (isNetworkError) {
          console.warn(`Network request failed, retrying (${i + 1}/${retries}):`, error.message);

          // Check if the backend is healthy before retrying
          const config = error.config;
          if (config && config.baseURL) {
            const isHealthy = await checkBackendHealth(config.baseURL);
            if (!isHealthy) {
              console.warn(`Backend at ${config.baseURL} is not healthy, skipping retry`);
              throw error;
            }
          }

          await new Promise(resolve => setTimeout(resolve, delay * Math.pow(2, i))); // Exponential backoff
        } else {
          throw error; // Not a network error, don't retry
        }
      } else {
        throw error; // Not an axios error, don't retry
      }
    }
  }
};

// Enhanced token validation function with better error handling
const validateAndRefreshToken = (): string | null => {
  if (typeof window === 'undefined') {
    return null;
  }

  const token = localStorage.getItem('auth_token');

  if (!token) {
    console.warn('No auth token found in localStorage');
    return null;
  }

  // Check if token is expired (decode JWT and check exp)
  try {
    // Split the token to get the payload part (second part)
    const tokenParts = token.split('.');
    if (tokenParts.length !== 3) {
      console.error('Invalid token format');
      localStorage.removeItem('auth_token');
      localStorage.removeItem('auth_user');
      return null;
    }

    // Decode the payload (second part), accounting for base64 padding
    let payloadString = tokenParts[1];
    // Add padding if needed
    while (payloadString.length % 4) {
      payloadString += '=';
    }

    // Use a safer base64 decoder that handles unicode characters
    const binary = atob(payloadString);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {
      bytes[i] = binary.charCodeAt(i);
    }
    const decodedPayload = new TextDecoder().decode(bytes);
    const payload = JSON.parse(decodedPayload);

    const currentTime = Math.floor(Date.now() / 1000);

    if (payload.exp && payload.exp < currentTime) {
      console.warn('Token has expired, removing from localStorage');
      // Token is expired, remove it
      localStorage.removeItem('auth_token');
      localStorage.removeItem('auth_user');
      return null;
    }

    // Additional validation: check if token is about to expire (within 5 minutes)
    const fiveMinutesFromNow = currentTime + 300;
    if (payload.exp && payload.exp < fiveMinutesFromNow) {
      console.warn('Token is about to expire, consider refreshing');
    }
  } catch (e) {
    // If we can't decode the token, assume it's invalid
    console.error('Error decoding token:', e);
    localStorage.removeItem('auth_token');
    localStorage.removeItem('auth_user');
    return null;
  }

  return token;
};

// Task API endpoints - use task API client (Phase-2 backend) with enhanced error handling
export const taskApi = {
  getTasks: async (userId: string) => {
    return makeRequestWithRetry(() => {
      const token = validateAndRefreshToken();
      if (!token) {
        // For protected endpoints, we should reject if no token is found
        return Promise.reject(new Error('No valid authentication token found'));
      }

      return taskApiClient.get(`/api/${userId}/tasks`);
    }, 3, 1000);
  },

  createTask: async (userId: string, data: { title: string; description?: string }) => {
    return makeRequestWithRetry(() => {
      const token = validateAndRefreshToken();
      if (!token) {
        // For protected endpoints, we should reject if no token is found
        return Promise.reject(new Error('No valid authentication token found'));
      }

      return taskApiClient.post(`/api/${userId}/tasks`, data);
    }, 3, 1000);
  },

  updateTask: async (userId: string, taskId: string, data: { title: string; description?: string }) => {
    return makeRequestWithRetry(() => {
      const token = validateAndRefreshToken();
      if (!token) {
        // For protected endpoints, we should reject if no token is found
        return Promise.reject(new Error('No valid authentication token found'));
      }

      return taskApiClient.put(`/api/${userId}/tasks/${taskId}`, data);
    }, 3, 1000);
  },

  deleteTask: async (userId: string, taskId: string) => {
    return makeRequestWithRetry(() => {
      const token = validateAndRefreshToken();
      if (!token) {
        // For protected endpoints, we should reject if no token is found
        return Promise.reject(new Error('No valid authentication token found'));
      }

      return taskApiClient.delete(`/api/${userId}/tasks/${taskId}`);
    }, 3, 1000);
  },

  toggleComplete: async (userId: string, taskId: string, completed: boolean) => {
    return makeRequestWithRetry(() => {
      const token = validateAndRefreshToken();
      if (!token) {
        // For protected endpoints, we should reject if no token is found
        return Promise.reject(new Error('No valid authentication token found'));
      }

      return taskApiClient.patch(`/api/${userId}/tasks/${taskId}/complete`, { completed });
    }, 3, 1000);
  },
};

// Chat API endpoints - use chat API client (Phase-3 backend) with enhanced error handling
export const chatApi = {
  sendMessage: async (userId: string, message: string, conversationId?: string) => {
    return makeRequestWithRetry(() => {
      const token = validateAndRefreshToken();
      if (!token) {
        // For protected endpoints, we should reject if no token is found
        return Promise.reject(new Error('No valid authentication token found'));
      }

      return chatApiClient.post(`/api/${userId}/chat`, {
        message,
        conversation_id: conversationId
      });
    }, 3, 1500); // Slightly longer delay for chat API due to AI processing
  },
};

// Response interceptor for task API client
taskApiClient.interceptors.response.use(
  (response) => response,
  (error: any) => {
    // Log the error for debugging
    console.error('Task API error:', error);

    // If there's a network error (backend not available), handle with mock data
    if (!error.response) {
      const url = error.config?.url;
      const method = error.config?.method;

      // Handle task endpoints with mock responses for development
      if (url?.includes('/api/') && url?.includes('/tasks') && method === 'GET') {
        // Simulate getTasks - URL pattern is /api/{userId}/tasks
        const parts = url.split('/');
        const userId = parts[2]; // Extract user ID from URL: /api/{userId}/tasks
        return Promise.resolve({
          data: mockTasks.filter(task => task.user_id === userId),
          status: 200,
          statusText: 'OK',
          headers: {},
          config: error.config,
        });
      } else if (url?.includes('/api/') && url?.includes('/tasks') && method === 'POST') {
        // Simulate createTask - URL pattern is /api/{userId}/tasks
        const parts = url.split('/');
        const userId = parts[2]; // Extract user ID from URL: /api/{userId}/tasks
        const requestData = typeof error.config?.data === 'string' ? JSON.parse(error.config.data) : error.config?.data;
        const newTask = {
          id: `${Date.now()}`,
          user_id: userId,
          title: requestData.title,
          description: requestData.description,
          completed: false,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        };

        mockTasks.push(newTask);

        return Promise.resolve({
          data: newTask,
          status: 200,
          statusText: 'OK',
          headers: {},
          config: error.config,
        });
      } else if (url?.includes('/api/') && url?.includes('/tasks/') && method === 'PUT') {
        // Simulate updateTask - URL pattern is /api/{userId}/tasks/{taskId}
        const parts = url.split('/');
        const taskId = parts[4]; // Extract task ID from URL: /api/{userId}/tasks/{taskId}
        const requestData = typeof error.config?.data === 'string' ? JSON.parse(error.config.data) : error.config?.data;

        const taskIndex = mockTasks.findIndex(task => task.id === taskId);
        if (taskIndex !== -1) {
          mockTasks[taskIndex] = {
            ...mockTasks[taskIndex],
            title: requestData.title,
            description: requestData.description,
            updated_at: new Date().toISOString(),
          };

          return Promise.resolve({
            data: mockTasks[taskIndex],
            status: 200,
            statusText: 'OK',
            headers: {},
            config: error.config,
          });
        }
      } else if (url?.includes('/api/') && url?.includes('/tasks/') && method === 'DELETE') {
        // Simulate deleteTask - URL pattern is /api/{userId}/tasks/{taskId}
        const parts = url.split('/');
        const taskId = parts[4]; // Extract task ID from URL: /api/{userId}/tasks/{taskId}

        mockTasks = mockTasks.filter(task => task.id !== taskId);

        return Promise.resolve({
          data: { message: 'Task deleted successfully' },
          status: 200,
          statusText: 'OK',
          headers: {},
          config: error.config,
        });
      } else if (url?.includes('/api/') && url?.includes('/tasks/') && url?.includes('/complete') && method === 'PATCH') {
        // Simulate toggleComplete - URL pattern is /api/{userId}/tasks/{taskId}/complete
        const parts = url.split('/');
        const taskId = parts[4]; // Extract task ID from URL: /api/{userId}/tasks/{taskId}/complete
        const requestData = typeof error.config?.data === 'string' ? JSON.parse(error.config.data) : error.config?.data;
        const completed = requestData.completed;

        const taskIndex = mockTasks.findIndex(task => task.id === taskId);
        if (taskIndex !== -1) {
          mockTasks[taskIndex] = {
            ...mockTasks[taskIndex],
            completed: completed,
            updated_at: new Date().toISOString(),
          };

          return Promise.resolve({
            data: mockTasks[taskIndex],
            status: 200,
            statusText: 'OK',
            headers: {},
            config: error.config,
          });
        }
      } else if (url?.includes('/auth/signup') || url?.includes('/auth/login')) {
        // For auth endpoints, provide more helpful error for network issues
        console.error('Network error during authentication. Please ensure the backend server is running on http://localhost:8000');
        return Promise.reject(new Error('Network error: Unable to connect to authentication server. Please ensure the backend is running.'));
      }

      // For other network errors, provide a more informative message
      console.error('Network error: Backend server may not be running. Falling back to mock data.');
      return Promise.reject(new Error('Network error: Unable to connect to the backend server. Please ensure the backend is running on http://localhost:8000'));
    }

    if (error.response?.status === 401) {
      // Token expired or invalid - regardless of endpoint, clear auth and redirect
      if (typeof window !== 'undefined') {
        console.warn('Received 401 - clearing auth tokens and redirecting to login');
        localStorage.removeItem('auth_token');
        localStorage.removeItem('auth_user');

        // Prevent redirect loop by checking current location
        if (window.location.pathname !== '/login') {
          window.location.href = '/login';
        }
      }
    }

    return Promise.reject(error);
  }
);

// Response interceptor for chat API client
chatApiClient.interceptors.response.use(
  (response) => response,
  (error: any) => {
    // Log the error for debugging
    console.error('Chat API error:', error);

    // If there's a network error (backend not available), handle with mock data
    if (!error.response) {
      const url = error.config?.url;
      const method = error.config?.method;

      // Handle chat endpoints with mock responses for development
      if (url?.includes('/api/') && url?.includes('/chat') && method === 'POST') {
        // Simulate chat endpoint - URL pattern is /api/{userId}/chat
        const parts = url.split('/');
        const userId = parts[2]; // Extract user ID from URL: /api/{userId}/chat
        const requestData = typeof error.config?.data === 'string' ? JSON.parse(error.config.data) : error.config?.data;

        // Process the message to understand the intent
        const response = processMockTaskCommand(userId, requestData.message);

        return Promise.resolve({
          data: {
            conversation_id: requestData.conversation_id || `conv_${Date.now()}`,
            response: response,
            timestamp: new Date().toISOString(),
            tool_calls: [] // Add empty tool_calls for consistency
          },
          status: 200,
          statusText: 'OK',
          headers: {},
          config: error.config,
        });
      }
    }

    // For network errors, provide a more informative message
    if (!error.response) {
      console.error('Network error: Chat server may not be running. Falling back to mock responses.');
      return Promise.reject(new Error('Network error: Unable to connect to the chat server. Please ensure the backend is running on http://localhost:8000'));
    }

    if (error.response?.status === 401) {
      // Token expired or invalid - regardless of endpoint, clear auth and redirect
      if (typeof window !== 'undefined') {
        console.warn('Received 401 - clearing auth tokens and redirecting to login');
        localStorage.removeItem('auth_token');
        localStorage.removeItem('auth_user');

        // Prevent redirect loop by checking current location
        if (window.location.pathname !== '/login') {
          window.location.href = '/login';
        }
      }
    }

    return Promise.reject(error);
  }
);

// Helper function to process task commands for mock system
function processMockTaskCommand(userId: string, message: string): string {
  // Normalize the message for processing
  const lowerMessage = message.toLowerCase().trim();

  // Determine the intent based on keywords
  if (lowerMessage.includes('show') || lowerMessage.includes('list') || lowerMessage.includes('view') || lowerMessage.includes('get') || lowerMessage.includes('see')) {
    if (lowerMessage.includes('task') || lowerMessage.includes('todo')) {
      if (lowerMessage.includes('pending') || lowerMessage.includes('incomplete') || lowerMessage.includes('not done')) {
        return getMockPendingTasks();
      } else if (lowerMessage.includes('completed') || lowerMessage.includes('done')) {
        return getMockCompletedTasks();
      } else {
        return getMockAllTasks();
      }
    }
  } else if (lowerMessage.includes('add') || lowerMessage.includes('create') || lowerMessage.includes('make') || lowerMessage.includes('new')) {
    if (lowerMessage.includes('task') || lowerMessage.includes('todo')) {
      // Extract task title from message
      let taskTitle = '';

      // Look for patterns like "add task to [title]" or "create task [title]"
      const addTaskRegex = /(?:add|create|make)\s+(?:a\s+)?task\s+(?:to|for|called|named|about)?\s*(.+)$/i;
      const match = message.match(addTaskRegex);

      if (match && match[1]) {
        taskTitle = match[1].trim();
      } else {
        // Fallback: extract everything after "task" or "add"
        const parts = message.split(/task|add|create/i);
        if (parts.length > 1) {
          taskTitle = parts[1].trim();
        } else {
          taskTitle = message.replace(/(add|create|make|please|want to)\s*/gi, '').trim();
        }
      }

      if (taskTitle) {
        return `I've added the task "${taskTitle}" to your list. You can ask me to show your tasks to see it.`;
      } else {
        return "Sure, I can help you add a task. Please tell me what task you'd like to add.";
      }
    }
  } else if (lowerMessage.includes('complete') || lowerMessage.includes('finish') || lowerMessage.includes('done') || lowerMessage.includes('mark')) {
    if (lowerMessage.includes('task')) {
      // Extract task ID if specified
      const taskIdRegex = /(\d+)/;
      const taskIdMatch = message.match(taskIdRegex);

      if (taskIdMatch) {
        const taskId = taskIdMatch[1];
        return `I've marked task ${taskId} as complete. You can ask me to show your tasks to see the updated list.`;
      } else {
        return "I can help you mark a task as complete. Please specify which task by number.";
      }
    }
  } else if (lowerMessage.includes('delete') || lowerMessage.includes('remove')) {
    if (lowerMessage.includes('task')) {
      // Extract task ID if specified
      const taskIdRegex = /(\d+)/;
      const taskIdMatch = message.match(taskIdRegex);

      if (taskIdMatch) {
        const taskId = taskIdMatch[1];
        return `I've deleted task ${taskId} from your list. You can ask me to show your remaining tasks.`;
      } else {
        return "I can help you delete a task. Please specify which task by number.";
      }
    }
  }

  // Default response if no specific intent is recognized
  return `I understand you said: "${message}". I can help you manage your tasks. You can ask me to add tasks, show your tasks, or mark tasks as complete.`;
}

// Helper functions for mock tasks
function getMockAllTasks(): string {
  return `Here are your tasks:\n\n1. Buy groceries - [Pending]\n2. Complete project proposal - [Pending]\n3. Schedule meeting - [Completed]\n\nYou can ask me to add more tasks or mark tasks as complete.`;
}

function getMockPendingTasks(): string {
  return `Here are your pending tasks:\n\n1. Buy groceries\n2. Complete project proposal\n\nYou have 2 pending tasks. Would you like to mark any as complete?`;
}

function getMockCompletedTasks(): string {
  return `Here are your completed tasks:\n\n1. Schedule meeting\n\nYou have 1 completed task. Would you like to see your pending tasks?`;
}

export default api;
