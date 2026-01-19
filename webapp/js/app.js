const tg = window.Telegram.WebApp;
const API_URL = 'https://tg-wa1.artifitial.ru/api';

// Глобальное состояние
const state = {
    currentTab: 'deals',
    user: null,
    deals: [],
    tasks: [],
    stats: {},
    currentDealId: null
};

// Статусы сделок
const DEAL_STATUSES = {
    "Новая": "🆕",
    "Квалификация": "🔍",
    "Презентация": "📊",
    "Переговоры": "🤝",
    "Договор": "📝",
    "Оплата": "💳",
    "Закрыта": "✅",
    "Отменена": "❌"
};

// Инициализация
tg.expand();
tg.ready();
tg.enableClosingConfirmation();

// Авторизация headers
function getAuthHeaders() {
    return {
        'Content-Type': 'application/json',
        'X-Init-Data': tg.initData
    };
}

// Загрузка при старте
document.addEventListener('DOMContentLoaded', async () => {
    // Показываем имя пользователя
    if (tg.initDataUnsafe.user) {
        const user = tg.initDataUnsafe.user;
        document.getElementById('userInfo').textContent = user.first_name || 'User';
        state.user = user;
    }
    
    // Загружаем данные
    await loadData();
    
    // Рендерим контент
    renderContent();
    
    // Навигация по табам
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            state.currentTab = tab.dataset.tab;
            renderContent();
        });
    });
    
    // FAB кнопка
    document.getElementById('addButton').addEventListener('click', () => {
        if (state.currentTab === 'deals') {
            openModal('dealModal');
        } else if (state.currentTab === 'tasks') {
            openModal('taskModal');
        }
    });
    
    // Формы
    document.getElementById('taskForm').addEventListener('submit', handleTaskSubmit);
    document.getElementById('dealForm').addEventListener('submit', handleDealSubmit);
});

// Загрузка данных
async function loadData() {
    try {
        const headers = getAuthHeaders();
        
        const [deals, tasks, stats] = await Promise.all([
            fetch(`${API_URL}/deals/`, { headers }).then(r => r.ok ? r.json() : []),
            fetch(`${API_URL}/tasks/`, { headers }).then(r => r.ok ? r.json() : []),
            fetch(`${API_URL}/stats/`, { headers }).then(r => r.ok ? r.json() : {})
        ]);
        
        state.deals = deals;
        state.tasks = tasks;
        state.stats = stats;
        
        updateDashboard();
    } catch (error) {
        console.error('Load error:', error);
        tg.showAlert('Ошибка загрузки данных');
    }
}

// Обновление дашборда
function updateDashboard() {
    const stats = state.stats;
    document.getElementById('totalDeals').textContent = stats.total_deals || 0;
    document.getElementById('totalAmount').textContent = formatMoney(stats.total_amount || 0);
    document.getElementById('conversion').textContent = `${(stats.conversion_rate || 0).toFixed(0)}%`;
}

// Рендер контента
function renderContent() {
    const content = document.getElementById('content');
    
    if (state.currentTab === 'deals') {
        content.innerHTML = renderDeals();
    } else if (state.currentTab === 'tasks') {
        content.innerHTML = renderTasks();
    } else if (state.currentTab === 'funnel') {
        content.innerHTML = renderFunnel();
    }
}

// Рендер сделок
function renderDeals() {
    if (state.deals.length === 0) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">💼</div>
                <div class="empty-state-text">Нет сделок</div>
                <button class="btn" onclick="openModal('dealModal')">Добавить первую</button>
            </div>
        `;
    }
    
    return `
        <div class="card-list">
            ${state.deals.map(deal => `
                <div class="card">
                    <div class="card-title">${escapeHtml(deal.name)}</div>
                    <div class="card-meta">
                        <span>${formatMoney(deal.amount)}</span>
                        <span class="card-status">${DEAL_STATUSES[deal.status] || ''} ${deal.status}</span>
                    </div>
                    <div class="card-actions">
                        <button class="btn btn-secondary" onclick="changeDealStatus(${deal.id}, '${deal.status}')">
                            Изменить статус
                        </button>
                        <button class="btn btn-danger" onclick="deleteDeal(${deal.id})">
                            Удалить
                        </button>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

// Рендер задач
function renderTasks() {
    if (state.tasks.length === 0) {
        return `
            <div class="empty-state">
                <div class="empty-state-icon">📋</div>
                <div class="empty-state-text">Нет задач</div>
                <button class="btn" onclick="openModal('taskModal')">Добавить первую</button>
            </div>
        `;
    }
    
    return `
        <div class="card-list">
            ${state.tasks.map(task => `
                <div class="card">
                    <div class="card-title">${escapeHtml(task.name)}</div>
                    <div class="card-meta">
                        <span>⏰ ${escapeHtml(task.time)}</span>
                    </div>
                    <div class="card-actions">
                        <button class="btn btn-danger" onclick="deleteTask(${task.id})">
                            Удалить
                        </button>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

// Рендер воронки
function renderFunnel() {
    const funnel = state.stats.funnel || {};
    
    return `
        <div class="stats-grid">
            <div class="stats-card">
                <div class="stats-card-title">Активных сделок</div>
                <div class="stats-card-value">${state.stats.active_deals || 0}</div>
            </div>
            <div class="stats-card">
                <div class="stats-card-title">Закрыто</div>
                <div class="stats-card-value">${state.stats.closed_deals || 0}</div>
            </div>
            <div class="stats-card">
                <div class="stats-card-title">Средний чек</div>
                <div class="stats-card-value">${formatMoney(state.stats.avg_deal_amount || 0)}</div>
            </div>
            <div class="stats-card">
                <div class="stats-card-title">Задач</div>
                <div class="stats-card-value">${state.stats.total_tasks || 0}</div>
            </div>
        </div>
        <div class="funnel">
            ${Object.entries(funnel).map(([status, count]) => `
                <div class="funnel-stage">
                    <span class="funnel-stage-name">${DEAL_STATUSES[status] || ''} ${status}</span>
                    <span class="funnel-stage-count">${count}</span>
                </div>
            `).join('')}
        </div>
    `;
}

// Создание задачи
async function handleTaskSubmit(e) {
    e.preventDefault();
    
    const name = document.getElementById('taskName').value.trim();
    const time = document.getElementById('taskTime').value.trim();
    
    if (!name || !time) return;
    
    try {
        const response = await fetch(`${API_URL}/tasks/`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({ name, time })
        });
        
        if (response.ok) {
            closeModal('taskModal');
            document.getElementById('taskForm').reset();
            await loadData();
            renderContent();
            tg.showPopup({ message: '✅ Задача создана!' });
        } else {
            throw new Error('Failed to create task');
        }
    } catch (error) {
        console.error(error);
        tg.showAlert('Ошибка создания задачи');
    }
}

// Создание сделки
async function handleDealSubmit(e) {
    e.preventDefault();
    
    const name = document.getElementById('dealName').value.trim();
    const amount = parseFloat(document.getElementById('dealAmount').value);
    const status = document.getElementById('dealStatus').value;
    
    if (!name || !amount || amount <= 0) return;
    
    try {
        const response = await fetch(`${API_URL}/deals/`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({ name, amount, status })
        });
        
        if (response.ok) {
            closeModal('dealModal');
            document.getElementById('dealForm').reset();
            await loadData();
            renderContent();
            tg.showPopup({ message: '✅ Сделка создана!' });
        } else {
            throw new Error('Failed to create deal');
        }
    } catch (error) {
        console.error(error);
        tg.showAlert('Ошибка создания сделки');
    }
}

// Изменение статуса сделки
function changeDealStatus(dealId, currentStatus) {
    state.currentDealId = dealId;
    
    const statusOptions = Object.keys(DEAL_STATUSES).map(status => `
        <button class="btn ${status === currentStatus ? '' : 'btn-secondary'}" 
                style="margin: 6px 0; width: 100%;"
                onclick="updateDealStatus('${status}')">
            ${DEAL_STATUSES[status]} ${status}
        </button>
    `).join('');
    
    document.getElementById('statusOptions').innerHTML = statusOptions + `
        <button class="btn btn-secondary" style="margin-top: 10px; width: 100%;" 
                onclick="closeModal('statusModal')">
            Отмена
        </button>
    `;
    
    openModal('statusModal');
}

// Обновление статуса
async function updateDealStatus(newStatus) {
    try {
        const response = await fetch(`${API_URL}/deals/${state.currentDealId}`, {
            method: 'PATCH',
            headers: getAuthHeaders(),
            body: JSON.stringify({ status: newStatus })
        });
        
        if (response.ok) {
            closeModal('statusModal');
            await loadData();
            renderContent();
            tg.showPopup({ message: `✅ Статус изменён на ${newStatus}` });
        } else {
            throw new Error('Failed to update status');
        }
    } catch (error) {
        console.error(error);
        tg.showAlert('Ошибка изменения статуса');
    }
}

// Удаление задачи
async function deleteTask(taskId) {
    tg.showConfirm('Удалить задачу?', async (confirmed) => {
        if (!confirmed) return;
        
        try {
            const response = await fetch(`${API_URL}/tasks/${taskId}`, {
                method: 'DELETE',
                headers: getAuthHeaders()
            });
            
            if (response.ok) {
                await loadData();
                renderContent();
                tg.showPopup({ message: '✅ Задача удалена' });
            }
        } catch (error) {
            console.error(error);
            tg.showAlert('Ошибка удаления');
        }
    });
}

// Удаление сделки
async function deleteDeal(dealId) {
    tg.showConfirm('Удалить сделку?', async (confirmed) => {
        if (!confirmed) return;
        
        try {
            const response = await fetch(`${API_URL}/deals/${dealId}`, {
                method: 'DELETE',
                headers: getAuthHeaders()
            });
            
            if (response.ok) {
                await loadData();
                renderContent();
                tg.showPopup({ message: '✅ Сделка удалена' });
            }
        } catch (error) {
            console.error(error);
            tg.showAlert('Ошибка удаления');
        }
    });
}

// Утилиты
function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function formatMoney(amount) {
    return new Intl.NumberFormat('ru-RU', {
        style: 'currency',
        currency: 'RUB',
        maximumFractionDigits: 0
    }).format(amount);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
