document.addEventListener('DOMContentLoaded', function() {
    const chatContainer = document.getElementById('chatContainer');
    const questionInput = document.getElementById('questionInput');
    const sendButton = document.getElementById('sendButton');
    const loadingIndicator = document.getElementById('loadingIndicator');
    
    let isLoading = false;
    
    function showLoading() {
        isLoading = true;
        loadingIndicator.style.display = 'flex';
        sendButton.disabled = true;
    }
    
    function hideLoading() {
        isLoading = false;
        loadingIndicator.style.display = 'none';
        sendButton.disabled = false;
    }
    
    function addUserMessage(message) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'chat-message user-message';
        messageDiv.innerHTML = `
            <div class="user-avatar">
                <span>👤</span>
            </div>
            <div class="message-content">
                <p class="message-text">${escapeHtml(message)}</p>
            </div>
        `;
        chatContainer.appendChild(messageDiv);
        scrollToBottom();
    }
    
    function addBotMessage(answer, success = true) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'chat-message bot-message';
        
        let messageClass = 'message-text';
        if (!success) {
            messageClass += ' error-message';
        }
        
        messageDiv.innerHTML = `
            <div class="bot-avatar">
                <span>📚</span>
            </div>
            <div class="message-content">
                <p class="${messageClass}">${escapeHtml(answer)}</p>
            </div>
        `;
        chatContainer.appendChild(messageDiv);
        scrollToBottom();
    }
    
    function scrollToBottom() {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
    
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    async function sendQuestion(question) {
        if (isLoading || !question.trim()) {
            return;
        }
        
        showLoading();
        addUserMessage(question);
        
        try {
            const response = await fetch('/api/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: question }),
            });
            
            const data = await response.json();
            
            if (data.success) {
                addBotMessage(data.answer, true);
            } else {
                addBotMessage(data.error || '抱歉，处理您的问题时出现了错误。', false);
            }
        } catch (error) {
            console.error('Error:', error);
            addBotMessage('抱歉，连接服务器时出现了错误。请稍后再试。', false);
        } finally {
            hideLoading();
            questionInput.value = '';
            autoResizeTextarea();
        }
    }
    
    function autoResizeTextarea() {
        questionInput.style.height = 'auto';
        questionInput.style.height = Math.min(questionInput.scrollHeight, 120) + 'px';
    }
    
    sendButton.addEventListener('click', function() {
        const question = questionInput.value.trim();
        if (question) {
            sendQuestion(question);
        }
    });
    
    questionInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            const question = questionInput.value.trim();
            if (question) {
                sendQuestion(question);
            }
        }
    });
    
    questionInput.addEventListener('input', autoResizeTextarea);
    
    const exampleQuestions = document.querySelectorAll('.example-questions li');
    exampleQuestions.forEach(function(question) {
        question.addEventListener('click', function() {
            const text = this.textContent;
            questionInput.value = text;
            autoResizeTextarea();
            questionInput.focus();
        });
    });
    
    async function checkHealth() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            console.log('系统状态:', data);
        } catch (error) {
            console.error('健康检查失败:', error);
        }
    }
    
    checkHealth();
});
