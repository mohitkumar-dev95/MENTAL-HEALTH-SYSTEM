// Get DOM elements
const chatBox = document.getElementById('chat-box');
const userInput = document.getElementById('user-input');
const sendButton = document.getElementById('send-button');

// Function to add a message to the chat box
function addMessage(message, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
    messageDiv.textContent = message;
    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight; // Auto scroll to bottom
}

// Function to send message to backend
async function sendToBackend(message) {
    try {
        const response = await fetch('http://127.0.0.1:5000/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: message })
        });
        
        const data = await response.json();
        return data.answer;
    } catch (error) {
        console.error('Error:', error);
        return "I'm having trouble connecting to the server. Please make sure the backend is running.";
    }
}

// Function to handle sending messages
async function handleSendMessage() {
    const message = userInput.value.trim();
    if (message) {
        // Add user message to chat
        addMessage(message, true);
        
        // Clear input field
        userInput.value = '';
        
        // Show typing indicator
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message';
        typingDiv.textContent = '...';
        chatBox.appendChild(typingDiv);
        
        // Get response from backend
        const response = await sendToBackend(message);
        
        // Remove typing indicator
        chatBox.removeChild(typingDiv);
        
        // Add bot response
        addMessage(response);
    }
}

// Event listeners
sendButton.addEventListener('click', handleSendMessage);
userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        handleSendMessage();
    }
});

// Add initial bot greeting
window.addEventListener('load', () => {
    // Add a small delay to ensure the header is rendered first
    setTimeout(() => {
        addMessage("Hello! I'm your mental health support chatbot. How can I help you today?");
    }, 100);
}); 