// API配置
const API_BASE_URL = 'http://localhost:8000';

// 工具函数
function showElement(id) {
    document.getElementById(id).style.display = 'block';
}

function hideElement(id) {
    document.getElementById(id).style.display = 'none';
}

// 显示提示消息
function showAlert(message, type = 'info') {
    const alertsContainer = document.getElementById('alerts-container');
    if (!alertsContainer) return;

    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `
        <span>${message}</span>
        <button onclick="this.parentElement.remove()" style="background:none;border:none;cursor:pointer;font-size:18px;margin-left:auto;">&times;</button>
    `;
    alertsContainer.appendChild(alert);

    // 3秒后自动消失
    setTimeout(() => {
        if (alert.parentElement) {
            alert.remove();
        }
    }, 3000);
}

// API请求封装
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '请求失败');
        }

        return await response.json();
    } catch (error) {
        throw error;
    }
}

// 页面导航
function navigateTo(page) {
    window.location.href = page;
}

// ==================== 文档上传功能 ====================

class DocumentUploader {
    constructor() {
        this.fileInput = document.getElementById('file-input');
        this.uploadForm = document.getElementById('upload-form');
        this.fileUploadArea = document.querySelector('.file-upload');
        this.init();
    }

    init() {
        if (!this.fileUploadArea) return;

        // 点击上传区域
        this.fileUploadArea.addEventListener('click', () => {
            this.fileInput.click();
        });

        // 文件选择
        this.fileInput.addEventListener('change', (e) => {
            this.handleFileSelect(e.target.files[0]);
        });

        // 拖拽上传
        this.fileUploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.fileUploadArea.classList.add('dragover');
        });

        this.fileUploadArea.addEventListener('dragleave', () => {
            this.fileUploadArea.classList.remove('dragover');
        });

        this.fileUploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            this.fileUploadArea.classList.remove('dragover');
            const file = e.dataTransfer.files[0];
            this.handleFileSelect(file);
        });

        // 表单提交
        if (this.uploadForm) {
            this.uploadForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.uploadDocument();
            });
        }
    }

    handleFileSelect(file) {
        if (!file) return;

        const fileName = document.getElementById('file-name');
        const fileSize = document.getElementById('file-size');

        fileName.textContent = file.name;
        fileSize.textContent = this.formatFileSize(file.size);

        // 更新文件类型图标
        const icon = this.fileUploadArea.querySelector('.file-upload-icon');
        const ext = file.name.split('.').pop().toLowerCase();
        const icons = {
            'pdf': '📄',
            'doc': '📝',
            'docx': '📝',
            'txt': '📃'
        };
        icon.textContent = icons[ext] || '📄';
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
    }

    async uploadDocument() {
        const file = this.fileInput.files[0];
        const title = document.getElementById('title').value;
        const description = document.getElementById('description').value;
        const submitBtn = document.getElementById('upload-btn');

        if (!file) {
            showAlert('请选择文件', 'error');
            return;
        }

        if (!title) {
            showAlert('请输入文档标题', 'error');
            return;
        }

        // 禁用提交按钮
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="loading"></span> 上传中...';

        try {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('title', title);
            if (description) {
                formData.append('description', description);
            }

            const response = await fetch(`${API_BASE_URL}/api/documents/upload?title=${encodeURIComponent(title)}&description=${encodeURIComponent(description || '')}`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || '上传失败');
            }

            const result = await response.json();
            showAlert('文档上传成功！正在处理中...', 'success');

            // 2秒后跳转到文档列表
            setTimeout(() => {
                navigateTo('index.html');
            }, 2000);

        } catch (error) {
            showAlert(`上传失败: ${error.message}`, 'error');
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '📤 上传文档';
        }
    }
}

// ==================== 文档列表功能 ====================

class DocumentList {
    constructor() {
        this.loadDocuments();
        this.loadStats();
    }

    async loadDocuments() {
        const listContainer = document.getElementById('document-list');
        if (!listContainer) return;

        try {
            const documents = await apiRequest(`${API_BASE_URL}/api/documents/`);
            this.renderDocuments(documents);
        } catch (error) {
            showAlert(`加载文档列表失败: ${error.message}`, 'error');
        }
    }

    renderDocuments(documents) {
        const listContainer = document.getElementById('document-list');

        if (!documents || documents.length === 0) {
            listContainer.innerHTML = '<p style="text-align:center;color:#999;padding:40px;">暂无文档，请先上传文档</p>';
            return;
        }

        listContainer.innerHTML = documents.map(doc => `
            <div class="document-item">
                <div class="document-item-header">
                    <div>
                        <div class="document-title">${doc.title}</div>
                        ${doc.description ? `<div style="color:#666;font-size:14px;margin-top:5px;">${doc.description}</div>` : ''}
                    </div>
                    <div class="document-actions">
                        <button class="btn btn-danger btn-sm" onclick="documentList.deleteDocument(${doc.id})">删除</button>
                    </div>
                </div>
                <div class="document-meta">
                    <span>📄 ${doc.file_name}</span>
                    <span>📊 ${this.formatFileSize(doc.file_size)}</span>
                    <span>📦 ${doc.chunk_count} 个片段</span>
                    <span>🕒 ${new Date(doc.created_at).toLocaleString('zh-CN')}</span>
                    <span class="document-status ${doc.status}">${this.getStatusText(doc.status)}</span>
                </div>
            </div>
        `).join('');
    }

    async deleteDocument(id) {
        if (!confirm('确定要删除这个文档吗？')) return;

        try {
            await apiRequest(`${API_BASE_URL}/api/documents/${id}`, {
                method: 'DELETE'
            });
            showAlert('文档删除成功', 'success');
            this.loadDocuments();
            this.loadStats();
        } catch (error) {
            showAlert(`删除失败: ${error.message}`, 'error');
        }
    }

    async loadStats() {
        const statsElement = document.getElementById('stats');
        if (!statsElement) return;

        try {
            const stats = await apiRequest(`${API_BASE_URL}/api/documents/stats/summary`);
            statsElement.innerHTML = `
                📊 统计: ${stats.total_documents} 个文档 |
                ${stats.ready_documents} 个已就绪 |
                ${stats.total_chunks} 个片段 |
                向量: ${stats.vector_count}
            `;
        } catch (error) {
            console.error('加载统计信息失败:', error);
        }
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
    }

    getStatusText(status) {
        const statusMap = {
            'uploading': '上传中',
            'processing': '处理中',
            'ready': '就绪',
            'error': '错误'
        };
        return statusMap[status] || status;
    }
}

// ==================== 聊天功能 ====================

class Chat {
    constructor() {
        this.messages = [];
        this.input = document.getElementById('chat-input');
        this.sendBtn = document.getElementById('send-btn');
        this.messagesContainer = document.getElementById('chat-messages');
        this.init();
    }

    init() {
        if (!this.sendBtn) return;

        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
    }

    addMessage(role, content, sources = []) {
        const message = { role, content, sources };
        this.messages.push(message);
        this.renderMessage(message);
    }

    renderMessage(message) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${message.role}`;

        const avatar = message.role === 'user' ? '👤' : '🤖';
        const name = message.role === 'user' ? '你' : 'AI助手';

        let sourcesHtml = '';
        if (message.sources && message.sources.length > 0) {
            sourcesHtml = `
                <div class="chat-sources">
                    <div class="chat-sources-title">📚 参考来源</div>
                    ${message.sources.map(source => `
                        <div class="chat-source-item">
                            <strong>${source.title}</strong> (相关度: ${(source.score * 100).toFixed(1)}%)
                        </div>
                    `).join('')}
                </div>
            `;
        }

        messageDiv.innerHTML = `
            <div class="chat-avatar">${avatar}</div>
            <div>
                <div class="chat-bubble">${this.formatMessage(message.content)}</div>
                ${sourcesHtml}
            </div>
        `;

        this.messagesContainer.appendChild(messageDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    formatMessage(content) {
        // 简单的格式化：换行转为<br>
        return content.replace(/\n/g, '<br>');
    }

    async sendMessage() {
        const question = this.input.value.trim();
        if (!question) return;

        // 禁用输入
        this.input.disabled = true;
        this.sendBtn.disabled = true;
        this.sendBtn.innerHTML = '<span class="loading"></span>';

        // 添加用户消息
        this.addMessage('user', question);
        this.input.value = '';

        try {
            const response = await apiRequest(`${API_BASE_URL}/api/chat/ask`, {
                method: 'POST',
                body: JSON.stringify({
                    question: question,
                    history: this.messages.slice(-10), // 只发送最近10条
                    top_k: 3
                })
            });

            // 添加AI回复
            this.addMessage('assistant', response.answer, response.sources);

        } catch (error) {
            this.addMessage('assistant', `抱歉，发生了错误: ${error.message}`);
        } finally {
            // 恢复输入
            this.input.disabled = false;
            this.sendBtn.disabled = false;
            this.sendBtn.innerHTML = '📤 发送';
            this.input.focus();
        }
    }

    clearHistory() {
        this.messages = [];
        this.messagesContainer.innerHTML = '<div style="text-align:center;color:#999;padding:20px;">开始对话吧！</div>';
    }
}

// ==================== 初始化 ====================

let documentUploader, documentList, chat;

document.addEventListener('DOMContentLoaded', () => {
    // 初始化上传功能（如果在上传页面）
    if (document.getElementById('upload-form')) {
        documentUploader = new DocumentUploader();
    }

    // 初始化文档列表（如果在主页）
    if (document.getElementById('document-list')) {
        documentList = new DocumentList();
    }

    // 初始化聊天功能（如果在聊天页面）
    if (document.getElementById('chat-input')) {
        chat = new Chat();
    }
});
