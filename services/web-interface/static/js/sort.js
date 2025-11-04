// JavaScript для функциональности актов сортировки

// Состояние приложения сортировки
const sortState = {
    unprocessedRecords: [],
    sortActs: [],
    isGenerating: false
};

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    initializeSortTab();
});

// Инициализация вкладки сортировки
function initializeSortTab() {
    // Устанавливаем сегодняшнюю дату по умолчанию
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('sortDate').value = today;
    
    // Настройка drag-and-drop для правой зоны
    const sortZone = document.getElementById('sortActsZone');
    
    sortZone.addEventListener('dragover', handleDragOver);
    sortZone.addEventListener('dragleave', handleDragLeave);
    sortZone.addEventListener('drop', handleDrop);
}

// Загрузка непереработанных записей
async function loadUnprocessedRecords() {
    const dateInput = document.getElementById('sortDate').value;
    
    if (!dateInput) {
        showAlert('Пожалуйста, выберите дату', 'danger');
        return;
    }
    
    try {
        showAlert('Загрузка записей...', 'info');
        
        const response = await fetch(
            `${DATA_SERVICE_URL}/api/records/unprocessed?date=${dateInput}`
        );
        
        if (!response.ok) {
            throw new Error('Ошибка загрузки записей');
        }
        
        const data = await response.json();
        sortState.unprocessedRecords = data.records || [];
        
        renderUnprocessedRecords();
        showAlert(`✅ Загружено ${sortState.unprocessedRecords.length} записей`, 'success');
        
    } catch (error) {
        console.error('Ошибка:', error);
        showAlert(`❌ Ошибка: ${error.message}`, 'danger');
    }
}

// Отрисовка непереработанных записей
function renderUnprocessedRecords() {
    const zone = document.getElementById('unprocessedZone');
    const countBadge = document.getElementById('unprocessedCount');
    
    countBadge.textContent = sortState.unprocessedRecords.length;
    
    if (sortState.unprocessedRecords.length === 0) {
        zone.innerHTML = `
            <div class="text-center text-muted p-4">
                <p>Нет непереработанных записей на выбранную дату</p>
            </div>
        `;
        return;
    }
    
    zone.innerHTML = '';
    
    sortState.unprocessedRecords.forEach((record, index) => {
        const card = createRecordCard(record, index);
        zone.appendChild(card);
    });
}

// Создание карточки записи
function createRecordCard(record, index) {
    const card = document.createElement('div');
    card.className = 'record-card';
    card.draggable = true;
    card.dataset.index = index;
    
    card.innerHTML = `
        <div class="record-card-header">
            <span class="record-card-title">ПСА №${record.akt_psa_number}</span>
            <span class="badge bg-secondary">${record.weight_netto} тн</span>
        </div>
        <div class="record-card-body">
            <div><strong>Материал:</strong> ${record.name}</div>
            <div><small class="text-muted">ID: ${record.id}</small></div>
        </div>
    `;
    
    // Drag events
    card.addEventListener('dragstart', handleDragStart);
    card.addEventListener('dragend', handleDragEnd);
    
    return card;
}

// Обработчик начала перетаскивания
function handleDragStart(e) {
    e.target.classList.add('dragging');
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/html', e.target.innerHTML);
    e.dataTransfer.setData('recordIndex', e.target.dataset.index);
}

// Обработчик окончания перетаскивания
function handleDragEnd(e) {
    e.target.classList.remove('dragging');
}

// Обработчик перетаскивания над зоной
function handleDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    
    e.dataTransfer.dropEffect = 'move';
    e.currentTarget.classList.add('drag-over');
    
    return false;
}

// Обработчик покидания зоны
function handleDragLeave(e) {
    e.currentTarget.classList.remove('drag-over');
}

// Обработчик сброса в зону
function handleDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    e.preventDefault();
    e.currentTarget.classList.remove('drag-over');
    
    const recordIndex = parseInt(e.dataTransfer.getData('recordIndex'), 10);
    const record = sortState.unprocessedRecords[recordIndex];
    
    console.log('Drop event:', { recordIndex, record, total: sortState.unprocessedRecords.length });
    
    if (record) {
        addSortAct(record);
    } else {
        console.error('Record not found at index:', recordIndex);
    }
    
    return false;
}

// Добавление акта сортировки
function addSortAct(record) {
    // Создаем уникальный ключ: akt_psa_number + name
    const recordKey = `${record.akt_psa_number}_${record.name}`;
    
    // Проверяем, не добавлена ли уже эта запись
    const exists = sortState.sortActs.find(act => act.recordKey === recordKey);
    if (exists) {
        showAlert('Эта запись уже добавлена', 'warning');
        return;
    }
    
    // Создаем новый акт сортировки
    const sortAct = {
        recordKey: recordKey,
        akt_psa: record.akt_psa_number,
        date_psa: record.akt_psa_date || '',
        date_sort: new Date().toISOString().split('T')[0].split('-').reverse().join('.'),
        org_name: '',
        site_manager: '',
        worker: '',
        waste_metal: record.name,
        weight_waste_metal: record.weight_netto,
        new_metal: [
            { name_metal: '', weight_metall: 0 }
        ]
    };
    
    sortState.sortActs.push(sortAct);
    renderSortActs();
    updateSortActsCount();
    showAlert(`✅ Добавлен акт для ПСА №${record.akt_psa_number}`, 'success');
}

// Отрисовка актов сортировки
function renderSortActs() {
    const zone = document.getElementById('sortActsZone');
    
    if (sortState.sortActs.length === 0) {
        zone.innerHTML = `
            <div class="text-center text-muted p-4">
                <p>Перетащите записи сюда для создания актов сортировки</p>
            </div>
        `;
        return;
    }
    
    zone.innerHTML = '';
    
    sortState.sortActs.forEach((act, index) => {
        const card = createSortActCard(act, index);
        zone.appendChild(card);
    });
}

// Создание карточки акта сортировки
function createSortActCard(act, index) {
    const card = document.createElement('div');
    card.className = 'sort-act-card';
    
    let metalsRows = '';
    act.new_metal.forEach((metal, metalIndex) => {
        metalsRows += `
            <tr>
                <td>
                    <input type="text" class="form-control form-control-sm" 
                           value="${metal.name_metal}"
                           onchange="updateMetal(${index}, ${metalIndex}, 'name_metal', this.value)">
                </td>
                <td>
                    <input type="number" step="0.01" class="form-control form-control-sm" 
                           value="${metal.weight_metall}"
                           onchange="updateMetal(${index}, ${metalIndex}, 'weight_metall', parseFloat(this.value) || 0)">
                </td>
                <td class="text-center">
                    <button type="button" class="btn btn-danger btn-sm" 
                            onclick="removeMetal(${index}, ${metalIndex})"
                            ${act.new_metal.length === 1 ? 'disabled' : ''}>
                        ✕
                    </button>
                </td>
            </tr>
        `;
    });
    
    card.innerHTML = `
        <div class="sort-act-header">
            <span class="sort-act-title">Акт сортировки ПСА №${act.akt_psa}</span>
            <button type="button" class="btn btn-danger btn-sm" onclick="removeSortAct(${index})">
                Удалить
            </button>
        </div>
        
        <div class="row g-2">
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Дата сортировки</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${act.date_sort}"
                           onchange="updateSortAct(${index}, 'date_sort', this.value)">
                </div>
            </div>
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Организация</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${act.org_name}"
                           placeholder="Название организации"
                           onchange="updateSortAct(${index}, 'org_name', this.value)">
                </div>
            </div>
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Начальник площадки</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${act.site_manager}"
                           placeholder="ФИО"
                           onchange="updateSortAct(${index}, 'site_manager', this.value)">
                </div>
            </div>
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Работник</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${act.worker}"
                           placeholder="ФИО"
                           onchange="updateSortAct(${index}, 'worker', this.value)">
                </div>
            </div>
        </div>
        
        <div class="mt-3">
            <div class="d-flex justify-content-between align-items-center mb-2">
                <label class="mb-0"><strong>Отходы:</strong> ${act.waste_metal} (${act.weight_waste_metal} тн)</label>
                <button type="button" class="btn btn-primary btn-sm" onclick="addMetal(${index})">
                    + Добавить металл
                </button>
            </div>
            
            <table class="metals-table">
                <thead>
                    <tr>
                        <th>Название металла</th>
                        <th width="120">Вес (тн)</th>
                        <th width="50"></th>
                    </tr>
                </thead>
                <tbody>
                    ${metalsRows}
                </tbody>
            </table>
            
            <div class="mt-2 text-end">
                <small class="text-muted">
                    Итого отсортировано: <strong>${calculateTotalMetalWeight(act)} тн</strong>
                    ${validateWeights(act)}
                </small>
            </div>
        </div>
    `;
    
    return card;
}

// Обновление акта сортировки
function updateSortAct(index, field, value) {
    sortState.sortActs[index][field] = value;
}

// Добавление металла
function addMetal(actIndex) {
    sortState.sortActs[actIndex].new_metal.push({
        name_metal: '',
        weight_metall: 0
    });
    renderSortActs();
}

// Удаление металла
function removeMetal(actIndex, metalIndex) {
    if (sortState.sortActs[actIndex].new_metal.length > 1) {
        sortState.sortActs[actIndex].new_metal.splice(metalIndex, 1);
        renderSortActs();
    }
}

// Обновление металла
function updateMetal(actIndex, metalIndex, field, value) {
    sortState.sortActs[actIndex].new_metal[metalIndex][field] = value;
    renderSortActs();
}

// Удаление акта сортировки
function removeSortAct(index) {
    if (confirm('Вы уверены, что хотите удалить этот акт?')) {
        sortState.sortActs.splice(index, 1);
        renderSortActs();
        updateSortActsCount();
    }
}

// Расчет суммарного веса металлов
function calculateTotalMetalWeight(act) {
    const total = act.new_metal.reduce((sum, metal) => sum + (parseFloat(metal.weight_metall) || 0), 0);
    return total.toFixed(2);
}

// Валидация весов
function validateWeights(act) {
    const total = parseFloat(calculateTotalMetalWeight(act));
    const waste = parseFloat(act.weight_waste_metal);
    
    if (total > waste) {
        return `<span class="text-danger">⚠️ Превышен вес отходов!</span>`;
    }
    return '';
}

// Обновление счетчика актов
function updateSortActsCount() {
    document.getElementById('sortActsCount').textContent = sortState.sortActs.length;
}

// Генерация документов сортировки
async function generateSortDocuments() {
    if (sortState.sortActs.length === 0) {
        showAlert('Добавьте хотя бы один акт сортировки', 'danger');
        return;
    }
    
    // Валидация
    for (let i = 0; i < sortState.sortActs.length; i++) {
        const act = sortState.sortActs[i];
        const total = parseFloat(calculateTotalMetalWeight(act));
        const waste = parseFloat(act.weight_waste_metal);
        
        if (total > waste) {
            showAlert(`Ошибка в акте ПСА №${act.akt_psa}: сумма весов металлов превышает вес отходов`, 'danger');
            return;
        }
        
        // Проверка заполненности металлов
        const hasValidMetal = act.new_metal.some(m => m.name_metal && m.weight_metall > 0);
        if (!hasValidMetal) {
            showAlert(`Ошибка в акте ПСА №${act.akt_psa}: добавьте хотя бы один металл`, 'danger');
            return;
        }
    }
    
    const generateBtn = document.getElementById('generateSortBtn');
    const spinner = document.getElementById('sortLoadingSpinner');
    
    try {
        sortState.isGenerating = true;
        generateBtn.disabled = true;
        spinner.classList.remove('d-none');
        
        showAlert('Генерация документов...', 'info');
        
        // Подготовка данных
        const requestData = {
            sort_items: sortState.sortActs.map(act => ({
                akt_psa: act.akt_psa,
                date_psa: act.date_psa,
                date_sort: act.date_sort,
                org_name: act.org_name,
                site_manager: act.site_manager,
                worker: act.worker,
                waste_metal: act.waste_metal,
                weight_waste_metal: act.weight_waste_metal,
                new_metal: act.new_metal.filter(m => m.name_metal && m.weight_metall > 0)
            }))
        };
        
        console.log('Отправка данных:', requestData);
        
        // Отправка в document-service
        const response = await fetch(`${DOCUMENT_SERVICE_URL}/process`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка генерации документов');
        }
        
        // Скачивание ZIP архива
        const blob = await response.blob();
        const filename = 'sort_documents.zip';
        downloadFile(blob, filename);
        
        showAlert('✅ Документы успешно сгенерированы!', 'success');
        
        // Очистка после успешной генерации
        sortState.sortActs = [];
        renderSortActs();
        updateSortActsCount();
        
        // Перезагрузка записей
        await loadUnprocessedRecords();
        
    } catch (error) {
        console.error('Ошибка:', error);
        showAlert(`❌ Ошибка: ${error.message}`, 'danger');
    } finally {
        sortState.isGenerating = false;
        generateBtn.disabled = false;
        spinner.classList.add('d-none');
    }
}

