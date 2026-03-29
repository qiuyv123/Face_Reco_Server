/**
 * 人脸识别通行管理系统 - 前端交互逻辑
 */

// API 基础地址
const API_BASE = 'http://localhost:8000';

// 全局状态
let currentPage = 'dashboard';
let users = [];
let records = [];
let authToken = localStorage.getItem('authToken');
let currentUser = null;

// ===================================
// 初始化和事件监听
// ===================================

document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    initNavigation();
    initTimeDisplay();
    initRefreshButton();
    initLoginForm();
});

// 检查认证状态
function checkAuth() {
    if (!authToken) {
        showLoginPage();
        return;
    }
    
    // 验证 token 是否有效
    fetch(`${API_BASE}/api/me`, {
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
    .then(response => {
        if (!response.ok) {
            logout();
            return;
        }
        return response.json();
    })
    .then(data => {
        if (data) {
            currentUser = data.username;
            hideLoginPage();
            loadDashboard();
        }
    })
    .catch(() => {
        logout();
    });
}

// 显示登录页面
function showLoginPage() {
    document.getElementById('loginPage').classList.add('active');
    document.querySelector('.app-container').style.filter = 'blur(5px)';
}

// 隐藏登录页面
function hideLoginPage() {
    document.getElementById('loginPage').classList.remove('active');
    document.querySelector('.app-container').style.filter = 'none';
}

// 登出
function logout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('authToken');
    showLoginPage();
    showToast('已退出登录', 'info');
}

// 登录表单初始化
function initLoginForm() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
}

// 处理登录
function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    fetch(`${API_BASE}/api/login`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ username, password })
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => { throw new Error(err.detail || '登录失败'); });
        }
        return response.json();
    })
    .then(data => {
        authToken = data.access_token;
        currentUser = data.username;
        localStorage.setItem('authToken', authToken);
        hideLoginPage();
        showToast('登录成功', 'success');
        loadDashboard();
    })
    .catch(error => {
        console.error('登录失败:', error);
        showToast(error.message || '登录失败，请检查用户名和密码', 'error');
    });
}

// 导航初始化
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const page = item.dataset.page;
            switchPage(page);
        });
    });
    
    // 添加退出登录按钮
    addLogoutButton();
}

// 添加退出登录按钮
function addLogoutButton() {
    const sidebarFooter = document.querySelector('.sidebar-footer');
    if (sidebarFooter && !document.getElementById('logoutBtn')) {
        const logoutBtn = document.createElement('button');
        logoutBtn.id = 'logoutBtn';
        logoutBtn.innerHTML = '<i class="fas fa-sign-out-alt"></i> 退出登录';
        logoutBtn.style.cssText = `
            width: 100%;
            padding: 12px 16px;
            background: transparent;
            border: none;
            color: var(--text-secondary);
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 10px;
            border-radius: 10px;
            transition: var(--transition);
            font-size: 14px;
            margin-top: 10px;
        `;
        logoutBtn.onmouseover = function() {
            this.style.background = 'var(--bg-tertiary)';
            this.style.color = 'var(--danger-color)';
        };
        logoutBtn.onmouseout = function() {
            this.style.background = 'transparent';
            this.style.color = 'var(--text-secondary)';
        };
        logoutBtn.onclick = logout;
        sidebarFooter.querySelector('.system-status').after(logoutBtn);
    }
}

// 时间显示
function initTimeDisplay() {
    updateTimeDisplay();
    setInterval(updateTimeDisplay, 1000);
}

function updateTimeDisplay() {
    const now = new Date();
    const timeDisplay = document.getElementById('timeDisplay');
    if (timeDisplay) {
        timeDisplay.textContent = now.toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
    }
}

// 刷新按钮
function initRefreshButton() {
    const refreshBtn = document.getElementById('refreshBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', () => {
            refreshCurrentPage();
        });
    }
}

function switchPage(page) {
    currentPage = page;
    
    // 更新导航状态
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.toggle('active', item.dataset.page === page);
    });
    
    // 更新页面显示
    document.querySelectorAll('.page').forEach(p => {
        p.classList.toggle('active', p.id === `${page}Page`);
    });
    
    // 更新页面标题
    const titles = {
        dashboard: '数据概览',
        users: '用户管理',
        records: '通行记录'
    };
    document.getElementById('pageTitle').textContent = titles[page] || page;
    
    // 加载页面数据
    refreshCurrentPage();
}

function refreshCurrentPage() {
    switch(currentPage) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'users':
            loadUsers();
            break;
        case 'records':
            loadRecords();
            break;
    }
}



async function loadDashboard() {
    try {
        // 加载统计数据
        await Promise.all([
            loadUserStats(),
            loadRecordStats()
        ]);
    } catch (error) {
        console.error('加载仪表板数据失败:', error);
        showToast('加载数据失败', 'error');
    }
}

async function loadUserStats() {
    try {
        const response = await fetch(`${API_BASE}/users/?skip=0&limit=100`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        if (response.ok) {
            users = await response.json();
            document.getElementById('totalUsers').textContent = users.length;
            
            // 更新最近用户列表
            const recentUsersEl = document.getElementById('recentUsers');
            const recentUsers = users.slice(-5).reverse();
            recentUsersEl.innerHTML = recentUsers.map(user => `
                <div class="recent-item">
                    <div class="avatar">${user.name.charAt(0)}</div>
                    <div class="info">
                        <div class="name">${user.name}</div>
                        <div class="meta">ID: ${user.user_id}</div>
                    </div>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('加载用户统计失败:', error);
    }
}

async function loadRecordStats() {
    try {
        const response = await fetch(`${API_BASE}/pass_records/?skip=0&limit=100`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        if (response.ok) {
            records = await response.json();
            document.getElementById('totalRecords').textContent = records.length;
            
            // 计算今日通行
            const today = new Date().toDateString();
            const todayCount = records.filter(r => {
                const recordDate = new Date(r.timestamp).toDateString();
                return recordDate === today;
            }).length;
            document.getElementById('todayRecords').textContent = todayCount;
            
            // 更新最近通行记录
            const recentRecordsEl = document.getElementById('recentRecords');
            const recentRecords = records.slice(-5).reverse();
            recentRecordsEl.innerHTML = recentRecords.map(record => `
                <div class="recent-item">
                    <div class="avatar">${record.location.charAt(0)}</div>
                    <div class="info">
                        <div class="name">${record.location}</div>
                        <div class="meta">用户 ID: ${record.user_id}</div>
                    </div>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('加载通行记录失败:', error);
    }
}

// ===================================
// 用户管理页面
// ===================================

function loadUsers() {
    const tbody = document.getElementById('usersTableBody');
    tbody.innerHTML = `
        <tr class="loading-row">
            <td colspan="5">
                <div class="loading-spinner">
                    <i class="fas fa-spinner fa-spin"></i>
                    加载中...
                </div>
            </td>
        </tr>
    `;
    
    fetch(`${API_BASE}/users/?skip=0&limit=100`, {
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
        .then(response => {
            if (!response.ok) throw new Error('加载失败');
            return response.json();
        })
        .then(data => {
            users = data;
            if (data.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="5" style="text-align: center; padding: 40px; color: var(--text-muted);">
                            暂无用户数据
                        </td>
                    </tr>
                `;
                return;
            }
            
            tbody.innerHTML = data.map(user => `
                <tr>
                    <td>${user.user_id}</td>
                    <td>${user.name}</td>
                    <td style="max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                        ${user.face_vector ? JSON.stringify(user.face_vector).substring(0, 50) + '...' : '-'}
                    </td>
                    <td>${formatDate(user.created_at)}</td>
                    <td>
                        <div class="action-btns">
                            <button class="action-btn edit" onclick="editUser(${user.user_id})" title="编辑">
                                <i class="fas fa-pen"></i>
                            </button>
                            <button class="action-btn delete" onclick="deleteUser(${user.user_id})" title="删除">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `).join('');
        })
        .catch(error => {
            console.error('加载用户列表失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align: center; padding: 40px; color: var(--danger-color);">
                        加载失败，请检查 API 服务是否运行
                    </td>
                </tr>
            `;
            showToast('加载用户列表失败', 'error');
        });
}

function editUser(userId) {
    const user = users.find(u => u.user_id === userId);
    if (!user) return;
    
    document.getElementById('userModalTitle').textContent = '编辑用户';
    document.getElementById('userId').value = user.user_id;
    document.getElementById('userName').value = user.name;
    document.getElementById('userFeature').value = user.face_vector ? JSON.stringify(user.face_vector) : '';
    
    openModal('userModal');
}

function deleteUser(userId) {
    if (!confirm(`确定要删除用户 ID: ${userId} 吗？`)) return;
    
    fetch(`${API_BASE}/users/${userId}`, {
        method: 'DELETE',
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
    .then(response => {
        if (!response.ok) throw new Error('删除失败');
        return response.json();
    })
    .then(() => {
        showToast('用户删除成功', 'success');
        loadUsers();
        loadDashboard();
    })
    .catch(error => {
        console.error('删除用户失败:', error);
        showToast('删除失败', 'error');
    });
}

// 添加用户按钮
document.getElementById('addUserBtn')?.addEventListener('click', () => {
    document.getElementById('userModalTitle').textContent = '添加用户';
    document.getElementById('userId').value = '';
    document.getElementById('userName').value = '';
    document.getElementById('userFeature').value = '';
    openModal('userModal');
});

// 用户表单提交
document.getElementById('userForm')?.addEventListener('submit', (e) => {
    e.preventDefault();
    
    const userId = document.getElementById('userId').value;
    const name = document.getElementById('userName').value;
    const featureStr = document.getElementById('userFeature').value;
    
    let featureVector = null;
    if (featureStr) {
        try {
            featureVector = JSON.parse(featureStr);
        } catch (error) {
            showToast('特征向量格式错误', 'error');
            return;
        }
    }
    
    if (userId) {
        // 更新用户
        fetch(`${API_BASE}/users/${userId}?name=${encodeURIComponent(name)}`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        })
        .then(response => {
            if (!response.ok) throw new Error('更新失败');
            return response.json();
        })
        .then(() => {
            showToast('用户更新成功', 'success');
            closeModal('userModal');
            loadUsers();
            loadDashboard();
        })
        .catch(error => {
            console.error('更新用户失败:', error);
            showToast('更新失败', 'error');
        });
    } else {
        // 创建用户
        fetch(`${API_BASE}/users/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                name: name,
                face_vector: featureVector
            })
        })
        .then(response => {
            if (!response.ok) throw new Error('创建失败');
            return response.json();
        })
        .then(() => {
            showToast('用户创建成功', 'success');
            closeModal('userModal');
            loadUsers();
            loadDashboard();
        })
        .catch(error => {
            console.error('创建用户失败:', error);
            showToast('创建失败，用户 ID 可能已存在', 'error');
        });
    }
});

// ===================================
// 通行记录页面
// ===================================

function loadRecords() {
    const tbody = document.getElementById('recordsTableBody');
    tbody.innerHTML = `
        <tr class="loading-row">
            <td colspan="5">
                <div class="loading-spinner">
                    <i class="fas fa-spinner fa-spin"></i>
                    加载中...
                </div>
            </td>
        </tr>
    `;
    
    fetch(`${API_BASE}/pass_records/?skip=0&limit=100`, {
        headers: {
            'Authorization': `Bearer ${authToken}`
        }
    })
        .then(response => {
            if (!response.ok) throw new Error('加载失败');
            return response.json();
        })
        .then(data => {
            records = data;
            if (data.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="5" style="text-align: center; padding: 40px; color: var(--text-muted);">
                            暂无通行记录
                        </td>
                    </tr>
                `;
                return;
            }
            
            tbody.innerHTML = data.map(record => `
                <tr>
                    <td>${record.id}</td>
                    <td>${record.user_id}</td>
                    <td>${record.location}</td>
                    <td>${formatDate(record.timestamp)}</td>
                    <td>
                        <div class="action-btns">
                            <button class="action-btn delete" onclick="deleteRecord(${record.id})" title="删除">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </td>
                </tr>
            `).join('');
        })
        .catch(error => {
            console.error('加载通行记录失败:', error);
            tbody.innerHTML = `
                <tr>
                    <td colspan="5" style="text-align: center; padding: 40px; color: var(--danger-color);">
                        加载失败，请检查 API 服务是否运行
                    </td>
                </tr>
            `;
            showToast('加载通行记录失败', 'error');
        });
}

function deleteRecord(recordId) {
    if (!confirm(`确定要删除通行记录 ID: ${recordId} 吗？`)) return;
    
    // 注意：当前 API 可能没有删除记录的接口，这里仅做示例
    showToast('删除功能开发中', 'info');
}

// 添加记录按钮
document.getElementById('addRecordBtn')?.addEventListener('click', () => {
    // 设置默认时间为当前时间
    const now = new Date();
    const localTime = new Date(now.getTime() - now.getTimezoneOffset() * 60000)
        .toISOString().slice(0, 16);
    document.getElementById('recordTimestamp').value = localTime;
    document.getElementById('recordUserId').value = '';
    document.getElementById('recordLocation').value = '';
    openModal('recordModal');
});

// 记录表单提交
document.getElementById('recordForm')?.addEventListener('submit', (e) => {
    e.preventDefault();
    
    const userId = parseInt(document.getElementById('recordUserId').value);
    const location = document.getElementById('recordLocation').value;
    const timestamp = document.getElementById('recordTimestamp').value;
    
    fetch(`${API_BASE}/pass_records/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({
            user_id: userId,
            location: location,
            timestamp: timestamp
        })
    })
    .then(response => {
        if (!response.ok) throw new Error('创建失败');
        return response.json();
    })
    .then(() => {
        showToast('通行记录创建成功', 'success');
        closeModal('recordModal');
        loadRecords();
        loadDashboard();
    })
    .catch(error => {
        console.error('创建通行记录失败:', error);
        showToast('创建失败', 'error');
    });
});

// 导出按钮
document.getElementById('exportBtn')?.addEventListener('click', () => {
    const csvContent = [
        ['ID', '用户 ID', '位置', '时间'],
        ...records.map(r => [r.id, r.user_id, r.location, r.timestamp])
    ].map(row => row.join(',')).join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `pass_records_${new Date().toISOString().slice(0, 10)}.csv`;
    link.click();
    
    showToast('导出成功', 'success');
});

// ===================================
// 模态框控制
// ===================================

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
    }
}

// 关闭按钮事件
document.getElementById('closeUserModal')?.addEventListener('click', () => {
    closeModal('userModal');
});

document.getElementById('closeRecordModal')?.addEventListener('click', () => {
    closeModal('recordModal');
});

// 取消按钮事件
document.getElementById('cancelUserBtn')?.addEventListener('click', () => {
    closeModal('userModal');
});

document.getElementById('cancelRecordBtn')?.addEventListener('click', () => {
    closeModal('recordModal');
});

// 点击遮罩层关闭
document.querySelectorAll('.modal-overlay')?.forEach(overlay => {
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) {
            closeModal(e.target.closest('.modal').id);
        }
    });
});

// ===================================
// 搜索功能
// ===================================

document.getElementById('userSearch')?.addEventListener('input', (e) => {
    const searchTerm = e.target.value.toLowerCase();
    const rows = document.querySelectorAll('#usersTableBody tr');
    
    rows.forEach(row => {
        if (row.classList.contains('loading-row')) return;
        
        const name = row.cells[1]?.textContent.toLowerCase() || '';
        const id = row.cells[0]?.textContent.toLowerCase() || '';
        
        if (name.includes(searchTerm) || id.includes(searchTerm)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
});

// ===================================
// 工具函数
// ===================================

function formatDate(dateStr) {
    if (!dateStr) return '-';
    const date = new Date(dateStr);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        info: 'fa-info-circle'
    };
    
    toast.innerHTML = `
        <i class="fas ${icons[type] || icons.info}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    // 3 秒后自动移除
    setTimeout(() => {
        toast.style.animation = 'toastIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}
