// Configuration
const API_BASE_URL = CONFIG?.API_BASE_URL || 'http://localhost:8001';

// DOM Elements
const chatContainer = document.getElementById('chatContainer');
const messageInput = document.getElementById('messageInput');
const confidenceModal = document.getElementById('confidenceModal');

// Message data with analysis results
let messages = [];

// Auto-resize textarea
messageInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 200) + 'px';
});

// Send message on Enter (Shift+Enter for new line)
messageInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Send message function
async function sendMessage() {
    const text = messageInput.value.trim();
    if (!text) return;

    // Add user message
    addMessage(text, 'user');
    messageInput.value = '';
    messageInput.style.height = 'auto';

    // Show typing indicator
    showTypingIndicator();

    try {
        // Call FastAPI backend
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                prompt: text
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        hideTypingIndicator();
        
        // Add AI message with analysis data
        addMessage(data.text, 'ai', {
            score: data.score,
            reasoning: data.reasoning,
            status: data.status
        });

    } catch (error) {
        hideTypingIndicator();
        console.error('Error calling API:', error);
        
        // Show error message to user
        addMessage(
            "Sorry, I'm having trouble connecting to the server. Please make sure the backend is running.",
            'ai',
            { score: 0, reasoning: "Connection error. Unable to analyze.", status: "error" }
        );
    }
}

// Add message to chat
function addMessage(text, type, analysisData = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = type === 'user' ? 'HA' : 'HT';

    const content = document.createElement('div');
    content.className = 'message-content';

    const messageText = document.createElement('div');
    messageText.className = 'message-text';
    messageText.textContent = text;

    content.appendChild(messageText);

    if (type === 'ai') {
        // Store analysis data on the element
        if (analysisData) {
            messageDiv.dataset.score = analysisData.score;
            messageDiv.dataset.reasoning = analysisData.reasoning;
            messageDiv.dataset.status = analysisData.status;
        }

        // Add action buttons for AI messages
        const actions = document.createElement('div');
        actions.className = 'message-actions';
        
        const actionButtons = [
            { icon: copyIcon(), tooltip: 'Copy' },
            { icon: likeIcon(), tooltip: 'Like' },
            { icon: dislikeIcon(), tooltip: 'Dislike' },
            { icon: shareIcon(), tooltip: 'Share' },
            { icon: reloadIcon(), tooltip: 'Regenerate' },
            { icon: moreIcon(), tooltip: 'More' }
        ];

        actionButtons.forEach(btn => {
            const button = document.createElement('button');
            button.className = 'action-btn';
            button.innerHTML = btn.icon;
            button.title = btn.tooltip;
            actions.appendChild(button);
        });

        content.appendChild(actions);

        // Add hover event for confidence modal
        messageDiv.addEventListener('mouseenter', (e) => showConfidenceModal(e, messageDiv));
        messageDiv.addEventListener('mouseleave', hideConfidenceModal);
        messageDiv.addEventListener('mousemove', (e) => updateModalPosition(e, messageDiv));
    }

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);

    messages.push({ text, type, analysisData });
    chatContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Typing indicator
let typingIndicatorElement = null;

function showTypingIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'message ai';
    indicator.id = 'typingIndicator';

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = 'HT';

    const content = document.createElement('div');
    content.className = 'message-content';

    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.innerHTML = '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';

    content.appendChild(typingDiv);
    indicator.appendChild(avatar);
    indicator.appendChild(content);

    typingIndicatorElement = indicator;
    chatContainer.appendChild(indicator);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function hideTypingIndicator() {
    if (typingIndicatorElement) {
        typingIndicatorElement.remove();
        typingIndicatorElement = null;
    }
}

// Icon SVGs
function showConfidenceModal(e, messageElement) {
    // Get analysis data from the message element
    const score = messageElement.dataset.score;
    const reasoning = messageElement.dataset.reasoning;
    
    if (!score || !reasoning) {
        // If no data available, don't show modal
        return;
    }

    // Display the actual backend data
    document.getElementById('confidenceScore').textContent = `${Math.round(parseFloat(score) * 100)}%`;
    document.getElementById('consensusValue').textContent = reasoning;

    confidenceModal.classList.add('visible');
    updateModalPosition(e, messageElement);
}

function hideConfidenceModal() {
    confidenceModal.classList.remove('visible');
}

function updateModalPosition(e, messageElement) {
    if (!confidenceModal.classList.contains('visible')) return;

    const rect = messageElement.getBoundingClientRect();
    const modalHeight = confidenceModal.offsetHeight;
    const modalWidth = confidenceModal.offsetWidth;

    // Position above the message
    const top = rect.top - modalHeight - 16;
    const left = rect.left + (rect.width / 2) - (modalWidth / 2);

    confidenceModal.style.top = `${Math.max(10, top)}px`;
    confidenceModal.style.left = `${Math.max(10, Math.min(window.innerWidth - modalWidth - 10, left))}px`;
}

// Icon SVGs
function copyIcon() {
    return `<svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="8" height="10" rx="1" stroke="currentColor" stroke-width="1.5"/>
        <path d="M5 3V2C5 1.5 5.5 1 6 1H13C13.5 1 14 1.5 14 2V11C14 11.5 13.5 12 13 12H12" stroke="currentColor" stroke-width="1.5"/>
    </svg>`;
}

function likeIcon() {
    return `<svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M5 7V14H3C2.5 14 2 13.5 2 13V8C2 7.5 2.5 7 3 7H5ZM5 7L8 2L9 3V6H13C13.5 6 14 6.5 14 7V8.5L12.5 13.5C12.3 14 11.8 14 11.5 14H5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`;
}

function dislikeIcon() {
    return `<svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M11 9V2H13C13.5 2 14 2.5 14 3V8C14 8.5 13.5 9 13 9H11ZM11 9L8 14L7 13V10H3C2.5 10 2 9.5 2 9V7.5L3.5 2.5C3.7 2 4.2 2 4.5 2H11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`;
}

function shareIcon() {
    return `<svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M8 2V10M8 2L5 5M8 2L11 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M3 10V13H13V10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`;
}

function reloadIcon() {
    return `<svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M2 8C2 4.7 4.7 2 8 2C11.3 2 14 4.7 14 8C14 11.3 11.3 14 8 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        <path d="M8 2L6 4L8 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`;
}

function moreIcon() {
    return `<svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="3" cy="8" r="1" fill="currentColor"/>
        <circle cx="8" cy="8" r="1" fill="currentColor"/>
        <circle cx="13" cy="8" r="1" fill="currentColor"/>
    </svg>`;
}