import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest, { params }: { params: Promise<{ userId: string }> }) {
  try {
    // Extract the user ID from the dynamic route
    const { userId } = await params;

    // Get the request body
    const body = await request.json();
    const { conversation_id, message } = body;

    // Verify authentication (simplified - in a real app you'd validate the JWT token)
    const authHeader = request.headers.get('authorization');
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return NextResponse.json(
        { error: 'Unauthorized: Missing or invalid token' },
        { status: 401 }
      );
    }

    // Process the message to understand the intent
    const response = await processTaskCommand(userId, message, authHeader);

    // Simulate processing delay
    await new Promise(resolve => setTimeout(resolve, 500));

    // Return the response
    return NextResponse.json({
      conversation_id: conversation_id || `conv_${Date.now()}`,
      response: response,
      timestamp: new Date().toISOString(),
    });
  } catch (error) {
    console.error('Error in chat API:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}

export async function GET(request: NextRequest, { params }: { params: Promise<{ userId: string }> }) {
  try {
    const { userId } = await params;

    // Verify authentication
    const authHeader = request.headers.get('authorization');
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return NextResponse.json(
        { error: 'Unauthorized: Missing or invalid token' },
        { status: 401 }
      );
    }

    // Return a simple welcome message for GET requests
    return NextResponse.json({
      message: `Welcome to the chat API for user ${userId}`,
      timestamp: new Date().toISOString(),
    });
  } catch (error) {
    console.error('Error in chat API GET:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}

// Helper function to process task commands
async function processTaskCommand(userId: string, message: string, authHeader: string | null): Promise<string> {
  // Normalize the message for processing
  const lowerMessage = message.toLowerCase().trim();

  // Determine the intent based on keywords
  if (lowerMessage.includes('show') || lowerMessage.includes('list') || lowerMessage.includes('view') || lowerMessage.includes('get') || lowerMessage.includes('see')) {
    if (lowerMessage.includes('task') || lowerMessage.includes('todo')) {
      if (lowerMessage.includes('pending') || lowerMessage.includes('incomplete') || lowerMessage.includes('not done')) {
        return await getPendingTasks(userId, authHeader);
      } else if (lowerMessage.includes('completed') || lowerMessage.includes('done')) {
        return await getCompletedTasks(userId, authHeader);
      } else {
        return await getAllTasks(userId, authHeader);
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
        return await createTask(userId, taskTitle, authHeader);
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
        return await completeTask(userId, taskId, authHeader);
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
        return await deleteTask(userId, taskId, authHeader);
      } else {
        return "I can help you delete a task. Please specify which task by number.";
      }
    }
  }

  // Default response if no specific intent is recognized
  return `I understand you said: "${message}". I can help you manage your tasks. You can ask me to add tasks, show your tasks, or mark tasks as complete.`;
}

// Helper function to get all tasks for a user
async function getAllTasks(userId: string, authHeader: string | null): Promise<string> {
  try {
    // Extract the base URL from environment variables
    const baseUrl = process.env.NEXT_PUBLIC_TASK_API_BASE_URL || 'http://127.0.0.1:8000';

    // Call the backend API to get tasks
    const response = await fetch(`${baseUrl}/api/${userId}/tasks`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': authHeader || '',
      },
    });

    if (!response.ok) {
      const errorData = await response.text();
      throw new Error(`Failed to get tasks: ${response.status} - ${errorData}`);
    }

    const tasksData = await response.json();

    if (tasksData && tasksData.length > 0) {
      const taskList = tasksData.map((task: any, index: number) =>
        `${index + 1}. ${task.title} - [${task.completed ? 'Completed' : 'Pending'}]`
      ).join('\n');

      return `Here are your tasks:\n\n${taskList}\n\nYou can ask me to add more tasks or mark tasks as complete.`;
    } else {
      return "You don't have any tasks yet. You can ask me to add a task.";
    }
  } catch (error) {
    console.error('Error getting tasks:', error);
    return "I'm sorry, I couldn't retrieve your tasks at the moment.";
  }
}

// Helper function to get pending tasks for a user
async function getPendingTasks(userId: string, authHeader: string | null): Promise<string> {
  try {
    // Extract the base URL from environment variables
    const baseUrl = process.env.NEXT_PUBLIC_TASK_API_BASE_URL || 'http://127.0.0.1:8000';

    // Call the backend API to get tasks
    const response = await fetch(`${baseUrl}/api/${userId}/tasks`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': authHeader || '',
      },
    });

    if (!response.ok) {
      const errorData = await response.text();
      throw new Error(`Failed to get tasks: ${response.status} - ${errorData}`);
    }

    const tasksData = await response.json();
    const pendingTasks = tasksData.filter((task: any) => !task.completed);

    if (pendingTasks.length > 0) {
      const taskList = pendingTasks.map((task: any, index: number) =>
        `${index + 1}. ${task.title}`
      ).join('\n');

      return `Here are your pending tasks:\n\n${taskList}\n\nYou have ${pendingTasks.length} pending tasks. Would you like to mark any as complete?`;
    } else {
      return "You don't have any pending tasks.";
    }
  } catch (error) {
    console.error('Error getting pending tasks:', error);
    return "I'm sorry, I couldn't retrieve your pending tasks at the moment.";
  }
}

// Helper function to get completed tasks for a user
async function getCompletedTasks(userId: string, authHeader: string | null): Promise<string> {
  try {
    // Extract the base URL from environment variables
    const baseUrl = process.env.NEXT_PUBLIC_TASK_API_BASE_URL || 'http://127.0.0.1:8000';

    // Call the backend API to get tasks
    const response = await fetch(`${baseUrl}/api/${userId}/tasks`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': authHeader || '',
      },
    });

    if (!response.ok) {
      const errorData = await response.text();
      throw new Error(`Failed to get tasks: ${response.status} - ${errorData}`);
    }

    const tasksData = await response.json();
    const completedTasks = tasksData.filter((task: any) => task.completed);

    if (completedTasks.length > 0) {
      const taskList = completedTasks.map((task: any, index: number) =>
        `${index + 1}. ${task.title}`
      ).join('\n');

      return `Here are your completed tasks:\n\n${taskList}\n\nYou have ${completedTasks.length} completed tasks. Would you like to see your pending tasks?`;
    } else {
      return "You don't have any completed tasks yet.";
    }
  } catch (error) {
    console.error('Error getting completed tasks:', error);
    return "I'm sorry, I couldn't retrieve your completed tasks at the moment.";
  }
}

// Helper function to create a task
async function createTask(userId: string, taskTitle: string, authHeader: string | null): Promise<string> {
  try {
    // In a real implementation, you would call your backend API to create a task
    // Extract the base URL from environment variables
    const baseUrl = process.env.NEXT_PUBLIC_TASK_API_BASE_URL || 'http://127.0.0.1:8000';

    // Call the backend API to create the task
    const response = await fetch(`${baseUrl}/api/${userId}/tasks`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': authHeader || '',
      },
      body: JSON.stringify({
        title: taskTitle,
        description: '' // Add an empty description by default
      }),
    });

    if (!response.ok) {
      const errorData = await response.text();
      throw new Error(`Failed to create task: ${response.status} - ${errorData}`);
    }

    const taskData = await response.json();
    return `I've added the task "${taskTitle}" (ID: ${taskData.id}) to your list. You can ask me to show your tasks to see it.`;
  } catch (error) {
    console.error('Error creating task:', error);
    return `I'm sorry, I couldn't add the task "${taskTitle}" at the moment. Error: ${error instanceof Error ? error.message : String(error)}`;
  }
}

// Helper function to mark a task as complete
async function completeTask(userId: string, taskId: string, authHeader: string | null): Promise<string> {
  try {
    // Extract the base URL from environment variables
    const baseUrl = process.env.NEXT_PUBLIC_TASK_API_BASE_URL || 'http://127.0.0.1:8000';

    // Call the backend API to update the task
    const response = await fetch(`${baseUrl}/api/${userId}/tasks/${taskId}/complete`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': authHeader || '',
      },
      body: JSON.stringify({ completed: true }),
    });

    if (!response.ok) {
      const errorData = await response.text();
      throw new Error(`Failed to complete task: ${response.status} - ${errorData}`);
    }

    // We don't need the response data for a PATCH request to mark as complete
    return `I've marked task ${taskId} as complete. You can ask me to show your tasks to see the updated list.`;
  } catch (error) {
    console.error('Error completing task:', error);
    return `I'm sorry, I couldn't mark task ${taskId} as complete at the moment. Error: ${error instanceof Error ? error.message : String(error)}`;
  }
}

// Helper function to delete a task
async function deleteTask(userId: string, taskId: string, authHeader: string | null): Promise<string> {
  try {
    // Extract the base URL from environment variables
    const baseUrl = process.env.NEXT_PUBLIC_TASK_API_BASE_URL || 'http://127.0.0.1:8000';

    // Call the backend API to delete the task
    const response = await fetch(`${baseUrl}/api/${userId}/tasks/${taskId}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': authHeader || '',
      },
    });

    if (!response.ok) {
      const errorData = await response.text();
      throw new Error(`Failed to delete task: ${response.status} - ${errorData}`);
    }

    return `I've deleted task ${taskId} from your list. You can ask me to show your remaining tasks.`;
  } catch (error) {
    console.error('Error deleting task:', error);
    return `I'm sorry, I couldn't delete task ${taskId} at the moment. Error: ${error instanceof Error ? error.message : String(error)}`;
  }
}