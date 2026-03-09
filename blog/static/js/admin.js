/* ============================================================
   MSS UEMK Blog Platform — Admin Dashboard JavaScript
   Handles: Auth check, CRUD, rich text editor, file upload
   ============================================================ */

const API_BASE = '';
let currentContentType = 'blogs';
let editingId = null;

// ---- Auth ----
function getToken() {
    return localStorage.getItem('mss_token');
}

function authHeaders() {
    return {
        'Authorization': `Bearer ${getToken()}`,
        'Content-Type': 'application/json',
    };
}

function checkAuth() {
    if (!getToken()) {
        window.location.href = '/admin-login';
        return false;
    }
    return true;
}

// ---- Init ----
document.addEventListener('DOMContentLoaded', () => {
    if (!checkAuth()) return;

    loadContent();

    // Tab switching
    document.querySelectorAll('#admin-tabs .admin-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('#admin-tabs .admin-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            currentContentType = tab.dataset.type;

            // Show/hide event fields
            const eventFields = document.getElementById('event-fields');
            if (eventFields) {
                eventFields.style.display = currentContentType === 'events' ? 'block' : 'none';
            }

            loadContent();
        });
    });

    // New Post button
    document.getElementById('new-post-btn').addEventListener('click', () => {
        openModal();
    });

    // Modal close
    document.getElementById('modal-close-btn').addEventListener('click', closeModal);
    document.getElementById('modal-cancel-btn').addEventListener('click', closeModal);

    document.getElementById('post-modal').addEventListener('click', (e) => {
        if (e.target.id === 'post-modal') closeModal();
    });

    // Form submit
    document.getElementById('post-form').addEventListener('submit', handleSave);

    // Thumbnail upload
    document.getElementById('thumb-file').addEventListener('change', handleThumbnailUpload);

    // Logout
    document.getElementById('logout-btn').addEventListener('click', () => {
        localStorage.removeItem('mss_token');
        window.location.href = '/admin-login';
    });
});

// ---- Load Content ----
async function loadContent() {
    const tbody = document.getElementById('table-body');
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:3rem;color:var(--text-muted);">Loading...</td></tr>';

    try {
        const res = await fetch(`${API_BASE}/api/admin/${currentContentType}`, {
            headers: authHeaders(),
        });

        if (res.status === 401) {
            localStorage.removeItem('mss_token');
            window.location.href = '/admin-login';
            return;
        }

        const data = await res.json();

        if (!data.items || data.items.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;padding:3rem;color:var(--text-muted);">No ${currentContentType} found. Create your first one!</td></tr>`;
            return;
        }

        tbody.innerHTML = data.items.map(item => `
            <tr>
                <td>
                    <div style="display:flex;align-items:center;gap:0.75rem;">
                        ${item.thumbnail ?
                `<img src="${item.thumbnail}" style="width:40px;height:40px;border-radius:8px;object-fit:cover;">` :
                `<div style="width:40px;height:40px;border-radius:8px;background:var(--bg-secondary);display:flex;align-items:center;justify-content:center;color:var(--accent-light);font-size:0.6rem;font-weight:700;">MSS</div>`
            }
                        <div>
                            <strong style="color:var(--text-primary);font-size:0.9rem;">${item.title}</strong>
                            <div style="font-size:0.75rem;color:var(--text-muted);">/${currentContentType}/${item.slug}</div>
                        </div>
                    </div>
                </td>
                <td>${item.category}</td>
                <td>${item.author}</td>
                <td>
                    ${item.is_published ? '<span class="badge badge-published">Published</span>' : '<span class="badge badge-draft">Draft</span>'}
                    ${item.is_featured ? ' <span class="badge badge-featured">Featured</span>' : ''}
                </td>
                <td>${item.created_at ? new Date(item.created_at).toLocaleDateString() : '—'}</td>
                <td>
                    <div class="table-actions">
                        <button class="edit-btn" onclick="editItem(${item.id})">Edit</button>
                        <button class="delete-btn" onclick="deleteItem(${item.id}, '${item.title.replace(/'/g, "\\'")}')">Delete</button>
                    </div>
                </td>
            </tr>
        `).join('');

    } catch (err) {
        tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;padding:3rem;color:var(--danger);">Error loading content: ${err.message}</td></tr>`;
    }
}

// ---- Modal ----
function openModal(item = null) {
    editingId = item ? item.id : null;
    document.getElementById('modal-title').textContent = item ? 'Edit Post' : 'New Post';

    document.getElementById('post-id').value = item ? item.id : '';
    document.getElementById('post-title').value = item ? item.title : '';
    document.getElementById('post-category').value = item ? item.category : 'General';
    document.getElementById('post-author').value = item ? item.author : 'MSS Team';
    document.getElementById('post-excerpt').value = item ? item.excerpt : '';
    document.getElementById('post-body').innerHTML = item ? item.body : '';
    document.getElementById('post-thumbnail').value = item ? (item.thumbnail || '') : '';
    document.getElementById('post-read-time').value = item ? item.read_time : 5;
    document.getElementById('post-published').checked = item ? item.is_published : true;
    document.getElementById('post-featured').checked = item ? item.is_featured : false;

    if (item && item.publish_date) {
        document.getElementById('post-publish-date').value = item.publish_date.slice(0, 16);
    } else {
        document.getElementById('post-publish-date').value = new Date().toISOString().slice(0, 16);
    }

    // Event fields
    const eventFields = document.getElementById('event-fields');
    eventFields.style.display = currentContentType === 'events' ? 'block' : 'none';
    if (item && item.event_date) {
        document.getElementById('post-event-date').value = item.event_date.slice(0, 16);
    }
    if (item && item.event_location) {
        document.getElementById('post-event-location').value = item.event_location;
    }

    // Thumbnail preview
    const preview = document.getElementById('thumb-preview');
    if (item && item.thumbnail) {
        preview.src = item.thumbnail;
        preview.classList.add('visible');
    } else {
        preview.classList.remove('visible');
    }

    document.getElementById('post-modal').classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeModal() {
    document.getElementById('post-modal').classList.remove('active');
    document.body.style.overflow = '';
    editingId = null;
}

// ---- Rich Text Editor ----
function execCmd(command, value = null) {
    if (command === 'formatBlock' && value) {
        document.execCommand(command, false, `<${value}>`);
    } else {
        document.execCommand(command, false, value);
    }
    document.getElementById('post-body').focus();
}

// ---- Thumbnail Upload ----
async function handleThumbnailUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
        const res = await fetch(`${API_BASE}/api/admin/upload`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${getToken()}` },
            body: formData,
        });

        if (!res.ok) throw new Error('Upload failed');

        const data = await res.json();
        document.getElementById('post-thumbnail').value = data.url;

        const preview = document.getElementById('thumb-preview');
        preview.src = data.url;
        preview.classList.add('visible');

        showToast('Thumbnail uploaded!', 'success');
    } catch (err) {
        showToast('Upload failed: ' + err.message, 'error');
    }
}

// ---- Save (Create/Update) ----
async function handleSave(e) {
    e.preventDefault();
    const btn = document.getElementById('save-btn');
    btn.textContent = 'Saving...';
    btn.disabled = true;

    const payload = {
        title: document.getElementById('post-title').value,
        excerpt: document.getElementById('post-excerpt').value,
        body: document.getElementById('post-body').innerHTML,
        thumbnail: document.getElementById('post-thumbnail').value,
        category: document.getElementById('post-category').value,
        author: document.getElementById('post-author').value,
        read_time: parseInt(document.getElementById('post-read-time').value) || 5,
        is_published: document.getElementById('post-published').checked,
        is_featured: document.getElementById('post-featured').checked,
        publish_date: document.getElementById('post-publish-date').value || null,
    };

    if (currentContentType === 'events') {
        payload.event_date = document.getElementById('post-event-date').value || null;
        payload.event_location = document.getElementById('post-event-location').value || '';
    }

    try {
        const url = editingId
            ? `${API_BASE}/api/admin/${currentContentType}/${editingId}`
            : `${API_BASE}/api/admin/${currentContentType}`;
        const method = editingId ? 'PUT' : 'POST';

        const res = await fetch(url, {
            method,
            headers: authHeaders(),
            body: JSON.stringify(payload),
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || 'Save failed');
        }

        showToast(editingId ? 'Post updated!' : 'Post created!', 'success');
        closeModal();
        loadContent();
    } catch (err) {
        showToast('Error: ' + err.message, 'error');
    } finally {
        btn.textContent = 'Save Post';
        btn.disabled = false;
    }
}

// ---- Edit Item ----
async function editItem(id) {
    try {
        const res = await fetch(`${API_BASE}/api/admin/${currentContentType}`, {
            headers: authHeaders(),
        });
        const data = await res.json();
        const item = data.items.find(i => i.id === id);
        if (item) {
            openModal(item);
        }
    } catch (err) {
        showToast('Error loading item', 'error');
    }
}

// ---- Delete Item ----
async function deleteItem(id, title) {
    if (!confirm(`Are you sure you want to delete "${title}"?`)) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/${currentContentType}/${id}`, {
            method: 'DELETE',
            headers: authHeaders(),
        });

        if (!res.ok) throw new Error('Delete failed');

        showToast('Post deleted', 'success');
        loadContent();
    } catch (err) {
        showToast('Error: ' + err.message, 'error');
    }
}

// ---- Toast (reuse from main.js or standalone) ----
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    setTimeout(() => toast.classList.remove('show'), 3000);
}
