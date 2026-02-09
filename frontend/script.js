// Глобальные переменные
let sessionToken = null;
let currentThreadId = null;
let username = null;

// Проверка сессии при загрузке
window.addEventListener('DOMContentLoaded', checkSession);

// DOM элементы
const loginForm = document.getElementById('loginForm');
const chatContainer = document.getElementById('chatContainer');
const usernameInput = document.getElementById('usernameInput');
const loginBtn = document.getElementById('loginBtn');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const messages = document.getElementById('messages');
const userInfo = document.getElementById('userInfo');
const usernameDisplay = document.getElementById('username');
const uploadBtn = document.getElementById('uploadBtn');
const uploadModal = document.getElementById('uploadModal');
const fileInput = document.getElementById('fileInput');
const uploadFileBtn = document.getElementById('uploadFileBtn');
const uploadStatus = document.getElementById('uploadStatus');
const documentList = document.getElementById('documentList');
const logoutBtn = document.getElementById('logoutBtn');

// API Base URL
const API_BASE = 'http://localhost:8000';

// === Авторизация ===

loginBtn.addEventListener('click', async () => {
    const name = usernameInput.value.trim();

    if (!name) {
        alert('Введите имя');
        return;
    }

    try {
        loginBtn.disabled = true;
        loginBtn.textContent = 'Вход...';

        const response = await fetch(`${API_BASE}/api/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username: name })
        });

        if (!response.ok) {
            throw new Error('Login failed');
        }

        const data = await response.json();

        sessionToken = data.session_token;
        username = data.username;

        // Получаем последний активный тред или создаем новый
        const threadsResponse = await fetch(`${API_BASE}/api/chat/threads`, {
            headers: { 'Authorization': `Bearer ${sessionToken}` }
        });

        if (threadsResponse.ok) {
            const threadsData = await threadsResponse.json();
            if (threadsData.threads && threadsData.threads.length > 0) {
                currentThreadId = threadsData.threads[0]; // Используем самый последний
                console.log(`Resuming latest thread: ${currentThreadId}`);
            } else {
                currentThreadId = generateThreadId();
                console.log(`Starting new thread: ${currentThreadId}`);
            }
        } else {
            // Если произошла ошибка, просто создаем новый тред
            currentThreadId = generateThreadId();
        }

        // Сохраняем в localStorage
        localStorage.setItem('sessionToken', sessionToken);
        localStorage.setItem('username', username);
        localStorage.setItem('currentThreadId', currentThreadId);

        showChat();
        await loadKnowledgeBaseStats();
        await loadHistory(currentThreadId); // Загружаем историю для восстановленного треда

        // Если история пуста, показываем приветствие
        if (messages.children.length === 0) {
            addMessage('assistant', 'Привет! Я ваш AI ассистент. Задайте мне вопрос по загруженным документам или попросите что-то написать.');
        }

    } catch (error) {
        console.error('Login error:', error);
        alert('Ошибка входа. Попробуйте еще раз.');
    } finally {
        loginBtn.disabled = false;
        loginBtn.textContent = 'Войти';
    }
});

// Enter для входа
usernameInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        loginBtn.click();
    }
});

// === Отправка сообщений ===

sendBtn.addEventListener('click', sendMessage);

messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

async function sendMessage() {
    const message = messageInput.value.trim();

    if (!message) return;

    // Добавляем сообщение пользователя
    addMessage('user', message);
    messageInput.value = '';

    // Показываем индикатор печатания
    const typingId = showTypingIndicator();

    try {
        sendBtn.disabled = true;

        const response = await fetch(`${API_BASE}/api/chat/stream`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${sessionToken}`
            },
            body: JSON.stringify({
                message: message,
                thread_id: currentThreadId
            })
        });

        if (!response.ok) {
            throw new Error('Chat request failed');
        }

        // Обрабатываем SSE stream
        await handleSSEStream(response.body);

    } catch (error) {
        console.error('Send message error:', error);
        removeTypingIndicator(typingId);
        addMessage('assistant', 'Извините, произошла ошибка. Попробуйте еще раз.');
    } finally {
        sendBtn.disabled = false;
        removeTypingIndicator(typingId);
    }
}

// === SSE Stream обработка ===

async function handleSSEStream(stream) {
    const reader = stream.getReader();
    const decoder = new TextDecoder();

    let assistantMessage = null;
    let sources = [];

    try {
        while (true) {
            const { done, value } = await reader.read();

            if (done) break;

            const chunk = decoder.decode(value);
            const lines = chunk.split('\n');

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = JSON.parse(line.slice(6));

                    if (data.type === 'token') {
                        // Создаем сообщение если еще нет
                        if (!assistantMessage) {
                            assistantMessage = createAssistantMessage();
                        }
                        // Добавляем токен
                        appendToken(assistantMessage, data.content);
                    } else if (data.type === 'sources') {
                        sources = data.sources;
                    } else if (data.type === 'done') {
                        // Добавляем источники если есть
                        if (sources.length > 0 && assistantMessage) {
                            addSources(assistantMessage, sources);
                        }
                    } else if (data.type === 'error') {
                        console.error('Stream error:', data.content);
                    }
                }
            }
        }
    } catch (error) {
        console.error('Stream processing error:', error);
    }
}

// === Загрузка документов ===

uploadBtn.addEventListener('click', () => {
    uploadModal.style.display = 'flex';
    uploadStatus.textContent = '';
    uploadStatus.className = '';
});

document.querySelector('.close').addEventListener('click', () => {
    uploadModal.style.display = 'none';
});

uploadFileBtn.addEventListener('click', async () => {
    const file = fileInput.files[0];

    if (!file) {
        alert('Выберите файл');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    try {
        uploadFileBtn.disabled = true;
        uploadFileBtn.textContent = 'Загрузка...';
        uploadStatus.textContent = 'Загрузка и обработка документа...';
        uploadStatus.className = '';

        const response = await fetch(`${API_BASE}/api/knowledge/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${sessionToken}`
            },
            body: formData
        });

        if (!response.ok) {
            throw new Error('Upload failed');
        }

        const data = await response.json();

        uploadStatus.textContent = `✅ ${data.message}`;
        uploadStatus.className = 'success';

        fileInput.value = '';
        await loadKnowledgeBaseStats();

        setTimeout(() => {
            uploadModal.style.display = 'none';
        }, 2000);

    } catch (error) {
        console.error('Upload error:', error);
        uploadStatus.textContent = '❌ Ошибка загрузки. Попробуйте еще раз.';
        uploadStatus.className = 'error';
    } finally {
        uploadFileBtn.disabled = false;
        uploadFileBtn.textContent = 'Загрузить';
    }
});

// === Утилиты для сообщений ===

function addMessage(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;

    messageDiv.appendChild(contentDiv);
    messages.appendChild(messageDiv);

    scrollToBottom();
}

function createAssistantMessage() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = '';

    messageDiv.appendChild(contentDiv);
    messages.appendChild(messageDiv);

    scrollToBottom();

    return messageDiv;
}

function appendToken(messageDiv, token) {
    const contentDiv = messageDiv.querySelector('.message-content');
    contentDiv.textContent += token;
    scrollToBottom();
}

function addSources(messageDiv, sources) {
    const sourcesDiv = document.createElement('div');
    sourcesDiv.className = 'message-sources';

    const sourcesList = sources.map((s, i) =>
        `📄 ${s.source}${s.page ? `, стр. ${s.page}` : ''}`
    ).join(' • ');

    sourcesDiv.textContent = `Источники: ${sourcesList}`;
    messageDiv.appendChild(sourcesDiv);
}

function showTypingIndicator() {
    const id = 'typing-' + Date.now();
    const typingDiv = document.createElement('div');
    typingDiv.id = id;
    typingDiv.className = 'message assistant';

    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.innerHTML = '<span></span><span></span><span></span>';

    typingDiv.appendChild(indicator);
    messages.appendChild(typingDiv);

    scrollToBottom();

    return id;
}

function removeTypingIndicator(id) {
    const element = document.getElementById(id);
    if (element) {
        element.remove();
    }
}

function scrollToBottom() {
    messages.scrollTop = messages.scrollHeight;
}

function generateThreadId() {
    return 'thread-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);
}

function showChat() {
    loginForm.style.display = 'none';
    chatContainer.style.display = 'flex';
    userInfo.style.display = 'flex';
    usernameDisplay.textContent = `👤 ${username}`;
}

async function checkSession() {
    const savedToken = localStorage.getItem('sessionToken');
    const savedUsername = localStorage.getItem('username');
    const savedThreadId = localStorage.getItem('currentThreadId');

    if (savedToken && savedUsername && savedThreadId) {
        sessionToken = savedToken;
        username = savedUsername;
        currentThreadId = savedThreadId;

        showChat();
        await loadHistory(currentThreadId);
        await loadKnowledgeBaseStats();
    }
}

async function loadKnowledgeBaseStats() {
    try {
        const response = await fetch(`${API_BASE}/api/knowledge/stats`, {
            headers: {
                'Authorization': `Bearer ${sessionToken}`
            }
        });

        if (!response.ok) return;

        const data = await response.json();
        renderDocumentList(data.documents);
    } catch (error) {
        console.error('KB stats load error:', error);
    }
}

function renderDocumentList(documents) {
    if (!documentList) return;

    if (!documents || documents.length === 0) {
        documentList.innerHTML = '<p class="empty-kb">Загруженных документов нет</p>';
        return;
    }

    documentList.innerHTML = documents.map(doc => `
        <div class="doc-item">
            <span class="doc-name" title="${doc.source}">${doc.source}</span>
            <span class="doc-chunks">${doc.chunks_count} ч.</span>
        </div>
    `).join('');
}

async function loadHistory(threadId) {
    try {
        const response = await fetch(`${API_BASE}/api/chat/history?thread_id=${threadId}`, {
            headers: {
                'Authorization': `Bearer ${sessionToken}`
            }
        });

        if (!response.ok) return;

        const data = await response.json();

        if (data.messages && data.messages.length > 0) {
            messages.innerHTML = ''; // Очищаем приветствие
            data.messages.forEach(msg => {
                addMessage(msg.role, msg.content);
            });
        }
    } catch (error) {
        console.error('History load error:', error);
    }
}

// Выход
logoutBtn.addEventListener('click', () => {
    if (confirm('Выйти из аккаунта? Текущая сессия будет завершена.')) {
        localStorage.clear();
        location.reload();
    }
});
