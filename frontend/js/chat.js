console.log('=== CHAT.JS LOADED ===');

document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded in chat.js');
    
    // Check authentication
    const token = localStorage.getItem('token');
    console.log('Token in chat.js:', token);
    
    if (!token) {
        console.log('No token, redirecting to login...');
        window.location.href = 'index.html';
        return;
    }

    console.log('User is logged in!');
    
    // Load user info
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    console.log('User data:', user);
    
    const userEmailEl = document.getElementById('userEmail');
    if (userEmailEl) {
        userEmailEl.textContent = user.email || 'User';
    }

    // Chat state
    let currentDomain = 'artificial_intelligence';
    let isLoading = false;

    // DOM Elements
    const messagesEl = document.getElementById('messages');
    const chatForm = document.getElementById('chatForm');
    const messageInput = document.getElementById('messageInput');
    const domainSelect = document.getElementById('domainSelect');
    const loadingIcon = document.getElementById('loadingIcon');

    console.log('Elements found:', {
        messages: !!messagesEl,
        form: !!chatForm,
        input: !!messageInput,
        domain: !!domainSelect
    });

    // Handle domain change
    if (domainSelect) {
        domainSelect.addEventListener('change', (e) => {
            currentDomain = e.target.value;
            console.log('Domain changed to:', currentDomain);
            
            // Clear messages when domain changes
            if (messagesEl) {
                messagesEl.innerHTML = `
                    <div class="text-center text-gray-500 py-8">
                        <p class="text-lg">🔄 Switched to ${e.target.options[e.target.selectedIndex].text}</p>
                        <p class="text-sm mt-2">Ask me anything about this domain!</p>
                    </div>
                `;
            }
        });
    }

    // Handle message submit
    if (chatForm) {
        chatForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            console.log('Message submitted');
            
            const message = messageInput.value.trim();
            if (!message || isLoading) return;
            
            // Add user message to UI
            addMessage('user', message);
            messageInput.value = '';
            
            // Show loading
            setLoading(true);
            
            try {
                console.log('Sending to API:', message, currentDomain);
                
                // REAL API CALL
                const response = await chatApi.sendMessage(message, currentDomain);
                console.log('API Response:', response);
                
                // Add bot response
                addMessage('assistant', response.response, {
                    confidence: response.confidence,
                    isValid: response.is_domain_valid,
                    method: response.method
                });
                
            } catch (error) {
                console.error('Chat error:', error);
                addMessage('assistant', '❌ Sorry, I encountered an error. Please make sure the backend is running on http://localhost:8000', {
                    isError: true
                });
            } finally {
                setLoading(false);
            }
        });
    }

    // Add message to chat
    function addMessage(role, content, metadata = {}) {
        if (!messagesEl) return;
        
        const div = document.createElement('div');
        div.className = `flex ${role === 'user' ? 'justify-end' : 'justify-start'} message-enter mb-4`;
        
        const isUser = role === 'user';
        
        let metaHtml = '';
        if (!isUser && metadata.confidence !== undefined) {
            const confidenceClass = metadata.confidence >= 0.8 ? 'confidence-high' : 
                                   metadata.confidence >= 0.5 ? 'confidence-medium' : 'confidence-low';
            const confidenceIcon = metadata.confidence >= 0.8 ? '🟢' : 
                                  metadata.confidence >= 0.5 ? '🟡' : '🔴';
            
            metaHtml = `
                <div class="text-xs mt-1 ${confidenceClass} flex items-center gap-1">
                    <span>${confidenceIcon}</span>
                    <span>${(metadata.confidence * 100).toFixed(0)}% confidence</span>
                    ${!metadata.isValid ? '<span class="text-red-500 ml-2">(Out of domain)</span>' : ''}
                </div>
            `;
        }
        
        div.innerHTML = `
            <div class="max-w-3xl ${isUser ? 'bg-blue-600 text-white' : metadata.isError ? 'bg-red-100 text-red-700 border border-red-300' : 'bg-gray-100 text-gray-800 border border-gray-200'} 
                        rounded-lg px-4 py-3 ${isUser ? 'rounded-br-none' : 'rounded-bl-none'} shadow-sm">
                <p class="whitespace-pre-wrap text-sm leading-relaxed">${escapeHtml(content)}</p>
                ${metaHtml}
            </div>
        `;
        
        messagesEl.appendChild(div);
        messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    // Set loading state
    function setLoading(loading) {
        isLoading = loading;
        if (loadingIcon) {
            loadingIcon.classList.toggle('hidden', !loading);
        }
        if (messageInput) {
            messageInput.disabled = loading;
        }
    }

    // Escape HTML to prevent XSS
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
});