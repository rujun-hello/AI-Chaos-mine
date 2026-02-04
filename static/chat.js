class ChatInterface {
    constructor() {
        this.socket = null;
        this.sessionId = this.generateSessionId();
        this.startTime = new Date();
        this.initElements();
        this.bindEvents();
        this.startConnectionTimer();
        this.addWelcomeMessage();
    }

    initElements() {
        this.chatContainer = document.getElementById('chat-messages');
        this.userInput = document.getElementById('user-input');
        this.sendBtn = document.getElementById('send-btn');
        this.typingIndicator = document.getElementById('typing-indicator');
        this.connectionTime = document.getElementById('connection-time');
    }

    bindEvents() {
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });
    }

    generateSessionId() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
            const r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }

    startConnectionTimer() {
        setInterval(() => {
            const elapsed = Date.now() - this.startTime;
            const minutes = Math.floor(elapsed / 60000);
            const seconds = Math.floor((elapsed % 60000) / 1000);
            this.connectionTime.textContent = 
                `运行时间: ${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }, 1000);
    }

    addWelcomeMessage() {
        this.addMessage(
            "您好！我是您的本地AI助手，基于deepseek-r1:7b模型构建。我可以理解中文并进行自然对话，同时具备个性化的交流风格。",
            "ai"
        );
    }

    showTypingIndicator() {
        this.typingIndicator.style.display = 'block';
        this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
    }

    hideTypingIndicator() {
        this.typingIndicator.style.display = 'none';
    }

    async sendMessage() {
        const message = this.userInput.value.trim();
        if (!message) return;

        this.addMessage(message, "user");
        this.userInput.value = '';
        this.showTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    message: message,
                    session_id: this.sessionId
                })
            });

            const data = await response.json();
            this.hideTypingIndicator();

            if (data.success) {
                this.addMessage(data.response, "ai");
            } else {
                this.addMessage(`抱歉，出现错误: ${data.error}`, "ai");
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage("网络连接出现问题，请稍后再试", "ai");
            console.error("Chat error:", error);
        }
    }

    addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        messageDiv.textContent = text;
        this.chatContainer.appendChild(messageDiv);
        this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
    }
}

// 初始化聊天界面
document.addEventListener('DOMContentLoaded', () => {
    new ChatInterface();
});
