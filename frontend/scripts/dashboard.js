/**
 * BOA-Tracker Dashboard JavaScript
 */

// On Vercel: use relative URLs (proxied through frontend/api/*.js).
// Locally: call the backend directly.
const BACKEND_URL = (typeof window !== 'undefined' && window.location.hostname !== 'localhost')
    ? ''
    : 'http://localhost:8000';

// DOM elements
const budgetAmount = document.querySelector('.budget-amount');
const budgetProgress = document.querySelector('.progress-fill');
const takeoutAmount = document.querySelector('.takeout-amount');
const takeoutProgress = document.querySelector('.takeout-fill');
const daysLeft = document.getElementById('days-left');
const categoryFilter = document.getElementById('category-filter');
const merchantSearch = document.getElementById('merchant-search');

// Initialize dashboard
async function initDashboard() {
    await Promise.all([
        loadBudgetData(),
        loadTakeoutData(),
        loadSubscriptions(),
        loadWeekOverWeek(),
        loadTransactions(),
    ]);

    setupEventListeners();

    // Poll for updates every 30 seconds
    setInterval(() => {
        loadBudgetData();
        loadTakeoutData();
        loadSubscriptions();
        loadWeekOverWeek();
        loadTransactions();
    }, 30000);
}

// ── Budget / Monthly Burn ──────────────────────────────────────────

async function loadBudgetData() {
    try {
        const data = await fetchJSON('/api/budget');

        // Header bar
        if (budgetAmount) budgetAmount.textContent = `$${data.total_spent.toFixed(2)}`;
        if (daysLeft) daysLeft.textContent = data.days_left;
        if (budgetProgress) {
            const pct = (data.total_spent / data.monthly_budget) * 100;
            budgetProgress.style.width = `${Math.min(pct, 100)}%`;
            budgetProgress.classList.toggle('warning', pct >= 80);
        }

        // Monthly Burn vs Income panel
        const burnValues = document.querySelectorAll('.burn-value');
        if (burnValues.length >= 3) {
            const net = data.income - data.total_spent;
            burnValues[0].textContent = `$${data.total_spent.toFixed(2)}`;
            burnValues[1].textContent = `$${data.income.toFixed(2)}`;
            burnValues[2].textContent = `${net >= 0 ? '+' : ''}$${net.toFixed(2)}`;
            burnValues[2].style.color = net >= 0 ? '#2ecc71' : '#e74c3c';
        }
        const projection = document.querySelector('.burn-projection p');
        if (projection) {
            projection.textContent = `At this pace you'll spend $${data.projection.toFixed(2)} by month end`;
        }
    } catch (err) {
        console.error('Budget load error:', err);
    }
}

// ── Takeout Radar ─────────────────────────────────────────────────

async function loadTakeoutData() {
    try {
        const data = await fetchJSON('/api/takeout');

        if (takeoutAmount) takeoutAmount.textContent = `$${data.week_spent.toFixed(2)}`;
        if (takeoutProgress) {
            const pct = (data.week_spent / data.weekly_limit) * 100;
            takeoutProgress.style.width = `${Math.min(pct, 100)}%`;
            takeoutProgress.classList.toggle('warning', pct >= 80);
        }

        const ordersList = document.querySelector('.orders-list');
        if (ordersList) {
            if (data.orders && data.orders.length > 0) {
                ordersList.innerHTML = data.orders.map(o => `
                    <div class="order-item">
                        <span class="order-date">${new Date(o.date + 'T00:00:00').toLocaleDateString()}</span>
                        <span class="order-merchant">${o.merchant}</span>
                        <span class="order-amount">$${o.amount.toFixed(2)}</span>
                    </div>
                `).join('');
            } else {
                ordersList.innerHTML = '<p class="no-orders">No orders yet</p>';
            }
        }
    } catch (err) {
        console.error('Takeout load error:', err);
    }
}

// ── Subscription Detective ────────────────────────────────────────

async function loadSubscriptions() {
    try {
        const subs = await fetchJSON('/api/subscriptions');
        const list = document.querySelector('.subscriptions-list');
        if (!list) return;

        if (!subs || subs.length === 0) {
            list.innerHTML = '<p class="no-subscriptions">No subscriptions detected yet</p>';
            return;
        }

        list.innerHTML = subs.map(s => `
            <div class="subscription-item">
                <span class="sub-merchant">${s.merchant}</span>
                <span class="sub-amount">$${s.amount.toFixed(2)}/mo</span>
                <span class="sub-meta">${s.months_detected} months · last ${s.last_charged}</span>
            </div>
        `).join('');
    } catch (err) {
        console.error('Subscriptions load error:', err);
    }
}

// ── Week-over-Week ────────────────────────────────────────────────

async function loadWeekOverWeek() {
    try {
        const rows = await fetchJSON('/api/week-over-week');
        const container = document.querySelector('.weekly-comparison');
        if (!container) return;

        if (!rows || rows.length === 0) {
            container.innerHTML = '<p class="no-data">No data yet</p>';
            return;
        }

        container.innerHTML = `
            <table class="wow-table">
                <thead>
                    <tr>
                        <th>Category</th>
                        <th>This week</th>
                        <th>Last week</th>
                        <th>Change</th>
                    </tr>
                </thead>
                <tbody>
                    ${rows.map(r => `
                        <tr>
                            <td>${r.category}</td>
                            <td>$${r.this_week.toFixed(2)}</td>
                            <td>$${r.last_week.toFixed(2)}</td>
                            <td style="color:${r.change > 0 ? '#e74c3c' : '#2ecc71'}">
                                ${r.change > 0 ? '+' : ''}$${r.change.toFixed(2)}
                                (${r.change_pct > 0 ? '+' : ''}${r.change_pct}%)
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (err) {
        console.error('Week-over-week load error:', err);
    }
}

// ── Transactions ──────────────────────────────────────────────────

async function loadTransactions() {
    try {
        const category = categoryFilter ? categoryFilter.value : '';
        const merchant = merchantSearch ? merchantSearch.value : '';
        const params = new URLSearchParams();
        if (category) params.append('category', category);
        if (merchant) params.append('merchant', merchant);

        const url = `/api/transactions${params.toString() ? '?' + params.toString() : ''}`;
        const transactions = await fetchJSON(url);

        updateTransactionsTable(transactions);
        updateCategoryFilter(transactions);
    } catch (err) {
        console.error('Transactions load error:', err);
    }
}

function updateTransactionsTable(transactions) {
    const tbody = document.querySelector('.transactions-table tbody');
    if (!tbody) return;

    if (!transactions || transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="no-transactions">No transactions yet</td></tr>';
        return;
    }

    tbody.innerHTML = transactions.map(t => `
        <tr>
            <td>${new Date(t.date + 'T00:00:00').toLocaleDateString()}</td>
            <td>${t.merchant || t.description}</td>
            <td>${t.category}</td>
            <td class="amount ${t.amount >= 0 ? 'positive' : 'negative'}">
                ${t.amount >= 0 ? '+' : ''}$${Math.abs(t.amount).toFixed(2)}
            </td>
        </tr>
    `).join('');
}

function updateCategoryFilter(transactions) {
    if (!categoryFilter) return;
    const current = categoryFilter.value;
    const categories = [...new Set(transactions.map(t => t.category).filter(Boolean))].sort();
    categoryFilter.innerHTML = '<option value="">All Categories</option>' +
        categories.map(c => `<option value="${c}" ${c === current ? 'selected' : ''}>${c}</option>`).join('');
}

// ── Helpers ───────────────────────────────────────────────────────

async function fetchJSON(path) {
    const res = await fetch(`${BACKEND_URL}${path}`);
    if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
    return res.json();
}

function setupEventListeners() {
    if (categoryFilter) categoryFilter.addEventListener('change', loadTransactions);
    if (merchantSearch) merchantSearch.addEventListener('input', debounce(loadTransactions, 300));
}

function debounce(func, wait) {
    let timeout;
    return function (...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func(...args), wait);
    };
}

// ── Boot ──────────────────────────────────────────────────────────

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDashboard);
} else {
    initDashboard();
}
