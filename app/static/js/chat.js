/**
 * Medical Centre AI Agent - Chat JavaScript
 * 
 * Handles WebSocket communication for the rule-based chat flow.
 * Collects patient information and displays booking confirmation.
 */

// ============================================================================
// State
// ============================================================================

let websocket = null;
let sessionId = null;
let isConnected = false;
let isChatOpen = false;
let chatCompleted = false;

// ============================================================================
// Session Management
// ============================================================================

function generateSessionId() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
        const r = Math.random() * 16 | 0;
        const v = c === 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

function getSessionId() {
    if (!sessionId) {
        sessionId = sessionStorage.getItem('chat_session_id');
        if (!sessionId) {
            sessionId = generateSessionId();
            sessionStorage.setItem('chat_session_id', sessionId);
        }
    }
    return sessionId;
}

function resetSession() {
    sessionId = generateSessionId();
    sessionStorage.setItem('chat_session_id', sessionId);
    chatCompleted = false;
}

// ============================================================================
// WebSocket Connection
// ============================================================================

function connectWebSocket() {
    if (websocket && websocket.readyState === WebSocket.OPEN) {
        return;
    }

    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${window.location.host}/ws/chat/${getSessionId()}`;

    updateConnectionStatus('Connecting...');
    websocket = new WebSocket(wsUrl);

    websocket.onopen = () => {
        isConnected = true;
        updateConnectionStatus('Online');
        enableChatInput();
    };

    websocket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        handleMessage(data);
    };

    websocket.onclose = () => {
        isConnected = false;
        updateConnectionStatus('Disconnected');
        disableChatInput();
    };

    websocket.onerror = () => {
        updateConnectionStatus('Error');
    };
}

// ============================================================================
// Message Handling
// ============================================================================

function handleMessage(data) {
    hideTypingIndicator();

    switch (data.type) {
        case 'message':
            addMessage(data.content, 'assistant');
            break;

        case 'status':
            // Processing state
            if (data.stage === 'processing') {
                addMessage(data.content, 'assistant', 'processing');
                showTypingIndicator();
                disableChatInput();
            }
            break;

        case 'booking':
            // Final booking result
            chatCompleted = true;
            hideTypingIndicator();

            if (data.booking && data.booking.success) {
                addMessage(data.content, 'assistant', 'success');
            } else {
                addMessage(data.content, 'assistant', 'info');
            }

            disableChatInput();
            showRestartButton();
            break;

        case 'error':
            addMessage(data.content, 'assistant', 'error');
            break;
    }
}

// ============================================================================
// UI Functions
// ============================================================================

function toggleChat() {
    const chatWindow = document.getElementById('chat-window');
    const toggleIcon = document.getElementById('chat-toggle-icon');

    isChatOpen = !isChatOpen;

    if (isChatOpen) {
        chatWindow.classList.add('open');
        toggleIcon.textContent = '✕';

        if (!websocket || websocket.readyState !== WebSocket.OPEN) {
            connectWebSocket();
        }

        setTimeout(() => {
            document.getElementById('chat-input').focus();
        }, 300);
    } else {
        chatWindow.classList.remove('open');
        toggleIcon.textContent = '💬';
    }
}

function openChat() {
    if (!isChatOpen) {
        toggleChat();
    }
}

function updateConnectionStatus(status) {
    const statusElement = document.getElementById('chat-status');
    if (statusElement) {
        statusElement.textContent = status;
    }
}

function enableChatInput() {
    const input = document.getElementById('chat-input');
    const button = document.getElementById('chat-send');

    if (input && button && !chatCompleted) {
        input.disabled = false;
        button.disabled = false;
        input.placeholder = 'Type your message...';
    }
}

function disableChatInput() {
    const input = document.getElementById('chat-input');
    const button = document.getElementById('chat-send');

    if (input && button) {
        input.disabled = true;
        button.disabled = true;
        input.placeholder = chatCompleted ? 'Conversation complete' : 'Please wait...';
    }
}

function addMessage(content, sender, style = null) {
    const messagesContainer = document.getElementById('chat-messages');

    const messageDiv = document.createElement('div');
    messageDiv.className = `message message-${sender}`;

    if (style) {
        messageDiv.classList.add(`message-${style}`);
    }

    // Convert markdown-like formatting to HTML
    let formattedContent = content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');

    messageDiv.innerHTML = formattedContent;
    messagesContainer.appendChild(messageDiv);

    scrollToBottom();
}

function scrollToBottom() {
    const messagesContainer = document.getElementById('chat-messages');
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function showTypingIndicator() {
    document.getElementById('chat-typing').style.display = 'flex';
    scrollToBottom();
}

function hideTypingIndicator() {
    document.getElementById('chat-typing').style.display = 'none';
}

function showRestartButton() {
    const messagesContainer = document.getElementById('chat-messages');

    const restartDiv = document.createElement('div');
    restartDiv.className = 'chat-restart';
    restartDiv.innerHTML = `
        <button onclick="restartChat()" class="btn-restart">
            Start New Booking
        </button>
    `;
    messagesContainer.appendChild(restartDiv);
    scrollToBottom();
}

function restartChat() {
    // Clear messages
    const messagesContainer = document.getElementById('chat-messages');
    messagesContainer.innerHTML = '';

    // Reset session and reconnect
    resetSession();

    if (websocket) {
        websocket.close();
    }

    connectWebSocket();
}

// ============================================================================
// Message Sending
// ============================================================================

function sendMessage(event) {
    event.preventDefault();

    const input = document.getElementById('chat-input');
    const message = input.value.trim();

    if (!message || !isConnected || chatCompleted) {
        return;
    }

    addMessage(message, 'user');

    websocket.send(JSON.stringify({ message: message }));

    input.value = '';
    input.focus();
}

// ============================================================================
// Department Loading
// ============================================================================

async function loadDepartments() {
    const container = document.getElementById('departments-container');

    try {
        const response = await fetch('/departments');
        const data = await response.json();

        container.innerHTML = '';

        const iconMap = {
            'stethoscope': '🩺',
            'heart': '❤️',
            'skin': '✨',
            'child': '👶',
            'bone': '🦴',
            'brain': '🧠'
        };

        data.departments.forEach(dept => {
            const card = document.createElement('div');
            card.className = 'department-card';
            card.innerHTML = `
                <div class="department-header">
                    <div class="department-icon">${iconMap[dept.icon] || '🏥'}</div>
                    <h3>${dept.name}</h3>
                </div>
                <p>${dept.description}</p>
            `;
            container.appendChild(card);
        });

    } catch (error) {
        container.innerHTML = '<p>Unable to load departments.</p>';
    }
}

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    loadDepartments();

    const form = document.getElementById('chat-form');
    if (form) {
        form.addEventListener('submit', sendMessage);
    }
});
