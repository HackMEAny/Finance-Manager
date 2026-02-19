import { api } from './api.js';

const ITEMS_PER_PAGE = 50;
let currentPage = 0;
let currentFilters = {};

export async function initTransactions() {
    setupFilters();
    loadTransactions();
}

function setupFilters() {
    const searchInput = document.getElementById('txn-search');
    const catFilter = document.getElementById('txn-category-filter');
    const dateFrom = document.getElementById('txn-date-from');
    const dateTo = document.getElementById('txn-date-to');
    const applyBtn = document.getElementById('apply-filters');
    const prevBtn = document.getElementById('prev-page');
    const nextBtn = document.getElementById('next-page');

    // Load categories for filter
    loadCategories(catFilter);

    applyBtn.addEventListener('click', () => {
        currentFilters = {
            search: searchInput.value,
            category_id: catFilter.value || null,
            date_from: dateFrom.value || null,
            date_to: dateTo.value || null,
        };
        currentPage = 0;
        loadTransactions();
    });

    prevBtn.addEventListener('click', () => {
        if (currentPage > 0) {
            currentPage--;
            loadTransactions();
        }
    });

    nextBtn.addEventListener('click', () => {
        currentPage++;
        loadTransactions();
    });
}

async function loadCategories(selectElement) {
    const categories = await api.getCategories();
    categories.forEach(cat => {
        const option = document.createElement('option');
        option.value = cat.id;
        option.textContent = `${cat.icon} ${cat.name}`;
        selectElement.appendChild(option);
    });
}

async function loadTransactions() {
    const tbody = document.getElementById('transactions-list');
    tbody.innerHTML = '<tr><td colspan="5">Loading...</td></tr>';

    try {
        const params = {
            skip: currentPage * ITEMS_PER_PAGE,
            limit: ITEMS_PER_PAGE,
            ...currentFilters
        };
        const txns = await api.getTransactions(params);
        
        tbody.innerHTML = txns.map(t => `
            <tr data-id="${t.id}">
                <td>${t.date}</td>
                <td>${t.merchant || t.description}</td>
                <td>
                    <span class="category-badge" style="color: ${t.category_color || '#94a3b8'}">
                        ${t.category_icon || '📦'} ${t.category_name || 'Uncategorized'}
                    </span>
                </td>
                <td class="${t.transaction_type === 'credit' ? 'text-success' : ''}">
                    ${new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(t.amount)}
                </td>
                <td>
                    <button class="btn-icon delete-btn" data-id="${t.id}">🗑️</button>
                    <!-- Edit button could go here -->
                </td>
            </tr>
        `).join('');

        // Action listeners
        tbody.querySelectorAll('.delete-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                if (confirm('Delete this transaction?')) {
                    await api.deleteTransaction(e.target.dataset.id);
                    loadTransactions();
                }
            });
        });

        // Pagination controls
        document.getElementById('page-info').textContent = `Page ${currentPage + 1}`;
        document.getElementById('prev-page').disabled = currentPage === 0;
        document.getElementById('next-page').disabled = txns.length < ITEMS_PER_PAGE;

    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="5" class="error">Failed to load: ${e.message}</td></tr>`;
    }
}
