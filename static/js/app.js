document.addEventListener('DOMContentLoaded', function() {
    const chatContainer = document.getElementById('chatContainer');
    const questionInput = document.getElementById('questionInput');
    const sendButton = document.getElementById('sendButton');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const graphModal = document.getElementById('graphModal');
    const graphModalTitle = document.getElementById('graphModalTitle');
    const graphModalClose = document.getElementById('graphModalClose');
    const graphNetwork = document.getElementById('graphNetwork');
    
    let isLoading = false;
    let currentGraphData = null;
    let network = null;
    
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
    
    function addBotMessage(answer, success = true, data = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'chat-message bot-message';
        
        let messageClass = 'message-text';
        if (!success) {
            messageClass += ' error-message';
        }
        
        let extraContent = '';
        if (data && data.graph_data && data.graph_data.nodes && data.graph_data.nodes.length > 0) {
            extraContent = `
                <div class="graph-button-container">
                    <button class="show-graph-btn" onclick="window.showGraphVisualization('${data.type || '关系图谱'}')">
                        📊 查看关系图谱
                    </button>
                </div>
            `;
            currentGraphData = data.graph_data;
        }
        
        messageDiv.innerHTML = `
            <div class="bot-avatar">
                <span>📚</span>
            </div>
            <div class="message-content">
                <p class="${messageClass}">${escapeHtml(answer).replace(/\n/g, '<br>')}</p>
                ${extraContent}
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
    
    window.showGraphVisualization = function(title) {
        if (!currentGraphData) {
            return;
        }
        
        graphModalTitle.textContent = title;
        graphModal.style.display = 'flex';
        
        setTimeout(() => {
            renderGraph(currentGraphData);
        }, 100);
    };
    
    function renderGraph(graphData) {
        if (!graphData || !graphData.nodes || graphData.nodes.length === 0) {
            return;
        }
        
        const nodes = new vis.DataSet(graphData.nodes.map(node => ({
            id: node.id,
            label: node.label,
            group: node.group,
            title: node.title,
            font: { size: 14, color: '#333' }
        })));
        
        const edges = new vis.DataSet(graphData.edges.map(edge => ({
            id: edge.id,
            from: edge.from,
            to: edge.to,
            label: edge.label,
            title: edge.title,
            font: { size: 12, color: '#666' },
            arrows: { to: { enabled: true, scaleFactor: 0.5 } },
            color: { color: '#848484', highlight: '#8b4513' }
        })));
        
        const container = document.getElementById('graphNetwork');
        const data = { nodes: nodes, edges: edges };
        
        const options = {
            nodes: {
                shape: 'dot',
                size: 25,
                borderWidth: 2,
                borderWidthSelected: 3,
                shadow: true,
                color: {
                    border: '#8b4513',
                    background: '#f5f0e6',
                    highlight: { border: '#a0522d', background: '#fff' },
                    hover: { border: '#a0522d', background: '#fff' }
                }
            },
            groups: {
                Person: { color: { background: '#e8f4fd', border: '#4a90d9' } },
                Battle: { color: { background: '#ffe8e8', border: '#d94a4a' } },
                Place: { color: { background: '#e8ffe8', border: '#4ad94a' } },
                Event: { color: { background: '#fff8e8', border: '#d9a04a' } }
            },
            edges: {
                smooth: { type: 'continuous' },
                length: 150
            },
            physics: {
                enabled: true,
                barnesHut: {
                    gravitationalConstant: -3000,
                    centralGravity: 0.3,
                    springLength: 150,
                    springConstant: 0.04
                },
                stabilization: { iterations: 100 }
            },
            interaction: {
                hover: true,
                hoverConnectedEdges: true,
                selectable: true,
                selectConnectedEdges: true,
                tooltipDelay: 200
            }
        };
        
        if (network) {
            network.destroy();
        }
        
        network = new vis.Network(container, data, options);
        
        network.on('click', function(params) {
            if (params.nodes.length > 0) {
                const nodeId = params.nodes[0];
                const node = nodes.get(nodeId);
                if (node && node.title) {
                    console.log('节点点击:', node.title);
                }
            }
        });
    }
    
    graphModalClose.addEventListener('click', function() {
        graphModal.style.display = 'none';
        if (network) {
            network.destroy();
            network = null;
        }
    });
    
    graphModal.addEventListener('click', function(e) {
        if (e.target === graphModal) {
            graphModal.style.display = 'none';
            if (network) {
                network.destroy();
                network = null;
            }
        }
    });
    
    async function sendQuestion(question) {
        if (isLoading || !question.trim()) {
            return;
        }
        
        showLoading();
        addUserMessage(question);
        currentGraphData = null;
        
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
                addBotMessage(data.answer, true, data.data);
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
