const chatBox = document.getElementById('chatBox');
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');

function addMessage(content, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'message-user' : 'message-agent'}`;

    const label = document.createElement('div');
    label.className = 'message-label';
    label.textContent = isUser ? 'You' : '🤖 Agent';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    if (content.includes('\n') && !isUser) {
        const pre = document.createElement('pre');
        pre.textContent = content;
        contentDiv.appendChild(pre);
    } else {
        contentDiv.textContent = content;
    }

    messageDiv.appendChild(label);
    messageDiv.appendChild(contentDiv);
    chatBox.appendChild(messageDiv);

    chatBox.scrollTop = chatBox.scrollHeight;
}

function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.textContent = `❌ Error: ${message}`;
    chatBox.appendChild(errorDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function setLoading(loading) {
    sendBtn.disabled = loading;
    if (loading) {
        sendBtn.innerHTML = '<span class="loading"></span>';
    } else {
        sendBtn.innerHTML = '<span>Send</span>';
    }
}

async function sendMessage(message) {
    if (!message.trim()) return;

    const welcomeMsg = chatBox.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }

    addMessage(message, true);
    userInput.value = '';
    setLoading(true);

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();

        if (data.status === 'success') {
            addMessage(data.response);
        } else {
            showError(data.error || 'Unknown error occurred');
        }
    } catch (error) {
        showError('Failed to connect to server. Make sure GPT-2 server is running.');
        console.error('Error:', error);
    } finally {
        setLoading(false);
    }
}

async function clearHistory() {
    if (!confirm('Are you sure you want to clear the conversation history?')) {
        return;
    }

    try {
        const response = await fetch('/api/clear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const data = await response.json();

        if (data.status === 'success') {
            chatBox.innerHTML = `
                <div class="welcome-message">
                    <h3>👋 Welcome to Local AI Agent!</h3>
                    <p>Try one of the example commands on the left, or type your own query below.</p>
                </div>
            `;
        } else {
            showError(data.error || 'Failed to clear history');
        }
    } catch (error) {
        showError('Failed to clear history');
        console.error('Error:', error);
    }
}

function sendExample(text) {
    userInput.value = text;
    userInput.focus();
    sendMessage(text);
}

sendBtn.addEventListener('click', () => {
    sendMessage(userInput.value);
});

clearBtn.addEventListener('click', clearHistory);

userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage(userInput.value);
    }
});

window.sendExample = sendExample;