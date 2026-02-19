import { initDashboard } from './dashboard.js';
import { initTransactions } from './transactions.js';
import { initUpload } from './upload.js';
import { initCategories } from './categories.js';

const routes = {
    'dashboard': { templateId: 'dashboard-template', init: initDashboard },
    'transactions': { templateId: 'transactions-template', init: initTransactions },
    'upload': { templateId: 'upload-template', init: initUpload },
    'categories': { templateId: 'categories-template', init: initCategories },
};

function navigate() {
    const hash = window.location.hash.slice(1) || 'dashboard';
    const page = routes[hash] || routes['dashboard'];

    // Update nav
    document.querySelectorAll('.nav-item').forEach(el => {
        el.classList.toggle('active', el.getAttribute('href') === `#${hash}`);
    });

    // Render content
    const container = document.getElementById('page-container');
    const template = document.getElementById(page.templateId);
    
    container.innerHTML = '';
    container.appendChild(template.content.cloneNode(true));

    // Update title
    document.getElementById('page-title').textContent = hash.charAt(0).toUpperCase() + hash.slice(1);

    // Init page logic
    if (page.init) page.init();
}

window.addEventListener('hashchange', navigate);
window.addEventListener('DOMContentLoaded', navigate);
