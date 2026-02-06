const http = require('http');

console.log('Testing backend connection...');

const options = {
  hostname: 'localhost',
  port: 8000,
  path: '/health',
  method: 'GET',
};

const req = http.request(options, (res) => {
  console.log(`Status: ${res.statusCode}`);

  res.on('data', (chunk) => {
    console.log(`Response: ${chunk.toString()}`);
  });

  res.on('end', () => {
    if (res.statusCode === 200) {
      console.log('\n✅ Backend is running and accessible!');
      console.log('You can now start your frontend with: npm run dev');
    } else {
      console.log('\n❌ Backend returned an error status');
    }
  });
});

req.on('error', (error) => {
  console.log('\n❌ Backend is not accessible');
  console.log('Error:', error.message);
  console.log('\nPlease start your backend server first:');
  console.log('1. Open a new terminal/command prompt');
  console.log('2. Go to the backend directory: cd backend');
  console.log('3. Start the server: python server.py');
});

req.end();