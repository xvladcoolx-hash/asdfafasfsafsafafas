const API_BASE = '/api';

// State
let currentSession = null;
let templates = [];
let sessions = [];
let authToken = localStorage.getItem('auth_token');

// Check Auth
if (!authToken) {
    document.getElementById('login-overlay').style.display = 'flex';
} else {
    document.getElementById('login-overlay').style.display = 'none';
}

document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const password = document.getElementById('login-password').value;
    try {
        const res = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ password })
        });
        if (!res.ok) throw new Error('Invalid password');
        const data = await res.json();
        authToken = data.token;
        localStorage.setItem('auth_token', authToken);
        document.getElementById('login-overlay').style.display = 'none';
        loadSessions();
        loadTemplates();
        connectLogs();
    } catch (err) {
        alert('Ошибка входа: ' + err.message);
    }
});

// DOM Elements
const sections = document.querySelectorAll('.section');
const navBtns = document.querySelectorAll('.nav-btn');
const logContainer = document.getElementById('log-container');

// Navigation
navBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const target = btn.dataset.target;

        // Update UI
        navBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        sections.forEach(s => s.classList.remove('active'));
        document.getElementById(target).classList.add('active');

        // Refresh data based on section
        if (target === 'sessions') loadSessions();
        if (target === 'templates') loadTemplates();
        if (target === 'settings') loadSettings();
    });
});

// --- API Helpers ---
async function apiCall(endpoint, method = 'GET', body = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authToken}`
        }
    };
    if (body) options.body = JSON.stringify(body);

    try {
        const res = await fetch(`${API_BASE}${endpoint}`, options);
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'API Error');
        return data;
    } catch (err) {
        if (err.message.includes('401') || err.message.includes('Unauthorized')) {
            localStorage.removeItem('auth_token');
            document.getElementById('login-overlay').style.display = 'flex';
        }
        showNotification(err.message, 'error');
        throw err;
    }
}

function showNotification(msg, type = 'success') {
    // Simple alert for now, could be a toast
    // alert(`${type.toUpperCase()}: ${msg}`);
    const toast = document.createElement('div');
    toast.className = `card status-badge ${type}`;
    toast.style.position = 'fixed';
    toast.style.bottom = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '1000';
    toast.textContent = msg;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// --- Sessions ---
async function loadSessions() {
    const data = await apiCall('/sessions');
    sessions = data.sessions;
    const list = document.getElementById('session-list');
    const select = document.getElementById('spam-session-select');
    const parserSelect = document.getElementById('parser-session-select');

    list.innerHTML = '';
    select.innerHTML = '<option value="">Выберите сессию</option>';
    parserSelect.innerHTML = '<option value="">Выберите сессию</option>';

    sessions.forEach(s => {
        // List Item
        const div = document.createElement('div');
        div.className = 'list-item';

        const nameSpan = document.createElement('span');
        nameSpan.textContent = s;

        const statusSpan = document.createElement('span');
        statusSpan.className = 'status-badge success';
        statusSpan.textContent = 'Active';

        div.appendChild(nameSpan);
        div.appendChild(statusSpan);
        list.appendChild(div);

        // Options
        const opt = document.createElement('option');
        opt.value = s;
        opt.textContent = s;
        select.appendChild(opt.cloneNode(true));
        parserSelect.appendChild(opt);
    });
}

document.getElementById('add-session-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('session-name').value;
    const phone = document.getElementById('session-phone').value;

    try {
        await apiCall('/sessions/request_code', 'POST', { session_name: name, phone });

        const code = prompt('Введите код из Telegram:');
        if (!code) return;

        let password = null;
        // Simple heuristic: if code looks like password? No, just ask if needed.
        // For now, let's assume if it fails we might need password.
        // Or just ask user if they have 2FA.

        await apiCall('/sessions/verify', 'POST', { session_name: name, code, password });
        showNotification('Сессия добавлена!');
        loadSessions();
        e.target.reset();
    } catch (err) {
        if (err.message.includes('password')) {
            const password = prompt('Требуется облачный пароль (2FA):');
            if (password) {
                await apiCall('/sessions/verify', 'POST', { session_name: name, code, password });
                showNotification('Сессия добавлена!');
                loadSessions();
            }
        }
    }
});

// --- Templates ---
async function loadTemplates() {
    const data = await apiCall('/templates');
    const list = document.getElementById('template-list');
    const select = document.getElementById('spam-template-select');

    list.innerHTML = '';
    select.innerHTML = '<option value="">Выберите шаблон (опционально)</option>';

    for (const [name, msgs] of Object.entries(data.templates)) {
        const div = document.createElement('div');
        div.className = 'list-item';

        const infoDiv = document.createElement('div');
        const nameStrong = document.createElement('strong');
        nameStrong.textContent = name;
        const countSmall = document.createElement('small');
        countSmall.textContent = ` ${msgs.length} сообщений`;

        infoDiv.appendChild(nameStrong);
        infoDiv.appendChild(document.createElement('br'));
        infoDiv.appendChild(countSmall);

        const delBtn = document.createElement('button');
        delBtn.className = 'danger-btn';
        delBtn.textContent = 'Удалить';
        delBtn.onclick = () => deleteTemplate(name);

        div.appendChild(infoDiv);
        div.appendChild(delBtn);
        list.appendChild(div);

        const opt = document.createElement('option');
        opt.value = name; // We'll need to fetch content or store it
        opt.textContent = name;
        select.appendChild(opt);
    }
    // Store globally for easy access
    window.loadedTemplates = data.templates;
}

document.getElementById('add-template-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('template-name').value;
    const content = document.getElementById('template-content').value;
    const messages = content.split(';').map(s => s.trim()).filter(s => s);

    await apiCall('/templates', 'POST', { name, messages });
    showNotification('Шаблон сохранен');
    loadTemplates();
    e.target.reset();
});

window.deleteTemplate = async (name) => {
    if (!confirm('Удалить шаблон?')) return;
    await apiCall(`/templates/${name}`, 'DELETE');
    loadTemplates();
};

// --- Spammer ---
document.getElementById('start-spam-btn').addEventListener('click', async () => {
    const session = document.getElementById('spam-session-select').value;
    const targetsRaw = document.getElementById('spam-targets').value;
    const templateName = document.getElementById('spam-template-select').value;
    const randomize = document.getElementById('spam-randomize').checked;

    if (!session || !targetsRaw) {
        return showNotification('Выберите сессию и укажите цели', 'error');
    }

    const usernames = targetsRaw.split('\n').map(s => s.trim()).filter(s => s);
    let templatesToSend = [];

    if (templateName) {
        templatesToSend.push(window.loadedTemplates[templateName]);
    } else {
        // Use default manual message if no template? 
        // Or require template?
        // Let's require template for now or allow manual input later.
        return showNotification('Выберите шаблон', 'error');
    }

    try {
        await apiCall('/spam/start', 'POST', {
            session_name: session,
            usernames: usernames,
            templates: templatesToSend,
            randomize: randomize
        });
        showNotification('Рассылка запущена!');
        // Switch to logs
        document.querySelector('[data-target="logs"]').click();
    } catch (e) {
        console.error(e);
    }
});

document.getElementById('stop-spam-btn').addEventListener('click', async () => {
    await apiCall('/spam/stop', 'POST');
    showNotification('Команда остановки отправлена');
});

// --- Parser ---
document.getElementById('start-parser-btn').addEventListener('click', async () => {
    const session = document.getElementById('parser-session-select').value;
    const target = document.getElementById('parser-target').value;
    const limit = document.getElementById('parser-limit').value;

    if (!session || !target) return showNotification('Заполните поля', 'error');

    try {
        showNotification('Парсинг начат...');
        const res = await apiCall('/parser/parse', 'POST', {
            session_name: session,
            target: target,
            limit: limit ? parseInt(limit) : null
        });

        document.getElementById('parser-results').value = res.usernames.join('\n');
        showNotification(`Собрано ${res.usernames.length} пользователей`);
    } catch (e) {
        console.error(e);
    }
});

// --- Settings ---
async function loadSettings() {
    const delays = await apiCall('/settings/delays');
    document.getElementById('delay-msg').value = delays.between_messages;
    document.getElementById('delay-user').value = delays.between_users;
    document.getElementById('delay-check').value = delays.spam_check_interval;
    document.getElementById('delay-typing').value = delays.typing_duration;
}

document.getElementById('settings-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const config = {
        between_messages: document.getElementById('delay-msg').value,
        between_users: document.getElementById('delay-user').value,
        spam_check_interval: parseInt(document.getElementById('delay-check').value),
        typing_duration: document.getElementById('delay-typing').value
    };

    await apiCall('/settings/delays', 'POST', config);
    showNotification('Настройки сохранены');
});

// --- Logs (WebSocket) ---
function connectLogs() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const ws = new WebSocket(`${protocol}//${window.location.host}/api/logs`);

    ws.onmessage = (event) => {
        const div = document.createElement('div');
        div.className = 'log-entry';
        div.textContent = `> ${event.data}`;
        logContainer.appendChild(div);
        logContainer.scrollTop = logContainer.scrollHeight;
    };

    ws.onclose = () => {
        setTimeout(connectLogs, 2000); // Reconnect
    };
}

// Init
// Init
if (authToken) {
    loadSessions();
    loadTemplates(); // Pre-load for spammer dropdown
    connectLogs();
}
