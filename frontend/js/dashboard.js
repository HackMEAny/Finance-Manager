import { api } from './api.js';

let trendChart = null;
let categoryChart = null;

export async function initDashboard() {
    console.log('Initializing Dashboard');
    await loadSummary();
    await loadCharts();
    await loadTopMerchants();
}

async function loadSummary() {
    try {
        const data = await api.getSummary();
        document.getElementById('summary-spent').textContent = formatCurrency(data.total_spent);
        document.getElementById('summary-income').textContent = formatCurrency(data.total_income);
        document.getElementById('summary-net').textContent = formatCurrency(data.net);
        
        if (data.top_category) {
            document.getElementById('summary-top-cat').textContent = data.top_category;
            document.getElementById('summary-top-cat-amount').textContent = formatCurrency(data.top_category_amount);
        } else {
            document.getElementById('summary-top-cat').textContent = 'N/A';
        }
    } catch (e) {
        console.error('Failed to load summary', e);
    }
}

async function loadCharts() {
    // 1. Monthly Trend
    const trendData = await api.getMonthlyTrend();
    const ctxTrend = document.getElementById('trendChart').getContext('2d');
    
    if (trendChart) trendChart.destroy();
    
    trendChart = new Chart(ctxTrend, {
        type: 'bar',
        data: {
            labels: trendData.map(d => d.month),
            datasets: [
                {
                    label: 'Spent',
                    data: trendData.map(d => d.spent),
                    backgroundColor: '#ef4444',
                    borderRadius: 4,
                },
                {
                    label: 'Income',
                    data: trendData.map(d => d.income),
                    backgroundColor: '#22c55e',
                    borderRadius: 4,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { grid: { color: '#334155' }, ticks: { color: '#94a3b8' } },
                x: { grid: { display: false }, ticks: { color: '#94a3b8' } }
            },
            plugins: {
                legend: { labels: { color: '#f8fafc' } }
            }
        }
    });

    // 2. Category Pie Chart
    const catData = await api.getByCategory();
    const ctxCat = document.getElementById('categoryChart').getContext('2d');

    if (categoryChart) categoryChart.destroy();

    categoryChart = new Chart(ctxCat, {
        type: 'doughnut',
        data: {
            labels: catData.map(d => d.category),
            datasets: [{
                data: catData.map(d => d.total),
                backgroundColor: catData.map(d => d.color),
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { color: '#f8fafc' } }
            } 
        }
    });
}

async function loadTopMerchants() {
    const data = await api.getTopMerchants();
    const list = document.getElementById('top-merchants-list');
    list.innerHTML = data.map(m => `
        <li class="merchant-item">
            <span class="merchant-name">${m.merchant}</span>
            <span class="merchant-amount">${formatCurrency(m.total)}</span>
        </li>
    `).join('');
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(amount);
}
