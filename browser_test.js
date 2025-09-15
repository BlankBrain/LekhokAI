// Test authentication from browser console
// Copy and paste this into the browser console at http://localhost:3001

async function testAuthentication() {
    console.log('Testing authentication from browser...');
    
    const API_BASE = 'http://localhost:8000';
    
    try {
        // Test login
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include',
            body: JSON.stringify({
                email: 'testuser@karigorai.com',
                password: 'TestPassword123\!'
            })
        });
        
        const data = await response.json();
        
        console.log('Login Response:', {
            status: response.status,
            ok: response.ok,
            data: data
        });
        
        if (response.ok && data.session_token) {
            // Store token like the React app does
            localStorage.setItem('session_token', data.session_token);
            console.log('✅ Login successful\! Token stored.');
            
            // Test profile fetch
            const profileResponse = await fetch(`${API_BASE}/auth/profile`, {
                method: 'GET',
                headers: {
                    'Authorization': `Bearer ${data.session_token}`,
                    'Content-Type': 'application/json',
                },
                credentials: 'include'
            });
            
            const profileData = await profileResponse.json();
            console.log('Profile Response:', {
                status: profileResponse.status,
                data: profileData
            });
        } else {
            console.error('❌ Login failed:', data);
        }
    } catch (error) {
        console.error('❌ Error during authentication:', error);
    }
}

testAuthentication();
