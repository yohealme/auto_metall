// Главный JavaScript для работы с формами Document Service

// API URLs (будут получены из HTML)
let DOCUMENT_SERVICE_URL = '';
let DATA_SERVICE_URL = '';

// Состояние приложения
const appState = {
    items: [createEmptyItem()],
    isGenerating: false
};

// Создание пустого товара
function createEmptyItem() {
    return {
        name: '',
        OKPO_code: '',
        weight_brutto: 0,
        clogging: 0,
        weight_netto: 0,
        price: 0,
        summa: 0
    };
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    // Получаем URL сервисов из data-атрибутов
    DOCUMENT_SERVICE_URL = document.body.dataset.documentServiceUrl || 'http://192.168.1.112:8001';
    DATA_SERVICE_URL = document.body.dataset.dataServiceUrl || 'http://192.168.1.112:8100';
    
    initializeApp();
});

// Инициализация приложения
function initializeApp() {
    renderItemsTable();
    attachEventListeners();
    loadFromLocalStorage();
}

// Подключение обработчиков событий
function attachEventListeners() {
    // Кнопка добавления товара
    document.getElementById('addItemBtn').addEventListener('click', addItem);
    
    // Форма генерации документа
    document.getElementById('psaForm').addEventListener('submit', handleFormSubmit);
    
    // Автосохранение в localStorage при изменении полей
    const formInputs = document.querySelectorAll('#psaForm input, #psaForm select');
    formInputs.forEach(input => {
        input.addEventListener('change', saveToLocalStorage);
    });
}

// Отрисовка таблицы товаров
function renderItemsTable() {
    const tbody = document.getElementById('itemsTableBody');
    tbody.innerHTML = '';
    
    appState.items.forEach((item, index) => {
        const row = createItemRow(item, index);
        tbody.appendChild(row);
    });
    
    updateTotals();
}

// Создание строки товара
function createItemRow(item, index) {
    const tr = document.createElement('tr');
    tr.innerHTML = `
        <td>
            <input type="text" class="form-control form-control-sm" 
                   value="${item.name}" 
                   onchange="updateItem(${index}, 'name', this.value)">
        </td>
        <td>
            <input type="text" class="form-control form-control-sm" 
                   value="${item.OKPO_code}" 
                   onchange="updateItem(${index}, 'OKPO_code', this.value)">
        </td>
        <td>
            <input type="number" step="0.01" class="form-control form-control-sm" 
                   value="${item.weight_brutto}" 
                   onchange="updateItem(${index}, 'weight_brutto', parseFloat(this.value) || 0)">
        </td>
        <td>
            <input type="number" step="0.01" class="form-control form-control-sm" 
                   value="${item.clogging}" 
                   onchange="updateItem(${index}, 'clogging', parseFloat(this.value) || 0)">
        </td>
        <td>
            <input type="number" step="0.01" class="form-control form-control-sm" 
                   value="${item.weight_netto}" 
                   onchange="updateItem(${index}, 'weight_netto', parseFloat(this.value) || 0)">
        </td>
        <td>
            <input type="number" step="0.01" class="form-control form-control-sm" 
                   value="${item.price}" 
                   onchange="updateItem(${index}, 'price', parseFloat(this.value) || 0)">
        </td>
        <td>
            <input type="number" step="0.01" class="form-control form-control-sm" 
                   value="${item.summa}" readonly>
        </td>
        <td class="text-center">
            <button type="button" class="btn btn-danger btn-sm" 
                    onclick="removeItem(${index})" 
                    ${appState.items.length === 1 ? 'disabled' : ''}>
                ✕
            </button>
        </td>
    `;
    return tr;
}

// Добавление нового товара
function addItem() {
    appState.items.push(createEmptyItem());
    renderItemsTable();
    saveToLocalStorage();
}

// Удаление товара
function removeItem(index) {
    if (appState.items.length > 1) {
        appState.items.splice(index, 1);
        renderItemsTable();
        saveToLocalStorage();
    }
}

// Обновление товара
function updateItem(index, field, value) {
    appState.items[index][field] = value;
    
    // Автоматический расчет суммы
    if (field === 'weight_netto' || field === 'price') {
        const item = appState.items[index];
        item.summa = parseFloat((item.weight_netto * item.price).toFixed(2));
    }
    
    renderItemsTable();
    saveToLocalStorage();
}

// Обновление итогов
function updateTotals() {
    const totalNetto = appState.items.reduce((sum, item) => sum + item.weight_netto, 0);
    const totalSumma = appState.items.reduce((sum, item) => sum + item.summa, 0);
    
    document.getElementById('totalNetto').textContent = totalNetto.toFixed(2);
    document.getElementById('totalSumma').textContent = totalSumma.toFixed(2);
}

// Обработка отправки формы
async function handleFormSubmit(event) {
    event.preventDefault();
    
    if (appState.isGenerating) return;
    
    // Сбор данных формы
    const formData = collectFormData();
    
    // Валидация
    if (!validateFormData(formData)) {
        return;
    }
    
    // Генерация документа
    await generateDocument(formData);
}

// Сбор данных формы
function collectFormData() {
    return {
        akt_number: parseInt(document.getElementById('aktNumber').value),
        date: document.getElementById('date').value,
        recipient_name: document.getElementById('recipientName').value,
        recipient_INN: parseInt(document.getElementById('recipientINN').value),
        deliverer_name: document.getElementById('delivererName').value,
        deliverer_INN: parseInt(document.getElementById('delivererINN').value),
        deliverer_bank: document.getElementById('delivererBank').value,
        deliverer_IND: document.getElementById('delivererIND').value,
        car: document.getElementById('car').value,
        base: document.getElementById('base').value || 'договор',
        items: appState.items
    };
}

// Валидация данных формы
function validateFormData(data) {
    // Проверка обязательных полей
    if (!data.akt_number) {
        showAlert('Пожалуйста, укажите номер акта', 'danger');
        return false;
    }
    
    if (!data.recipient_INN) {
        showAlert('Пожалуйста, укажите ИНН получателя', 'danger');
        return false;
    }
    
    if (!data.deliverer_INN) {
        showAlert('Пожалуйста, укажите ИНН поставщика', 'danger');
        return false;
    }
    
    // Проверка товаров
    if (data.items.length === 0) {
        showAlert('Добавьте хотя бы один товар', 'danger');
        return false;
    }
    
    // Проверка, что есть хотя бы один заполненный товар
    const hasValidItem = data.items.some(item => item.name || item.weight_netto > 0);
    if (!hasValidItem) {
        showAlert('Заполните информацию о товарах', 'danger');
        return false;
    }
    
    return true;
}

// Генерация документа
async function generateDocument(data) {
    const generateBtn = document.getElementById('generateBtn');
    const spinner = document.getElementById('loadingSpinner');
    
    try {
        // Показываем индикатор загрузки
        appState.isGenerating = true;
        generateBtn.disabled = true;
        spinner.classList.remove('d-none');
        
        // Шаг 1: Сохраняем данные в data-service
        showAlert('Сохранение данных в БД...', 'info');
        
        const dataResponse = await fetch(`${DATA_SERVICE_URL}/api/psa`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (!dataResponse.ok) {
            const error = await dataResponse.json();
            throw new Error(`Ошибка сохранения в БД: ${error.detail || 'Неизвестная ошибка'}`);
        }
        
        const dataResult = await dataResponse.json();
        console.log('Данные сохранены в БД:', dataResult);
        showAlert(`✅ Данные сохранены: ${dataResult.records_created} записей`, 'success');
        
        // Шаг 2: Генерируем документ через document-service
        showAlert('Генерация документа...', 'info');
        
        const docResponse = await fetch(`${DOCUMENT_SERVICE_URL}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (!docResponse.ok) {
            const error = await docResponse.json();
            throw new Error(`Ошибка генерации документа: ${error.detail || 'Неизвестная ошибка'}`);
        }
        
        // Получаем файл
        const blob = await docResponse.blob();
        const filename = getFilenameFromResponse(docResponse) || `akt_${data.akt_number}.docx`;
        
        // Скачиваем файл
        downloadFile(blob, filename);
        
        showAlert('✅ Документ успешно сгенерирован и сохранен!', 'success');
        
    } catch (error) {
        console.error('Ошибка:', error);
        showAlert(`❌ Ошибка: ${error.message}`, 'danger');
    } finally {
        // Скрываем индикатор загрузки
        appState.isGenerating = false;
        generateBtn.disabled = false;
        spinner.classList.add('d-none');
    }
}

// Получение имени файла из заголовков ответа
function getFilenameFromResponse(response) {
    const disposition = response.headers.get('Content-Disposition');
    if (disposition && disposition.includes('filename=')) {
        const matches = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(disposition);
        if (matches != null && matches[1]) {
            return matches[1].replace(/['"]/g, '');
        }
    }
    return null;
}

// Скачивание файла
function downloadFile(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}

// Показ уведомления
function showAlert(message, type = 'info') {
    const alertContainer = document.getElementById('alertContainer');
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    
    alertContainer.appendChild(alert);
    
    // Автоматическое удаление через 5 секунд
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

// Сохранение в localStorage
function saveToLocalStorage() {
    try {
        const formData = {
            akt_number: document.getElementById('aktNumber').value,
            date: document.getElementById('date').value,
            recipient_name: document.getElementById('recipientName').value,
            recipient_INN: document.getElementById('recipientINN').value,
            deliverer_name: document.getElementById('delivererName').value,
            deliverer_INN: document.getElementById('delivererINN').value,
            deliverer_bank: document.getElementById('delivererBank').value,
            deliverer_IND: document.getElementById('delivererIND').value,
            car: document.getElementById('car').value,
            base: document.getElementById('base').value,
            items: appState.items
        };
        
        localStorage.setItem('psaFormData', JSON.stringify(formData));
    } catch (error) {
        console.error('Ошибка сохранения в localStorage:', error);
    }
}

// Загрузка из localStorage
function loadFromLocalStorage() {
    try {
        const savedData = localStorage.getItem('psaFormData');
        if (savedData) {
            const formData = JSON.parse(savedData);
            
            // Восстанавливаем поля формы
            document.getElementById('aktNumber').value = formData.akt_number || '';
            document.getElementById('date').value = formData.date || '';
            
            // Получатель: восстанавливаем только если сохраненные значения отличаются от дефолтных
            const defaultRecipientName = 'ИП "Пучков А.В"';
            const defaultRecipientINN = '502203063564';
            
            if (formData.recipient_name && formData.recipient_name !== defaultRecipientName) {
                document.getElementById('recipientName').value = formData.recipient_name;
            }
            if (formData.recipient_INN && formData.recipient_INN !== defaultRecipientINN) {
                document.getElementById('recipientINN').value = formData.recipient_INN;
            }
            
            // Поставщик: восстанавливаем как обычно
            document.getElementById('delivererName').value = formData.deliverer_name || '';
            document.getElementById('delivererINN').value = formData.deliverer_INN || '';
            document.getElementById('delivererBank').value = formData.deliverer_bank || '';
            document.getElementById('delivererIND').value = formData.deliverer_IND || '';
            document.getElementById('car').value = formData.car || '';
            document.getElementById('base').value = formData.base || 'договор';
            
            // Восстанавливаем товары
            if (formData.items && formData.items.length > 0) {
                appState.items = formData.items;
                renderItemsTable();
            }
        }
    } catch (error) {
        console.error('Ошибка загрузки из localStorage:', error);
    }
}

// Очистка формы
function clearForm() {
    if (confirm('Вы уверены, что хотите очистить форму?')) {
        document.getElementById('psaForm').reset();
        appState.items = [createEmptyItem()];
        renderItemsTable();
        localStorage.removeItem('psaFormData');
        showAlert('Форма очищена', 'info');
    }
}

// Форматирование текущей даты
function setCurrentDate() {
    const today = new Date();
    const day = String(today.getDate()).padStart(2, '0');
    const month = String(today.getMonth() + 1).padStart(2, '0');
    const year = today.getFullYear();
    document.getElementById('date').value = `${day}.${month}.${year}`;
    saveToLocalStorage();
}

