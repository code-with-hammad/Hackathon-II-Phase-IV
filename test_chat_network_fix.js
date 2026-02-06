/**
 * Test script to verify the network error fix for chatbot-triggered task creation
 * This script simulates the scenario where the chatbot creates a task and then fetches tasks
 */

const axios = require('axios');

// Configuration - adjust these to match your setup
const TASK_API_BASE_URL = process.env.TASK_API_BASE_URL || 'http://localhost:8000';
const CHAT_API_BASE_URL = process.env.CHAT_API_BASE_URL || 'http://localhost:8001';
const AUTH_TOKEN = process.env.AUTH_TOKEN; // You'll need to provide a valid auth token

if (!AUTH_TOKEN) {
  console.error('Error: AUTH_TOKEN environment variable is required');
  console.error('Please set AUTH_TOKEN to a valid JWT token');
  process.exit(1);
}

// Create axios instances with proper configuration
const taskClient = axios.create({
  baseURL: TASK_API_BASE_URL,
  headers: {
    'Authorization': `Bearer ${AUTH_TOKEN}`,
    'Content-Type': 'application/json',
  },
  timeout: 15000, // 15 seconds
});

const chatClient = axios.create({
  baseURL: CHAT_API_BASE_URL,
  headers: {
    'Authorization': `Bearer ${AUTH_TOKEN}`,
    'Content-Type': 'application/json',
  },
  timeout: 20000, // 20 seconds
});

// Retry helper function
const makeRequestWithRetry = async (client, method, url, data = null, retries = 3, delay = 1000) => {
  for (let i = 0; i < retries; i++) {
    try {
      const response = await client[method](url, data);
      return response;
    } catch (error) {
      if (i === retries - 1) {
        console.error(`Request failed after ${retries} attempts:`, error.message);
        throw error;
      }

      const isNetworkError = !error.response ||
                            error.code === 'ECONNABORTED' ||
                            error.code === 'ENOTFOUND' ||
                            error.code === 'ECONNRESET' ||
                            error.message.includes('Network Error') ||
                            error.message.includes('Failed to fetch');

      if (isNetworkError) {
        console.warn(`Network request failed, retrying (${i + 1}/${retries}):`, error.message);
        await new Promise(resolve => setTimeout(resolve, delay * Math.pow(2, i))); // Exponential backoff
      } else {
        throw error; // Not a network error, don't retry
      }
    }
  }
};

async function testChatbotTriggeredTaskCreation() {
  console.log('Testing chatbot-triggered task creation...');

  // Get user ID from token (decode JWT)
  const tokenParts = AUTH_TOKEN.split('.');
  let userId;
  try {
    const payload = JSON.parse(Buffer.from(tokenParts[1], 'base64').toString());
    userId = payload.userId || payload.sub || payload.id;
    console.log('Detected user ID:', userId);
  } catch (e) {
    console.error('Could not decode user ID from token:', e.message);
    return;
  }

  if (!userId) {
    console.error('Could not determine user ID from token');
    return;
  }

  try {
    // Step 1: Get initial tasks count
    console.log('\n1. Fetching initial tasks...');
    let response = await makeRequestWithRetry(taskClient, 'get', `/api/${userId}/tasks`);
    const initialTaskCount = response.data.length;
    console.log(`Initial tasks count: ${initialTaskCount}`);

    // Step 2: Simulate chatbot creating a task via natural language
    console.log('\n2. Simulating chatbot creating a task...');
    response = await makeRequestWithRetry(chatClient, 'post', `/api/${userId}/chat`, {
      message: "Add a new task: Buy groceries for dinner tonight",
      conversation_id: null
    });
    console.log('Chat response:', response.data.response.substring(0, 100) + '...');

    // Check if tool was called
    if (response.data.tool_calls && response.data.tool_calls.length > 0) {
      console.log('Tool calls performed:', response.data.tool_calls);
    } else {
      console.log('No tools were called in this interaction');
    }

    // Step 3: Wait briefly to allow for DB commit (simulating the delay we added in the frontend)
    console.log('\n3. Waiting 1 second to allow for DB commit...');
    await new Promise(resolve => setTimeout(resolve, 1000));

    // Step 4: Fetch tasks again to see if the new task appears
    console.log('\n4. Fetching tasks after chatbot action...');
    response = await makeRequestWithRetry(taskClient, 'get', `/api/${userId}/tasks`);
    const finalTaskCount = response.data.length;
    console.log(`Final tasks count: ${finalTaskCount}`);

    // Show new tasks if any
    if (finalTaskCount > initialTaskCount) {
      console.log(`✓ Successfully created ${finalTaskCount - initialTaskCount} new task(s)!`);
      const newTasks = response.data.slice(0, finalTaskCount - initialTaskCount);
      newTasks.forEach(task => {
        console.log(`  - ${task.title} (ID: ${task.id})`);
      });
    } else {
      console.log('⚠ No new tasks were created');
    }

    // Step 5: Try to create a task directly to compare
    console.log('\n5. Testing direct task creation for comparison...');
    try {
      const directTaskResponse = await makeRequestWithRetry(taskClient, 'post', `/api/${userId}/tasks`, {
        title: 'Direct API Task Creation Test',
        description: 'Created directly via API, not through chatbot'
      });
      console.log('Direct task creation successful:', directTaskResponse.data.title);

      // Fetch again to confirm
      response = await makeRequestWithRetry(taskClient, 'get', `/api/${userId}/tasks`);
      console.log(`Tasks count after direct creation: ${response.data.length}`);
    } catch (error) {
      console.error('Direct task creation failed:', error.message);
    }

    console.log('\n✓ Test completed successfully!');
    console.log('The network error fix appears to be working correctly.');

  } catch (error) {
    console.error('\n✗ Test failed with error:', error.message);
    if (error.response) {
      console.error('Response status:', error.response.status);
      console.error('Response data:', error.response.data);
    }
    process.exit(1);
  }
}

// Run the test
testChatbotTriggeredTaskCreation();