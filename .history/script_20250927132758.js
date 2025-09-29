// Global variables
let workOrders = [];
let materials = [];
let selectedOrderIds = [];

// API Base URL
const API_BASE = '/api';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

async function initializeApp() {
    showLoading();
    try {
        await loadMaterials();
        await loadWorkOrders();
        showPage('orders');
    } catch (error) {
        showToast('خطأ في تحميل البيانات: ' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// Page Management
function showPage(pageId) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    
    // Show selected page
    document.getElementById(pageId + '-page').classList.add('active');
    
    // Update navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    
    if (pageId === 'orders') {
        document.querySelector('[onclick="showPage(\'orders\')"]').classList.add('active');
        loadWorkOrders();
    } else if (pageId === 'materials') {
        document.querySelector('[onclick="showPage(\'materials\')"]').classList.add('active');
        loadMaterials();
        displayMaterials();
    }
}

// Loading Management
function showLoading() {
    document.getElementById('loading').classList.add('show');
}

function hideLoading() {
    document.getElementById('loading').classList.remove('show');
}

// Toast Notifications
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    toastContainer.appendChild(toast);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// Work Orders Management
async function loadWorkOrders() {
    try {
        const response = await fetch(`${API_BASE}/work-orders`);
        if (!response.ok) throw new Error('فشل في تحميل أوامر التشغيل');
        
        workOrders = await response.json();
        displayWorkOrders();
    } catch (error) {
        showToast('خطأ في تحميل أوامر التشغيل: ' + error.message, 'error');
    }
}

function displayWorkOrders() {
    const tbody = document.getElementById('orders-tbody');
    tbody.innerHTML = '';
    
    if (workOrders.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; padding: 2rem;">لا توجد أوامر تشغيل</td></tr>';
        return;
    }
    
    workOrders.forEach(order => {
        const row = document.createElement('tr');
        const createdDate = new Date(order.created_at).toLocaleDateString('ar-EG');
        
        row.innerHTML = `
            <td>
                <input type="checkbox" value="${order.id}" onchange="updateSelectedOrders()">
            </td>
            <td>${order.order_number}</td>
            <td>${order.client_name}</td>
            <td>${order.salesperson_name || '-'}</td>
            <td>${order.total_sheets}</td>
            <td>${createdDate}</td>
            <td>
                <button class="btn btn-secondary" onclick="viewOrder(${order.id})" style="padding: 0.25rem 0.5rem; font-size: 0.8rem;">عرض</button>
                <button class="btn btn-danger" onclick="deleteOrder(${order.id})" style="padding: 0.25rem 0.5rem; font-size: 0.8rem;">حذف</button>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

function updateSelectedOrders() {
    const checkboxes = document.querySelectorAll('#orders-tbody input[type="checkbox"]:checked');
    selectedOrderIds = Array.from(checkboxes).map(cb => parseInt(cb.value));
}

function toggleSelectAll() {
    const selectAllCheckbox = document.getElementById('select-all');
    const orderCheckboxes = document.querySelectorAll('#orders-tbody input[type="checkbox"]');
    
    orderCheckboxes.forEach(checkbox => {
        checkbox.checked = selectAllCheckbox.checked;
    });
    
    updateSelectedOrders();
}

async function deleteOrder(orderId) {
    if (!confirm('هل أنت متأكد من حذف هذا الأمر؟')) return;
    
    try {
        const response = await fetch(`${API_BASE}/work-orders/${orderId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) throw new Error('فشل في حذف الأمر');
        
        showToast('تم حذف الأمر بنجاح', 'success');
        loadWorkOrders();
    } catch (error) {
        showToast('خطأ في حذف الأمر: ' + error.message, 'error');
    }
}

function viewOrder(orderId) {
    const order = workOrders.find(o => o.id === orderId);
    if (!order) return;
    
    alert(`تفاصيل الأمر:\nرقم الأمر: ${order.order_number}\nالعميل: ${order.client_name}\nالمندوب: ${order.salesperson_name || '-'}\nعدد الورق الإجمالي: ${order.total_sheets}\nعدد الورق بالماعون: ${order.sheets_per_container || 0}\nعدد القطع: ${order.pieces_count || 0}`);
}

// Create Order Modal Management
function showCreateOrderModal() {
    loadMaterialsForSelection();
    document.getElementById('create-order-modal').style.display = 'block';
}

function closeCreateOrderModal() {
    document.getElementById('create-order-modal').style.display = 'none';
    document.getElementById('create-order-form').reset();
}

async function loadMaterialsForSelection() {
    const container = document.getElementById('materials-selection');
    container.innerHTML = '';
    
    if (materials.length === 0) {
        await loadMaterials();
    }
    
    materials.forEach(material => {
        const div = document.createElement('div');
        div.className = 'material-checkbox';
        div.innerHTML = `
            <input type="checkbox" id="material-${material.id}" value="${material.name}">
            <label for="material-${material.id}">${material.name}</label>
        `;
        container.appendChild(div);
    });
}

async function saveNewOrder() {
    const form = document.getElementById('create-order-form');
    const formData = new FormData(form);
    
    // Get selected materials
    const selectedMaterials = [];
    document.querySelectorAll('#materials-selection input[type="checkbox"]:checked').forEach(cb => {
        selectedMaterials.push(cb.value);
    });
    
    const orderData = {
        order_number: formData.get('order_number'),
        client_name: formData.get('client_name'),
        salesperson_name: formData.get('salesperson_name') || '',
        sheets_per_container: parseFloat(formData.get('sheets_per_container')) || 0,
        total_sheets: parseInt(formData.get('total_sheets')),
        pieces_count: parseInt(formData.get('pieces_count')) || 0,
        materials: selectedMaterials
    };
    
    try {
        showLoading();
        const response = await fetch(`${API_BASE}/work-orders`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(orderData)
        });
        
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.error || 'فشل في إنشاء الأمر');
        }
        
        showToast('تم إنشاء الأمر بنجاح', 'success');
        closeCreateOrderModal();
        loadWorkOrders();
    } catch (error) {
        showToast('خطأ في إنشاء الأمر: ' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// Materials Management
async function loadMaterials() {
    try {
        const response = await fetch(`${API_BASE}/materials`);
        if (!response.ok) throw new Error('فشل في تحميل الخامات');
        
        materials = await response.json();
        
        // If no materials exist, initialize defaults
        if (materials.length === 0) {
            await initializeDefaultMaterials();
        }
    } catch (error) {
        showToast('خطأ في تحميل الخامات: ' + error.message, 'error');
    }
}

function displayMaterials() {
    const grid = document.getElementById('materials-grid');
    grid.innerHTML = '';
    
    if (materials.length === 0) {
        grid.innerHTML = '<p style="text-align: center; grid-column: 1/-1;">لا توجد خامات</p>';
        return;
    }
    
    // Group materials by category
    const categories = {
        'paper': 'الورق',
        'cardboard': 'الكرتون',
        'printing': 'الطباعة',
        'other': 'أخرى'
    };
    
    Object.keys(categories).forEach(category => {
        const categoryMaterials = materials.filter(m => m.category === category);
        
        if (categoryMaterials.length > 0) {
            categoryMaterials.forEach(material => {
                const card = document.createElement('div');
                card.className = 'material-card';
                card.innerHTML = `
                    <span class="material-category">${categories[category]}</span>
                    <h3>${material.name}</h3>
                    <input type="number" 
                           class="price-input" 
                           value="${material.price}" 
                           step="0.01" 
                           min="0"
                           data-material-id="${material.id}"
                           onchange="updateMaterialPrice(${material.id}, this.value)">
                    <small style="color: #7f8c8d; margin-top: 0.5rem; display: block;">
                        نوع الحساب: ${getMutiplierTypeText(material.multiplier_type)}
                    </small>
                `;
                grid.appendChild(card);
            });
        }
    });
}

function getMutiplierTypeText(type) {
    const types = {
        'container': 'مضروب في عدد الورق بالماعون',
        'total': 'مضروب في عدد الورق الإجمالي',
        'formula': 'معادلة خاصة',
        'fixed': 'سعر ثابت'
    };
    return types[type] || type;
}

async function updateMaterialPrice(materialId, newPrice) {
    try {
        const response = await fetch(`${API_BASE}/materials/${materialId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ price: parseFloat(newPrice) })
        });
        
        if (!response.ok) throw new Error('فشل في تحديث السعر');
        
        // Update local data
        const material = materials.find(m => m.id === materialId);
        if (material) {
            material.price = parseFloat(newPrice);
        }
        
        showToast('تم تحديث السعر', 'success');
    } catch (error) {
        showToast('خطأ في تحديث السعر: ' + error.message, 'error');
        // Revert the input value
        const input = document.querySelector(`[data-material-id="${materialId}"]`);
        const material = materials.find(m => m.id === materialId);
        if (input && material) {
            input.value = material.price;
        }
    }
}

async function initializeDefaultMaterials() {
    try {
        showLoading();
        const response = await fetch(`${API_BASE}/materials/initialize`, {
            method: 'POST'
        });
        
        if (!response.ok) throw new Error('فشل في تهيئة الخامات الافتراضية');
        
        showToast('تم تهيئة الخامات الافتراضية بنجاح', 'success');
        await loadMaterials();
        displayMaterials();
    } catch (error) {
        showToast('خطأ في تهيئة الخامات: ' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

async function saveMaterialPrices() {
    showToast('تم حفظ جميع التغييرات', 'success');
}

// Calculation Management
async function calculateSelectedOrders() {
    if (selectedOrderIds.length === 0) {
        showToast('يرجى اختيار أوامر التشغيل أولاً', 'warning');
        return;
    }
    
    try {
        showLoading();
        const response = await fetch(`${API_BASE}/calculate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ order_ids: selectedOrderIds })
        });
        
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.error || 'فشل في حساب التكلفة');
        }
        
        displayResults(result);
        showPage('results');
    } catch (error) {
        showToast('خطأ في حساب التكلفة: ' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

function displayResults(results) {
    const container = document.getElementById('results-container');
    container.innerHTML = '';
    
    // Display each order's breakdown
    results.order_details.forEach(order => {
        const orderDiv = document.createElement('div');
        orderDiv.className = 'order-result';
        
        let materialsHtml = '';
        if (order.materials && order.materials.length > 0) {
            materialsHtml = `
                <div class="materials-breakdown">
                    ${order.materials.map(material => `
                        <div class="material-item">
                            <span>${material.name}</span>
                            <span>${material.cost.toFixed(2)} جنيه</span>
                        </div>
                    `).join('')}
                </div>
            `;
        }
        
        orderDiv.innerHTML = `
            <h3>أمر رقم: ${order.order_number} - ${order.client_name}</h3>
            ${materialsHtml}
            <div style="text-align: left; font-weight: bold; color: #27ae60; font-size: 1.1rem;">
                إجمالي الأمر: ${order.total_cost.toFixed(2)} جنيه
            </div>
        `;
        
        container.appendChild(orderDiv);
    });
    
    // Display total cost
    const totalDiv = document.createElement('div');
    totalDiv.className = 'total-cost';
    totalDiv.innerHTML = `
        <h2>الإجمالي النهائي: ${results.total_cost.toFixed(2)} جنيه</h2>
    `;
    container.appendChild(totalDiv);
}

function printResults() {
    window.print();
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('create-order-modal');
    if (event.target === modal) {
        closeCreateOrderModal();
    }
}

