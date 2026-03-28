/**
 * BOA-Tracker Dashboard JavaScript
 * Dashboard functionality and API calls
 */

// Get backend URL from environment or use default
const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8000';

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
    console.log('Initializing BOA-Tracker Dashboard...');
    
    // Load all data
    await loadBudgetData();
    await loadTakeoutData();
    await loadTransactions();
    
    // Set up event listeners
    setupEventListeners();
    
    // Start polling for updates (every 30 seconds)
    setInterval(loadBudgetData, 30000);
    setInterval(loadTakeoutData, 30000);
    setInterval(loadTransactions, 30000);
}

// Load budget data
async function loadBudgetData() {
    try {
        const response = await fetch(`${BACKEND_URL}/api/budget`);
        const data = await response.json();
        
        // Update UI
        if (budgetAmount) {
            budgetAmount.textContent = `$${data.total_spent.toFixed(2)}`;
        }
        
        if (budgetProgress) {
            const percentage = (data.total_spent / data.monthly_budget) * 100;
            budgetProgress.style.width = `${Math.min(percentage, 100)}%`;
            
            // Add warning class if over 80%
            if (percentage >= 80) {
                budgetProgress.classList.add('warning');
            } else {
                budgetProgress.classList.remove('warning');
            }
        }
        
        if (daysLeft) {
            daysLeft.textContent = data.days_left;
        }
    } catch (error) {
        console.error('Error loading budget data:', error);
    }
}

// Load takeout data
async function loadTakeoutData() {
    try {
        const response = await fetch(`${BACKEND_URL}/api/takeout`);
        const data = await response.json();
        
        // Update UI
        if (takeoutAmount) {
            takeoutAmount.textContent = `$${data.week_spent.toFixed(2)}`;
        }
        
        if (takeoutProgress) {
            const percentage = (data.week_spent / data.weekly_limit) * 100;
            takeoutProgress.style.width = `${Math.min(percentage, 100)}%`;
            
            // Add warning class if over 80%
            if (percentage >= 80) {
                takeoutProgress.classList.add('warning');
            } else {
                takeoutProgress.classList.remove('warning');
            }
        }
        
        // Update orders list
        const ordersList = document.querySelector('.orders-list');
        if (ordersList && data.orders && data.orders.length > 0) {
            ordersList.innerHTML = data.orders.map(order => `
                <div class="order-item">
                    <div class="order-date">${new Date(order.date).toLocaleDateString()}</div>
                    <div class="order-merchant">${order.merchant}</div>
                    <div class="order-amount">$${order.amount.toFixed(2)}</div>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading takeout data:', error);
    }
}

// Load transactions
async function loadTransactions() {
    try {
        const category = categoryFilter ? categoryFilter.value : '';
        const merchant = merchantSearch ? merchantSearch.value : '';
        
        let url = `${BACKEND_URL}/api/transactions`;
        const params = new URLSearchParams();
        
        if (category) params.append('category', category);
        if (merchant) params.append('merchant', merchant);
        
        if (params.toString()) {
            url += `?${params.toString()}`;
        }
        
        const response = await fetch(url);
        const transactions = await response.json();
        
        // Update transactions table
        updateTransactionsTable(transactions);
    } catch (error) {
        console.error('Error loading transactions:', error);
    }
}

// Update transactions table
function updateTransactionsTable(transactions) {
    const tbody = document.querySelector('.transactions-table tbody');
    if (!tbody) return;
    
    if (!transactions || transactions.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="4" class="no-transactions">No transactions yet</td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = transactions.map(t => `
        <tr>
            <td>${new Date(t.date).toLocaleDateString()}</td>
            <td>${t.merchant || t.description}</td>
            <td>${t.category}</td>
            <td class="amount ${t.amount >= 0 ? 'positive' : 'negative'}">
                ${t.amount >= 0 ? '+' : ''}$${Math.abs(t.amount).toFixed(2)}
            </td>
        </tr>
    `).join('');
}

// Setup event listeners
function setupEventListeners() {
    // Filter change events
    if (categoryFilter) {
        categoryFilter.addEventListener('change', loadTransactions);
    }
    
    if (merchantSearch) {
        merchantSearch.addEventListener('input', debounce(loadTransactions, 300));
    }
}

// Debounce function for search
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDashboard);
} else {
    initDashboard();
}
