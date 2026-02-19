import { api } from './api.js';

export async function initUpload() {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const uploadBtn = document.getElementById('upload-btn');
    
    // Drag & Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        handleFiles(e.dataTransfer.files);
    });

    // Click to upload
    uploadBtn.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', (e) => handleFiles(e.target.files));

    loadHistory();
}

async function handleFiles(files) {
    if (files.length === 0) return;
    
    const file = files[0];
    const accountName = document.getElementById('account-name').value;
    const accountType = document.getElementById('account-type').value;
    
    const statusDiv = document.getElementById('upload-status');
    const statusText = document.getElementById('status-text');
    const progressBar = document.getElementById('upload-progress');
    
    statusDiv.style.display = 'block';
    statusText.textContent = `Uploading ${file.name}...`;
    progressBar.style.width = '30%';

    try {
        const res = await api.uploadStatement(file, accountName, accountType);
        progressBar.style.width = '100%';
        statusText.textContent = `Success! Parsed ${res.transaction_count} transactions.`;
        statusText.classList.add('success');
        
        loadHistory();
        
        // Reset after 3s
        setTimeout(() => {
            statusDiv.style.display = 'none';
            progressBar.style.width = '0%';
            statusText.classList.remove('success');
        }, 3000);
        
    } catch (e) {
        progressBar.style.width = '100%';
        progressBar.style.backgroundColor = 'var(--base)';
        statusText.textContent = `Error: ${e.message}`;
    }
}

async function loadHistory() {
    const list = document.getElementById('uploads-list');
    try {
        const uploads = await api.getUploadHistory();
        list.innerHTML = uploads.map(u => `
            <tr>
                <td>${new Date(u.uploaded_at).toLocaleDateString()}</td>
                <td>${u.filename}</td>
                <td>${u.transaction_count}</td>
                <td>Account #${u.account_id}</td>
            </tr>
        `).join('');
    } catch (e) {
        console.error("Failed to load history", e);
    }
}
