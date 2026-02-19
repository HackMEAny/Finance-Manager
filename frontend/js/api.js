const API_BASE = '/api';

export async def fetchJSON(endpoint, options = {}) {
    const res = await fetch(`${API_BASE}${endpoint}`, options);
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Request failed: ${res.status}`);
    }
    return res.json();
}

export const api = {
    // Uploads
    uploadStatement: async (file, accountName, accountType) => {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('account_name', accountName);
        formData.append('account_type', accountType);
        return fetchJSON('/upload/', {
            method: 'POST',
            body: formData,
        });
    },

    getUploadHistory: () => fetchJSON('/upload/history'),

    // Transactions
    getTransactions: (params = {}) => {
        const qs = new URLSearchParams(params).toString();
        return fetchJSON(`/transactions/?${qs}`);
    },

    updateTransaction: (id, data) => fetchJSON(`/transactions/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
    }),

    deleteTransaction: (id) => fetchJSON(`/transactions/${id}`, { method: 'DELETE' }),

    // Categories
    getCategories: () => fetchJSON('/categories/'),
    createCategory: (data) => fetchJSON('/categories/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
    }),

    // Dashboard
    getSummary: (params = {}) => {
        const qs = new URLSearchParams(params).toString();
        return fetchJSON(`/dashboard/summary?${qs}`);
    },
    getByCategory: (params = {}) => {
        const qs = new URLSearchParams(params).toString();
        return fetchJSON(`/dashboard/by-category?${qs}`);
    },
    getMonthlyTrend: (params = {}) => {
        const qs = new URLSearchParams(params).toString();
        return fetchJSON(`/dashboard/monthly-trend?${qs}`);
    },
    getTopMerchants: (params = {}) => {
        const qs = new URLSearchParams(params).toString();
        return fetchJSON(`/dashboard/top-merchants?${qs}`);
    },
};
