// Authentication Logic

// Check if user is authenticated
async function checkAuth() {
    try {
        const response = await apiFetch(API_ENDPOINTS.checkAuth);
        const data = await response.json();
        
        if (data.authenticated) {
            return data.user;
        }
        return null;
    } catch (error) {
        console.error('Auth check failed:', error);
        return null;
    }
}

// Redirect to diary if already authenticated
async function redirectIfAuthenticated() {
    const user = await checkAuth();
    if (user) {
        window.location.href = 'diary.html';
    }
}

// Redirect to login if not authenticated
async function redirectIfNotAuthenticated() {
    const user = await checkAuth();
    if (!user) {
        window.location.href = 'index.html';
    }
    return user;
}

// Handle login
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const errorDiv = document.getElementById('error-message');
    const submitButton = event.target.querySelector('button[type="submit"]');
    
    // Clear previous errors
    errorDiv.textContent = '';
    errorDiv.style.display = 'none';
    submitButton.disabled = true;
    submitButton.textContent = 'Logging in...';
    
    try {
        const response = await apiFetch(API_ENDPOINTS.login, {
            method: 'POST',
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Login successful
            window.location.href = 'diary.html';
        } else {
            // Login failed
            errorDiv.textContent = data.error || 'Login failed';
            errorDiv.style.display = 'block';
            submitButton.disabled = false;
            submitButton.textContent = 'Login';
        }
    } catch (error) {
        errorDiv.textContent = 'Network error. Please try again.';
        errorDiv.style.display = 'block';
        submitButton.disabled = false;
        submitButton.textContent = 'Login';
    }
}

// Handle registration
async function handleRegister(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value;
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirm-password').value;
    const errorDiv = document.getElementById('error-message');
    const submitButton = event.target.querySelector('button[type="submit"]');
    
    // Clear previous errors
    errorDiv.textContent = '';
    errorDiv.style.display = 'none';
    
    // Validate passwords match
    if (password !== confirmPassword) {
        errorDiv.textContent = 'Passwords do not match';
        errorDiv.style.display = 'block';
        return;
    }
    
    // Validate password length
    if (password.length < 6) {
        errorDiv.textContent = 'Password must be at least 6 characters';
        errorDiv.style.display = 'block';
        return;
    }
    
    submitButton.disabled = true;
    submitButton.textContent = 'Creating account...';
    
    try {
        const response = await apiFetch(API_ENDPOINTS.register, {
            method: 'POST',
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Registration successful
            window.location.href = 'diary.html';
        } else {
            // Registration failed
            errorDiv.textContent = data.error || 'Registration failed';
            errorDiv.style.display = 'block';
            submitButton.disabled = false;
            submitButton.textContent = 'Create Account';
        }
    } catch (error) {
        errorDiv.textContent = 'Network error. Please try again.';
        errorDiv.style.display = 'block';
        submitButton.disabled = false;
        submitButton.textContent = 'Create Account';
    }
}

// Handle logout
async function handleLogout() {
    try {
        await apiFetch(API_ENDPOINTS.logout, {
            method: 'POST'
        });
        window.location.href = 'index.html';
    } catch (error) {
        console.error('Logout failed:', error);
        // Redirect anyway
        window.location.href = 'index.html';
    }
}
