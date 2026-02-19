import { api } from './api.js';

export async function initCategories() {
    loadCategories();

    const form = document.getElementById('add-category-form');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        const data = {
            name: formData.get('name'),
            icon: formData.get('icon'),
            color: formData.get('color'),
            keywords: [],
        };

        try {
            await api.createCategory(data);
            form.reset();
            loadCategories();
        } catch (err) {
            alert(err.message);
        }
    });
}

async function loadCategories() {
    const grid = document.getElementById('categories-list');
    grid.innerHTML = '<p>Loading...</p>';

    try {
        const categories = await api.getCategories();
        grid.innerHTML = categories.map(cat => `
            <div class="category-card" style="border-left: 4px solid ${cat.color}">
                <div class="category-icon" style="background: ${cat.color}22; color: ${cat.color}">
                    ${cat.icon}
                </div>
                <div class="category-details">
                    <h4>${cat.name}</h4>
                    <span>${cat.keywords.length} keywords</span>
                </div>
            </div>
        `).join('');
    } catch (e) {
        grid.innerHTML = `<p class="error">Failed to load categories: ${e.message}</p>`;
    }
}
