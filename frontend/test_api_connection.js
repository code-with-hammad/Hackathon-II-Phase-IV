// Test script to check API connection
const axios = require('axios');

async function testApiConnection() {
  console.log('Testing API connection...\n');

  // Test 1: Check if backend is reachable
  try {
    console.log('1. Testing backend health...');
    const healthResponse = await axios.get('http://localhost:8000/health');
    console.log('✅ Backend health check:', healthResponse.status, healthResponse.data);
  } catch (error) {
    console.log('❌ Backend health check failed:', error.message);
    return;
  }

  // Test 2: Test auth endpoint
  try {
    console.log('\n2. Testing auth endpoint...');
    const loginResponse = await axios.post('http://localhost:8000/auth/login', {
      email: 'demo@example.com',
      password: 'password'
    }, {
      headers: {
        'Content-Type': 'application/json'
      }
    });
    console.log('✅ Auth endpoint working:', loginResponse.status);
    console.log('Response data:', loginResponse.data);
  } catch (error) {
    console.log('❌ Auth endpoint failed:', error.message);
    if (error.response) {
      console.log('Status:', error.response.status);
      console.log('Data:', error.response.data);
    }
  }

  // Test 3: Test if CORS is working
  try {
    console.log('\n3. Testing CORS with task endpoint...');
    // First login to get a token
    const loginResponse = await axios.post('http://localhost:8000/auth/login', {
      email: 'demo@example.com',
      password: 'password'
    }, {
      headers: {
        'Content-Type': 'application/json'
      }
    });

    const token = loginResponse.data.token;
    console.log('Got token, now testing task endpoint...');

    const tasksResponse = await axios.get(`http://localhost:8000/api/1/tasks`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });

    console.log('✅ Task endpoint working:', tasksResponse.status);
    console.log('Tasks count:', tasksResponse.data.length);
  } catch (error) {
    console.log('❌ Task endpoint failed:', error.message);
    if (error.response) {
      console.log('Status:', error.response.status);
      console.log('Data:', error.response.data);
    }
  }
}

testApiConnection();