console.log('=== AUTH.JS LOADED ===');

const API_URL = 'http://localhost:8000';

// Tab switching functions
function showLogin() {
    console.log('showLogin() called');
    
    // Hide register form and OTP form completely
    document.getElementById('registerForm').classList.add('hidden');
    document.getElementById('otpForm').classList.add('hidden');
    
    // Show login form
    document.getElementById('loginForm').classList.remove('hidden');
    
    // Update tabs styling
    document.getElementById('loginTab').classList.add('border-blue-500', 'text-blue-600');
    document.getElementById('loginTab').classList.remove('border-gray-200', 'text-gray-500');
    
    document.getElementById('registerTab').classList.remove('border-blue-500', 'text-blue-600');
    document.getElementById('registerTab').classList.add('border-gray-200', 'text-gray-500');
    
    // Reset passwordless mode
    document.getElementById('passwordlessCheckbox').checked = false;
    togglePasswordless();
}

function showRegister() {
    console.log('showRegister() called');
    
    // Hide login form and OTP form completely
    document.getElementById('loginForm').classList.add('hidden');
    document.getElementById('otpForm').classList.add('hidden');
    
    // Show register form
    document.getElementById('registerForm').classList.remove('hidden');
    
    // Update tabs styling
    document.getElementById('registerTab').classList.add('border-blue-500', 'text-blue-600');
    document.getElementById('registerTab').classList.remove('border-gray-200', 'text-gray-500');
    
    document.getElementById('loginTab').classList.remove('border-blue-500', 'text-blue-600');
    document.getElementById('loginTab').classList.add('border-gray-200', 'text-gray-500');
}

// Toggle passwordless login mode
let isPasswordlessMode = false;

function togglePasswordless() {
    const checkbox = document.getElementById('passwordlessCheckbox');
    const passwordField = document.getElementById('passwordField');
    const submitBtn = document.getElementById('loginSubmitBtn');
    const passwordInput = document.getElementById('loginPassword');
    
    if (!checkbox) return;
    
    isPasswordlessMode = checkbox.checked;
    
    if (isPasswordlessMode) {
        // Hide password field
        if (passwordField) {
            passwordField.style.display = 'none';
        }
        if (passwordInput) {
            passwordInput.removeAttribute('required');
        }
        if (submitBtn) {
            submitBtn.textContent = 'Send Login Code';
        }
    } else {
        // Show password field
        if (passwordField) {
            passwordField.style.display = 'block';
        }
        if (passwordInput) {
            passwordInput.setAttribute('required', '');
        }
        if (submitBtn) {
            submitBtn.textContent = 'Sign In';
        }
    }
}

// Show OTP input form (hides login form)
function showOTPForm(email) {
    console.log('Showing OTP form for:', email);
    
    // Hide login and register forms completely
    document.getElementById('loginForm').classList.add('hidden');
    document.getElementById('registerForm').classList.add('hidden');
    
    // Show OTP form
    document.getElementById('otpForm').classList.remove('hidden');
    
    // Update content
    document.getElementById('otpEmailDisplay').textContent = email;
    document.getElementById('otpEmail').value = email;
    
    // Clear input and focus
    const otpInput = document.getElementById('otpInput');
    otpInput.value = '';
    otpInput.focus();
    
    console.log('✅ OTP form displayed. Check your Gmail inbox!');
}

// Hide OTP form and show login form
function hideOTPForm() {
    document.getElementById('otpForm').classList.add('hidden');
    document.getElementById('registerForm').classList.add('hidden');
    document.getElementById('loginForm').classList.remove('hidden');
    
    // Reset to login tab styling
    document.getElementById('loginTab').classList.add('border-blue-500', 'text-blue-600');
    document.getElementById('loginTab').classList.remove('border-gray-200', 'text-gray-500');
    document.getElementById('registerTab').classList.remove('border-blue-500', 'text-blue-600');
    document.getElementById('registerTab').classList.add('border-gray-200', 'text-gray-500');
}

// Back to login from OTP form
function backToLogin() {
    hideOTPForm();
    document.getElementById('passwordlessCheckbox').checked = false;
    togglePasswordless();
}

// Request passwordless login (send OTP to Gmail)
async function requestPasswordlessLogin(email) {
    console.log('Requesting OTP for:', email);
    
    try {
        const response = await fetch(`${API_URL}/auth/passwordless/request`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email: email })
        });
        
        const data = await response.json();
        console.log('Server response:', data);
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to send login code');
        }
        
        // Show success message
        showSuccess(`Login code sent! Check your Gmail inbox and spam folder.`);
        
        // Show OTP input form
        showOTPForm(data.email);
        
        return data;
        
    } catch (error) {
        console.error('Passwordless request error:', error);
        showError(error.message);
        throw error;
    }
}

// Verify OTP and login
async function verifyPasswordlessLogin(email, otp) {
    console.log('Verifying OTP for:', email);
    
    try {
        const response = await fetch(`${API_URL}/auth/passwordless/verify`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                email: email,
                otp: otp 
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Invalid or expired code');
        }
        
        console.log('✅ Login successful!', data);
        
        // Store token and user data
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        
        // Redirect to chat page
        window.location.href = 'chat.html';
        
        return data;
        
    } catch (error) {
        console.error('OTP verification error:', error);
        showError(error.message);
        throw error;
    }
}

// Resend OTP
async function resendOTP() {
    const email = document.getElementById('otpEmail')?.value;
    if (!email) {
        showError('Email not found. Please go back and try again.');
        return;
    }
    
    showSuccess('Resending code... Please wait.');
    
    try {
        await requestPasswordlessLogin(email);
        showSuccess('New code sent! Check your email.');
    } catch (error) {
        showError('Failed to resend code. Please try again.');
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing...');
    
    // Check if already logged in
    const token = localStorage.getItem('token');
    if (token) {
        console.log('User already logged in, redirecting...');
        window.location.href = 'chat.html';
        return;
    }

    // Check for OAuth callback (Google login)
    const urlParams = new URLSearchParams(window.location.search);
    const tokenParam = urlParams.get('token');
    const emailParam = urlParams.get('email');
    const nameParam = urlParams.get('name');
    const errorParam = urlParams.get('error');
    
    if (errorParam) {
        showError('Google login error: ' + errorParam);
        // Clear URL parameters
        window.history.replaceState({}, document.title, window.location.pathname);
    }

    if (tokenParam && emailParam) {
        console.log('Google OAuth callback received');
        
        // Store credentials
        localStorage.setItem('token', tokenParam);
        localStorage.setItem('user', JSON.stringify({
            email: emailParam,
            name: nameParam || emailParam
        }));
        
        // Clear URL parameters
        window.history.replaceState({}, document.title, window.location.pathname);
        
        // Redirect to chat
        window.location.href = 'chat.html';
        return;
    }

    // Handle LOGIN form submission
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const email = document.getElementById('loginEmail')?.value?.trim();
            
            if (!email) {
                showError('Please enter your email');
                return;
            }
            
            if (isPasswordlessMode) {
                // Passwordless login flow - send OTP
                console.log('Starting passwordless login...');
                try {
                    await requestPasswordlessLogin(email);
                } catch (error) {
                    console.error('Passwordless login failed:', error);
                }
            } else {
                // Regular login with password
                const password = document.getElementById('loginPassword')?.value;
                
                if (!password) {
                    showError('Please enter your password');
                    return;
                }
                
                try {
                    const formData = new URLSearchParams();
                    formData.append('email', email);
                    formData.append('password', password);
                    
                    const response = await fetch(`${API_URL}/auth/login`, {
                        method: 'POST',
                        headers: { 
                            'Content-Type': 'application/x-www-form-urlencoded'
                        },
                        body: formData.toString()
                    });
                    
                    if (!response.ok) {
                        const errorData = await response.json();
                        throw new Error(errorData.detail || 'Login failed');
                    }
                    
                    const data = await response.json();
                    console.log('Regular login successful');
                    
                    // Store and redirect
                    localStorage.setItem('token', data.access_token);
                    localStorage.setItem('user', JSON.stringify(data.user));
                    window.location.href = 'chat.html';
                    
                } catch (error) {
                    console.error('Login error:', error);
                    showError(error.message);
                }
            }
        });
    }

    // Handle OTP form submission
    const otpForm = document.getElementById('otpForm');
    if (otpForm) {
        otpForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const email = document.getElementById('otpEmail')?.value;
            const otp = document.getElementById('otpInput')?.value?.trim();
            
            if (!otp || otp.length !== 6) {
                showError('Please enter the 6-digit code');
                return;
            }
            
            try {
                await verifyPasswordlessLogin(email, otp);
            } catch (error) {
                console.error('OTP verification failed:', error);
            }
        });
    }

    // Handle REGISTER form submission
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const name = document.getElementById('regName')?.value?.trim();
            const email = document.getElementById('regEmail')?.value?.trim();
            const password = document.getElementById('regPassword')?.value;
            
            if (!name || !email || !password) {
                showError('Please fill all fields');
                return;
            }
            
            try {
                const response = await fetch(`${API_URL}/auth/register`, {
                    method: 'POST',
                    headers: { 
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        name: name,
                        email: email,
                        password: password
                    })
                });
                
                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.detail || 'Registration failed');
                }
                
                const data = await response.json();
                console.log('Registration successful');
                
                showSuccess('Account created! Please login.');
                showLogin(); // Switch to login tab
                
            } catch (error) {
                console.error('Registration error:', error);
                showError(error.message);
            }
        });
    }
    
    // Initialize - show login by default
    showLogin();
    console.log('Initialization complete');
});

// Helper functions
function showError(message) {
    console.log('Error:', message);
    const errorEl = document.getElementById('errorMessage');
    const successEl = document.getElementById('successMessage');
    if (errorEl) {
        errorEl.textContent = message;
        errorEl.classList.remove('hidden');
    }
    if (successEl) successEl.classList.add('hidden');
}

function showSuccess(message) {
    console.log('Success:', message);
    const errorEl = document.getElementById('errorMessage');
    const successEl = document.getElementById('successMessage');
    if (successEl) {
        successEl.textContent = message;
        successEl.classList.remove('hidden');
    }
    if (errorEl) errorEl.classList.add('hidden');
}

// Google login redirect
function loginWithGoogle() {
    console.log('Redirecting to Google OAuth...');
    window.location.href = `${API_URL}/auth/google/login`;
}