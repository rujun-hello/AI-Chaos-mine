from flask import Flask, jsonify, request, render_template_string
import sys
import os
import threading
import time
from datetime import datetime

# 添加src到sys.path以确保可以找到src模块
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from core.client import AdvancedOllamaClient

app = Flask(__name__)
ollama_client = AdvancedOllamaClient()

# 增强版HTML模板
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Personality Engine - AI助手</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        
        .container {
            width: 100%;
            max-width: 1000px;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            overflow: hidden;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        }
        
        .header {
            background: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 25px 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            font-weight: 700;
        }
        
        .status-bar {
            display: flex;
            justify-content: space-between;
            padding: 15px 30px;
            background: #f8f9fa;
            border-bottom: 1px solid #e9ecef;
        }
        
        .status-item {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .status-indicator {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #dc3545;
        }
        
        .status-indicator.online {
            background: #28a745;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.2); }
            100% { transform: scale(1); }
        }
        
        .chat-container {
            height: 500px;
            overflow-y: auto;
            padding: 20px;
            background: #f8f9fa;
        }
        
        .message {
            margin-bottom: 20px;
            display: flex;
            gap: 15px;
        }
        
        .user-message {
            flex-direction: row-reverse;
        }
        
        .avatar {
            width: 45px;
            height: 45px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 18px;
            flex-shrink: 0;
        }
        
        .user-avatar {
            background: linear-gradient(45deg, #ff6b6b, #ffa500);
            color: white;
        }
        
        .bot-avatar {
            background: linear-gradient(45deg, #4facfe, #00f2fe);
            color: white;
        }
        
        .message-content {
            max-width: 70%;
            padding: 15px 20px;
            border-radius: 18px;
            position: relative;
        }
        
        .user-content {
            background: linear-gradient(to right, #ff6b6b, #ffa500);
            color: white;
            border-bottom-right-radius: 5px;
        }
        
        .bot-content {
            background: white;
            color: #333;
            border: 1px solid #e9ecef;
            border-bottom-left-radius: 5px;
        }
        
        .timestamp {
            font-size: 0.75em;
            opacity: 0.7;
            margin-top: 5px;
        }
        
        .input-area {
            padding: 20px 30px;
            background: white;
            display: flex;
            gap: 15px;
        }
        
        #userInput {
            flex: 1;
            padding: 15px 20px;
            border: 2px solid #e9ecef;
            border-radius: 50px;
            font-size: 16px;
            outline: none;
            transition: all 0.3s ease;
        }
        
        #userInput:focus {
            border-color: #4facfe;
            box-shadow: 0 0 0 3px rgba(79, 172, 254, 0.1);
        }
        
        #sendBtn {
            padding: 15px 30px;
            background: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
            color: white;
            border: none;
            border-radius: 50px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        
        #sendBtn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(79, 172, 254, 0.3);
        }
        
        .mood-indicator {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-left: auto;
            padding: 5px 15px;
            background: #f1f3f5;
            border-radius: 50px;
        }
        
        .mood-icon {
            font-size: 20px;
        }
        
        /* 滚动条样式 */
        ::-webkit-scrollbar {
            width: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #f1f1f1;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #c1c1c1;
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: #a8a8a8;
        }
        
        @media (max-width: 768px) {
            .container {
                border-radius: 15px;
            }
            
            .header h1 {
                font-size: 2em;
            }
            
            .message-content {
                max-width: 85%;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- 标题区域 -->
        <div class="header">
            <h1>&#128104; Personality Engine</h1>
            <p>您的智能AI助手 - 深度推理与个性化交互</p>
        </div>
        
        <!-- 状态栏 -->
        <div class="status-bar">
            <div class="status-item">
                <div class="status-indicator online" id="serverStatus"></div>
                <span id="serverText">系统运行正常</span>
            </div>
            <div class="status-item">
                <span>模型: deepseek-r1:7b</span>
            </div>
            <div class="status-item mood-indicator">
                <span class="mood-icon">&#127775;</span>
                <span id="moodStatus">思考中...</span>
            </div>
        </div>
        
        <!-- 聊天记录 -->
        <div class="chat-container" id="chatContainer">
            <!-- 欢迎消息 -->
            <div class="message">
                <div class="avatar bot-avatar">AI</div>
                <div class="message-content bot-content">
                    <div><strong>深度推理助手</strong> 已上线</div>
                    <div class="timestamp">刚刚</div>
                    <div style="margin-top: 10px;">
                        您好！我是您的AI助手，专注于深度推理和复杂问题解答。请随时向我提问，我会尽力为您提供帮助。
                    </div>
                </div>
            </div>
        </div>
        
        <!-- 输入区域 -->
        <div class="input-area">
            <input type="text" id="userInput" placeholder="输入您的问题..." maxlength="500">
            <button id="sendBtn">发送</button>
        </div>
    </div>

    <script>
        // 全局变量
        let chatHistory = [];
        let serverStatus = true;
        let currentMood = "专注";
        
        // DOM元素
        const chatContainer = document.getElementById('chatContainer');
        const userInput = document.getElementById('userInput');
        const sendBtn = document.getElementById('sendBtn');
        const serverStatusEl = document.getElementById('serverStatus');
        const serverTextEl = document.getElementById('serverText');
        const moodStatusEl = document.getElementById('moodStatus');
        
        // 心情列表
        const moods = [
            { name: "专注", icon: "&#128269;", color: "#4facfe" },
            { name: "友好", icon: "&#127775;", color: "#ffa500" },
            { name: "好奇", icon: "&#128640;", color: "#00c853" },
            { name: "思考", icon: "&#9888;", color: "#aa00ff" },
            { name: "愉快", icon: "&#127807;", color: "#ff4081" }
        ];
        
        // 初始化
        function init() {
            // 设置事件监听器
            sendBtn.addEventListener('click', sendMessage);
            userInput.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') sendMessage();
            });
            
            // 启动状态监控
            monitorServerStatus();
            updateMoodIndicator();
            
            // 自动聚焦输入框
            userInput.focus();
        }
        
        // 发送消息函数
        function sendMessage() {
            const message = userInput.value.trim();
            if (!message) return;
            
            // 添加用户消息到聊天历史
            addMessageToChat(message, 'user');
            userInput.value = '';
            
            // 禁用发送按钮
            sendBtn.disabled = true;
            sendBtn.textContent = '思考中...';
            
            // 更新心情状态
            updateMoodIndicator();
            
            // 发送请求到服务器
            fetch('/api/chat', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({ 
                    message: message,
                    system_message: "你是深度推理助手，擅长逻辑分析和复杂问题解答"
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // 添加AI回复到聊天历史
                    setTimeout(() => {
                        addMessageToChat(data.response, 'bot');
                    }, 500); // 延迟显示AI回复，模拟思考过程
                } else {
                    showError("AI回复生成失败: " + data.error);
                }
            })
            .catch(error => {
                showError("网络错误: " + error.message);
            })
            .finally(() => {
                // 重新启用发送按钮
                sendBtn.disabled = false;
                sendBtn.textContent = '发送';
                userInput.focus();
            });
        }
        
        // 添加消息到聊天窗口
        function addMessageToChat(message, sender) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${sender}-message`;
            
            const avatarClass = sender === 'user' ? 'user-avatar' : 'bot-avatar';
            const avatarText = sender === 'user' ? '你' : 'AI';
            const contentClass = sender === 'user' ? 'user-content' : 'bot-content';
            
            const now = new Date();
            const timestamp = now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
            
            messageDiv.innerHTML = `
                <div class="avatar ${avatarClass}">${avatarText}</div>
                <div class="message-content ${contentClass}">
                    <div>${message}</div>
                    <div class="timestamp">${timestamp}</div>
                </div>
            `;
            
            chatContainer.appendChild(messageDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
            
            // 保存到历史记录
            chatHistory.push({
                sender: sender,
                message: message,
                timestamp: timestamp
            });
        }
        
        // 显示错误信息
        function showError(message) {
            const errorDiv = document.createElement('div');
            errorDiv.className = 'message';
            errorDiv.innerHTML = `
                <div class="avatar bot-avatar">!</div>
                <div class="message-content bot-content" style="background: #ffebee; border-color: #ffcdd2;">
                    <div><strong>错误</strong></div>
                    <div class="timestamp">${new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}</div>
                    <div style="margin-top: 10px; color: #d32f2f;">${message}</div>
                </div>
            `;
            
            chatContainer.appendChild(errorDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
        
        // 监控服务器状态
        function monitorServerStatus() {
            setInterval(() => {
                fetch('/health')
                    .then(response => {
                        if (response.ok) {
                            serverStatus = true;
                            serverStatusEl.className = 'status-indicator online';
                            serverTextEl.textContent = '系统运行正常';
                        } else {
                            throw new Error('Health check failed');
                        }
                    })
                    .catch(() => {
                        serverStatus = false;
                        serverStatusEl.className = 'status-indicator';
                        serverTextEl.textContent = '连接中断';
                    });
            }, 30000); // 每30秒检查一次
        }
        
        // 更新心情指示器
        function updateMoodIndicator() {
            // 根据时间和对话历史选择心情
            const hour = new Date().getHours();
            const randomMood = moods[Math.floor(Math.random() * moods.length)];
            
            currentMood = randomMood.name;
            moodStatusEl.innerHTML = `${randomMood.icon} ${currentMood}`;
            moodStatusEl.style.color = randomMood.color;
        }
        
        // 页面加载完成后初始化
        document.addEventListener('DOMContentLoaded', init);
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/health')
def health_check():
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "ollama_online": ollama_client.is_available,
        "models_loaded": len(ollama_client.list_models()),
        "uptime": time.time() - start_time
    })

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    try:
        data = request.get_json()
        user_msg = data.get('message', '')
        system_msg = data.get('system_message', '')
        
        if not user_msg:
            return jsonify({
                "success": False,
                "error": "消息不能为空"
            }), 400
        
        response = ollama_client.generate_response(user_msg, system_msg)
        
        return jsonify({
            "success": True,
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

# 记录服务启动时间
start_time = time.time()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
