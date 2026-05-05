// ============================================================
// DATA & STATE
// ============================================================
let transactions = [];
let budgets = {};

// ============================================================
// TOAST NOTIFICATION
// ============================================================
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = type === 'success' ? '✅ ' + message : '❌ ' + message;
    toast.className = `toast ${type} show`;
    setTimeout(() => { toast.className = 'toast'; }, 3000);
}

// ============================================================
// VIEW SWITCHING
// ============================================================
const navItems = document.querySelectorAll('.nav-item[data-view]');
const views = document.querySelectorAll('.view');

navItems.forEach(item => {
    item.addEventListener('click', (e) => {
        e.preventDefault();
        const targetView = item.getAttribute('data-view');
        switchView(targetView);
    });
});

function switchView(targetView) {
    navItems.forEach(nav => nav.classList.remove('active'));
    const targetNav = document.querySelector(`.nav-item[data-view="${targetView}"]`);
    if (targetNav) targetNav.classList.add('active');

    views.forEach(view => {
        const isTarget = view.id === `view-${targetView}`;
        view.style.display = isTarget ? 'block' : 'none';
        if (isTarget) {
            view.classList.remove('animate-fade');
            void view.offsetWidth; // trigger reflow
            view.classList.add('animate-fade');
        }
    });

    // Re-render specific views when switched to
    if (targetView === 'budget') renderBudgetView();
    if (targetView === 'transactions') renderFullTable();
}

// ============================================================
// THEME TOGGLE
// ============================================================
const themeToggle = document.getElementById('theme-toggle');
const darkModeCheckbox = document.getElementById('dark-mode-toggle');

let currentTheme = localStorage.getItem('theme') || 'dark';
applyTheme(currentTheme);

themeToggle.addEventListener('click', (e) => {
    e.preventDefault();
    currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
    applyTheme(currentTheme);
    localStorage.setItem('theme', currentTheme);
});

function toggleTheme(checkbox) {
    currentTheme = checkbox.checked ? 'dark' : 'light';
    applyTheme(currentTheme);
    localStorage.setItem('theme', currentTheme);
}

function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);

    // Update sidebar toggle icon & label
    const icon = themeToggle.querySelector('i');
    const label = themeToggle.querySelector('span');
    if (icon) icon.setAttribute('data-lucide', theme === 'dark' ? 'moon' : 'sun');
    if (label) label.textContent = theme === 'dark' ? 'Chế độ tối' : 'Chế độ sáng';
    lucide.createIcons();

    // Sync settings checkbox
    if (darkModeCheckbox) darkModeCheckbox.checked = (theme === 'dark');
}

// ============================================================
// MODAL: ADD TRANSACTION
// ============================================================
function showAddTransaction() {
    const modal = document.getElementById('modal-container');
    modal.style.display = 'flex';
    document.getElementById('t-date').value = new Date().toISOString().split('T')[0];
    // Reset to "Chi" by default
    setTransactionType('chi');
}

function closeModal() {
    document.getElementById('modal-container').style.display = 'none';
    document.getElementById('transaction-form').reset();
}

function setTransactionType(type) {
    document.getElementById('t-type').value = type;
    const btnChi = document.getElementById('type-btn-chi');
    const btnThu = document.getElementById('type-btn-thu');
    btnChi.classList.toggle('active', type === 'chi');
    btnThu.classList.toggle('active', type === 'thu');
    lucide.createIcons();
}

// Close on overlay click
document.getElementById('modal-container').addEventListener('click', function (e) {
    if (e.target === this) closeModal();
});

// ============================================================
// MODAL: BUDGET
// ============================================================
function showBudgetModal() {
    document.getElementById('budget-modal-container').style.display = 'flex';
}

function closeBudgetModal() {
    document.getElementById('budget-modal-container').style.display = 'none';
    document.getElementById('budget-form').reset();
}

document.getElementById('budget-modal-container').addEventListener('click', function (e) {
    if (e.target === this) closeBudgetModal();
});

async function handleBudgetSubmit(e) {
    e.preventDefault();
    const category = document.getElementById('b-category').value.trim();
    const amount = parseFloat(document.getElementById('b-amount').value);

    if (!category || !amount || amount <= 0) return;

    try {
        const res = await fetch('/api/budgets', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ category, amount })
        });

        if (res.ok) {
            const data = await res.json();
            budgets = data.budgets || budgets;
            budgets[category] = amount;
            renderBudgetView();
            closeBudgetModal();
            showToast(`Đã đặt ngân sách cho "${category}"`);
        } else {
            // Fallback: store locally if API not available
            budgets[category] = amount;
            renderBudgetView();
            closeBudgetModal();
            showToast(`Đã đặt ngân sách cho "${category}"`);
        }
    } catch {
        budgets[category] = amount;
        renderBudgetView();
        closeBudgetModal();
        showToast(`Đã đặt ngân sách cho "${category}"`);
    }
}

// ============================================================
// API: LOAD DATA
// ============================================================
async function loadData() {
    try {
        const [txRes, budgetRes] = await Promise.all([
            fetch('/api/transactions'),
            fetch('/api/budgets')
        ]);

        const rawData = await txRes.json();
        transactions = rawData.map(t => ({
            id: t.id,
            type: t.loai,
            amount: t.so_tien,
            category: t.danh_muc,
            date: t.ngay,
            note: t.ghi_chu || ''
        }));

        budgets = await budgetRes.json();
    } catch (error) {
        console.warn('Không thể tải dữ liệu từ API:', error);
    }

    updateUI();
}

async function handleTransactionSubmit(e) {
    e.preventDefault();
    const btn = document.getElementById('submit-btn');
    btn.disabled = true;
    btn.textContent = 'Đang lưu...';

    const newTransaction = {
        type: document.getElementById('t-type').value,
        amount: parseFloat(document.getElementById('t-amount').value),
        category: document.getElementById('t-category').value,
        date: document.getElementById('t-date').value,
        note: document.getElementById('t-note').value
    };

    try {
        const response = await fetch('/api/transactions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(newTransaction)
        });

        if (response.ok) {
            await loadData();
            closeModal();
            showToast('Giao dịch đã được lưu thành công!');
        } else {
            showToast('Lỗi khi lưu giao dịch', 'error');
        }
    } catch (error) {
        console.error('Lỗi khi thêm giao dịch:', error);
        showToast('Không thể kết nối đến server', 'error');
    }

    btn.disabled = false;
    btn.innerHTML = '<i data-lucide="save"></i> Lưu giao dịch';
    lucide.createIcons();
}

async function deleteTransaction(id) {
    if (!confirm('Bạn có chắc muốn xoá giao dịch này?')) return;
    try {
        const response = await fetch(`/api/transactions/${id}`, { method: 'DELETE' });
        if (response.ok) {
            await loadData();
            showToast('Đã xoá giao dịch.');
        }
    } catch (error) {
        console.error('Lỗi khi xoá:', error);
    }
}

async function clearAllData() {
    if (!confirm('⚠️ Xoá toàn bộ dữ liệu? Hành động này không thể hoàn tác!')) return;
    // Delete all transactions one by one
    for (const t of transactions) {
        await fetch(`/api/transactions/${t.id}`, { method: 'DELETE' });
    }
    budgets = {};
    transactions = [];
    updateUI();
    showToast('Đã xoá tất cả dữ liệu.');
}

// ============================================================
// FORMATTERS
// ============================================================
function formatCurrency(amount) {
    return new Intl.NumberFormat('vi-VN', {
        style: 'currency',
        currency: 'VND',
        maximumFractionDigits: 0
    }).format(amount);
}

function formatDate(dateStr) {
    if (!dateStr) return '';
    const [y, m, d] = dateStr.split('-');
    return `${d}/${m}/${y}`;
}

// ============================================================
// RENDER: UPDATE ALL UI
// ============================================================
function updateUI() {
    renderStats();
    renderRecentTable();
    renderFullTable();
    renderChart();
    lucide.createIcons();
}

// ============================================================
// RENDER: STATS
// ============================================================
function renderStats() {
    const thisMonth = new Date().toISOString().slice(0, 7);
    const totalBalance = transactions.reduce((acc, t) => acc + (t.type === 'thu' ? t.amount : -t.amount), 0);
    const monthlyIncome = transactions.filter(t => t.type === 'thu' && t.date && t.date.startsWith(thisMonth)).reduce((acc, t) => acc + t.amount, 0);
    const monthlyExpense = transactions.filter(t => t.type === 'chi' && t.date && t.date.startsWith(thisMonth)).reduce((acc, t) => acc + t.amount, 0);

    document.getElementById('total-balance').textContent = formatCurrency(totalBalance);
    document.getElementById('monthly-income').textContent = '+' + formatCurrency(monthlyIncome);
    document.getElementById('monthly-expense').textContent = '-' + formatCurrency(monthlyExpense);
}

// ============================================================
// RENDER: RECENT TRANSACTIONS
// ============================================================
function renderRecentTable() {
    const tbody = document.querySelector('#recent-transactions-table tbody');
    if (!tbody) return;
    tbody.innerHTML = '';

    const sorted = [...transactions].sort((a, b) => new Date(b.date) - new Date(a.date)).slice(0, 6);

    if (sorted.length === 0) {
        tbody.innerHTML = `<tr><td colspan="3" style="text-align:center; color:var(--text-muted); padding:2rem;">Chưa có giao dịch nào</td></tr>`;
        return;
    }

    sorted.forEach(t => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${formatDate(t.date)}</td>
            <td><span class="badge ${t.type === 'thu' ? 'badge-income' : 'badge-expense'}">${t.category}</span></td>
            <td style="font-weight:600; color:${t.type === 'thu' ? 'var(--income)' : 'var(--expense)'}">
                ${t.type === 'thu' ? '+' : '-'}${formatCurrency(t.amount)}
            </td>`;
        tbody.appendChild(row);
    });
}

// ============================================================
// RENDER: FULL TRANSACTIONS TABLE
// ============================================================
function renderFullTable() {
    const tbody = document.getElementById('full-transactions-table');
    const emptyState = document.getElementById('empty-state');
    if (!tbody) return;
    tbody.innerHTML = '';

    const monthFilter = document.getElementById('filter-month')?.value;
    let filtered = monthFilter ? transactions.filter(t => t.date && t.date.startsWith(monthFilter)) : transactions;
    filtered = filtered.slice().sort((a, b) => new Date(b.date) - new Date(a.date));

    if (filtered.length === 0) {
        if (emptyState) emptyState.style.display = 'flex';
    } else {
        if (emptyState) emptyState.style.display = 'none';
        filtered.forEach(t => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${formatDate(t.date)}</td>
                <td><span class="badge ${t.type === 'thu' ? 'badge-income' : 'badge-expense'}">${t.type === 'thu' ? 'Thu' : 'Chi'}</span></td>
                <td>${t.category}</td>
                <td style="font-weight:600;">${formatCurrency(t.amount)}</td>
                <td style="color:var(--text-secondary); max-width:180px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${t.note || '—'}</td>
                <td>
                    <button class="btn btn-icon" onclick="deleteTransaction('${t.id}')">
                        <i data-lucide="trash-2"></i> Xoá
                    </button>
                </td>`;
            tbody.appendChild(row);
        });
    }

    lucide.createIcons();
}

// ============================================================
// RENDER: BUDGET VIEW
// ============================================================
function renderBudgetView() {
    const container = document.getElementById('budget-list');
    const emptyMsg = document.getElementById('budget-empty');
    if (!container) return;

    const budgetKeys = Object.keys(budgets);

    if (budgetKeys.length === 0) {
        if (emptyMsg) emptyMsg.style.display = 'flex';
        // Remove any previous budget cards
        container.querySelectorAll('.budget-card').forEach(c => c.remove());
        return;
    }

    if (emptyMsg) emptyMsg.style.display = 'none';
    container.querySelectorAll('.budget-card').forEach(c => c.remove());

    const thisMonth = new Date().toISOString().slice(0, 7);

    budgetKeys.forEach(category => {
        const limit = budgets[category];
        const spent = transactions
            .filter(t => t.type === 'chi' && t.category === category && t.date && t.date.startsWith(thisMonth))
            .reduce((sum, t) => sum + t.amount, 0);

        const pct = Math.min((spent / limit) * 100, 100).toFixed(1);
        const isDanger = spent > limit * 0.8;

        const card = document.createElement('div');
        card.className = 'budget-card';
        card.innerHTML = `
            <div class="budget-card-header">
                <div>
                    <div class="budget-category">${category}</div>
                    <div class="budget-amounts">
                        Đã chi: <span style="color:${isDanger ? 'var(--expense)' : 'var(--income)'}">${formatCurrency(spent)}</span>
                        / Hạn mức: <span>${formatCurrency(limit)}</span>
                    </div>
                </div>
                <button class="btn btn-icon" onclick="deleteBudget('${category}')">
                    <i data-lucide="trash-2"></i>
                </button>
            </div>
            <div class="budget-progress-bar">
                <div class="budget-progress-fill ${isDanger ? 'danger' : ''}" style="width:${pct}%"></div>
            </div>
            <div class="budget-pct">${pct}% đã sử dụng${isDanger ? ' ⚠️' : ''}</div>`;

        container.appendChild(card);
    });

    lucide.createIcons();
}

function deleteBudget(category) {
    if (!confirm(`Xoá ngân sách "${category}"?`)) return;
    delete budgets[category];
    renderBudgetView();
    showToast(`Đã xoá ngân sách "${category}"`);
}

// ============================================================
// RENDER: CHART
// ============================================================
let myChart = null;

function renderChart() {
    const canvas = document.getElementById('mainChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (myChart) myChart.destroy();

    const monthData = {};
    transactions.forEach(t => {
        if (!t.date) return;
        const m = t.date.slice(0, 7);
        if (!monthData[m]) monthData[m] = { income: 0, expense: 0 };
        if (t.type === 'thu') monthData[m].income += t.amount;
        else monthData[m].expense += t.amount;
    });

    const labels = Object.keys(monthData).sort().slice(-6); // Last 6 months
    const incomes = labels.map(l => monthData[l].income);
    const expenses = labels.map(l => monthData[l].expense);

    const isDark = document.documentElement.getAttribute('data-theme') !== 'light';
    const gridColor = isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)';
    const textColor = isDark ? '#7a90b0' : '#5a6b8a';

    myChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Thu nhập',
                    data: incomes,
                    backgroundColor: 'rgba(16, 217, 160, 0.75)',
                    borderRadius: 8,
                    borderRadiusAll: true
                },
                {
                    label: 'Chi tiêu',
                    data: expenses,
                    backgroundColor: 'rgba(247, 84, 122, 0.75)',
                    borderRadius: 8,
                    borderRadiusAll: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: { color: textColor, font: { family: 'Outfit', weight: '600' }, boxRadius: 6 }
                },
                tooltip: {
                    backgroundColor: isDark ? '#0f1e34' : '#fff',
                    titleColor: isDark ? '#f0f6ff' : '#1a2540',
                    bodyColor: textColor,
                    borderColor: 'rgba(139, 92, 246, 0.3)',
                    borderWidth: 1,
                    callbacks: {
                        label: ctx => ` ${ctx.dataset.label}: ${new Intl.NumberFormat('vi-VN').format(ctx.raw)} ₫`
                    }
                }
            },
            scales: {
                x: {
                    grid: { color: gridColor },
                    ticks: { color: textColor, font: { family: 'Outfit' } }
                },
                y: {
                    beginAtZero: true,
                    grid: { color: gridColor },
                    ticks: {
                        color: textColor,
                        font: { family: 'Outfit' },
                        callback: v => new Intl.NumberFormat('vi-VN', { notation: 'compact' }).format(v)
                    }
                }
            }
        }
    });
}

// ============================================================
// INITIAL LOAD
// ============================================================
loadData();
