// Simple test script to verify the chat API route works
const http = require('http');

// Test the chat API route
async function testChatAPI() {
  console.log('Testing chat API route...');

  // Since Next.js runs on localhost:3000 by default, we'll test the route
  const userId = 'test-user-123';
  const postData = JSON.stringify({
    message: 'Hello, this is a test message!',
    conversation_id: 'test-conversation-1'
  });

  const options = {
    hostname: 'localhost',
    port: 3000,
    path: `/api/${userId}/chat`,
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer test-token-123',
      'Content-Length': Buffer.byteLength(postData),
    },
  };

  return new Promise((resolve, reject) => {
    const req = http.request(options, (res) => {
      let data = '';

      console.log(`Status: ${res.statusCode}`);
      console.log('Headers:', res.headers);

      res.on('data', (chunk) => {
        data += chunk;
      });

      res.on('end', () => {
        try {
          const jsonData = JSON.parse(data);
          console.log('Response:', jsonData);
          resolve(jsonData);
        } catch (error) {
          console.error('Error parsing JSON:', error);
          console.log('Raw response:', data);
          reject(error);
        }
      });
    });

    req.on('error', (error) => {
      console.error('Request error:', error);
      reject(error);
    });

    req.write(postData);
    req.end();
  });
}

// For development, we'll just log what we expect
console.log('Expected behavior:');
console.log('- API route created at: frontend/src/app/api/[userId]/chat/route.ts');
console.log('- Handles POST requests to: /api/{userId}/chat');
console.log('- Accepts JSON with message and conversation_id');
console.log('- Returns JSON response with response and conversation_id');
console.log('- Includes mock handler in api.ts for offline development');
console.log('');
console.log('To test the API route, start your Next.js development server:');
console.log('cd frontend && npm run dev');
console.log('');
console.log('Then visit http://localhost:3000/(dashboard)/chat in your browser');
console.log('and try sending a message in the chat interface.');