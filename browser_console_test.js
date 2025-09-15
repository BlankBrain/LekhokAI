// Run this in the browser console at http://localhost:3001
(async () => {
    console.log('Testing login from Next.js app...');
    
    const response = await fetch('http://localhost:8000/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
            email: 'testuser@karigorai.com',
            password: 'TestPassword123!'
        })
    });
    
    console.log('Response status:', response.status);
    
    if (response.ok) {
        const data = await response.json();
        console.log('✅ SUCCESS! Data:', data);
        localStorage.setItem('session_token', data.session_token);
    } else {
        const error = await response.json();
        console.log('❌ FAILED! Error:', error);
    }
})();