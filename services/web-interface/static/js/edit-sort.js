// JavaScript для редактирования актов сортировки

// Состояние приложения редактирования
const editState = {
    sortCards: [],           // Карточки из /sort-cards
    editingCards: [],        // Карточки для редактирования
    isSaving: false
};

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    initializeEditTab();
});

// Инициализация вкладки редактирования
function initializeEditTab() {
    // Устанавливаем даты по умолчанию (последний месяц)
    const endDate = new Date();
    const startDate = new Date();
    startDate.setMonth(startDate.getMonth() - 1);
    
    document.getElementById('editStartDate').value = startDate.toISOString().split('T')[0];
    document.getElementById('editEndDate').value = endDate.toISOString().split('T')[0];
    
    // Настройка drag-and-drop для правой зоны
    const editZone = document.getElementById('editCardsZone');
    
    editZone.addEventListener('dragover', handleEditDragOver);
    editZone.addEventListener('dragleave', handleEditDragLeave);
    editZone.addEventListener('drop', handleEditDrop);
}

// Загрузка карточек актов сортировки
async function loadSortCards() {
    const startDate = document.getElementById('editStartDate').value;
    const endDate = document.getElementById('editEndDate').value;
    
    if (!startDate || !endDate) {
        showAlert('Пожалуйста, выберите период', 'danger');
        return;
    }
    
    try {
        showAlert('Загрузка карточек...', 'info');
        
        const response = await fetch(
            `${DOCUMENT_SERVICE_URL}/sort-cards?start_date=${startDate}&end_date=${endDate}`
        );
        
        if (!response.ok) {
            throw new Error('Ошибка загрузки карточек');
        }
        
        const data = await response.json();
        editState.sortCards = data.sort_cards || [];
        
        console.log('Loaded sort cards:', data);
        
        renderSortCards();
        showAlert(`✅ Загружено ${editState.sortCards.length} карточек`, 'success');
        
    } catch (error) {
        console.error('Ошибка:', error);
        showAlert(`❌ Ошибка: ${error.message}`, 'danger');
    }
}

// Отрисовка карточек актов сортировки
function renderSortCards() {
    const zone = document.getElementById('sortCardsZone');
    const countBadge = document.getElementById('cardsCount');
    
    countBadge.textContent = editState.sortCards.length;
    
    if (editState.sortCards.length === 0) {
        zone.innerHTML = `
            <div class="text-center text-muted p-4">
                <p>Нет актов сортировки за выбранный период</p>
            </div>
        `;
        return;
    }
    
    zone.innerHTML = '';
    
    editState.sortCards.forEach((card, index) => {
        const cardElem = createSortCardElement(card, index);
        zone.appendChild(cardElem);
    });
}

// Создание элемента карточки акта
function createSortCardElement(card, index) {
    const cardElem = document.createElement('div');
    cardElem.className = 'record-card';
    cardElem.draggable = true;
    cardElem.dataset.index = index;
    
    // Подсчет итоговых весов
    const totalSortedWeight = card.sorted_metals.reduce((sum, m) => sum + m.weight_sort_metall, 0);
    const totalInitialWeight = totalSortedWeight + card.remainder;
    
    const metalsHtml = card.sorted_metals.map(m => 
        `<div class="small"><strong>${m.sort_metall}:</strong> ${m.weight_sort_metall} тн</div>`
    ).join('');
    
    cardElem.innerHTML = `
        <div class="record-card-header">
            <span class="record-card-title">Акт №${card.processing_akt_number}</span>
            <span class="badge bg-info">ПСА ${card.akt_psa_number}</span>
        </div>
        <div class="record-card-body">
            <div class="mb-2"><strong>Материал:</strong> ${card.no_sort_metall}</div>
            <div class="mb-1"><strong>Остаток:</strong> ${card.remainder} тн</div>
            <div class="mb-1"><strong>Отсортировано:</strong> ${totalSortedWeight.toFixed(2)} тн</div>
            <div class="mb-2"><strong>Всего:</strong> ${totalInitialWeight.toFixed(2)} тн</div>
            <div class="border-top pt-2 mt-2">
                ${metalsHtml}
            </div>
        </div>
    `;
    
    // Drag events
    cardElem.addEventListener('dragstart', handleEditCardDragStart);
    cardElem.addEventListener('dragend', handleEditCardDragEnd);
    
    return cardElem;
}

// Обработчик начала перетаскивания карточки
function handleEditCardDragStart(e) {
    e.target.classList.add('dragging');
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('cardIndex', e.target.dataset.index);
}

// Обработчик окончания перетаскивания карточки
function handleEditCardDragEnd(e) {
    e.target.classList.remove('dragging');
}

// Обработчик перетаскивания над зоной редактирования
function handleEditDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    
    e.dataTransfer.dropEffect = 'move';
    e.currentTarget.classList.add('drag-over');
    
    return false;
}

// Обработчик покидания зоны редактирования
function handleEditDragLeave(e) {
    e.currentTarget.classList.remove('drag-over');
}

// Обработчик сброса в зону редактирования
function handleEditDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    e.preventDefault();
    e.currentTarget.classList.remove('drag-over');
    
    const cardIndex = parseInt(e.dataTransfer.getData('cardIndex'), 10);
    const card = editState.sortCards[cardIndex];
    
    console.log('Drop card:', { cardIndex, card });
    
    if (card) {
        addEditingCard(card);
    }
    
    return false;
}

// Добавление карточки для редактирования
function addEditingCard(card) {
    // Проверяем, не добавлена ли уже эта карточка
    const cardKey = `${card.akt_psa_number}_${card.processing_akt_number}_${card.no_sort_metall}`;
    const exists = editState.editingCards.find(c => c.cardKey === cardKey);
    
    if (exists) {
        showAlert('Эта карточка уже добавлена для редактирования', 'warning');
        return;
    }
    
    // Создаем копию карточки для редактирования
    const editCard = {
        cardKey: cardKey,
        akt_psa_number: card.akt_psa_number,
        akt_psa_date: card.akt_psa_date,
        no_sort_metall: card.no_sort_metall,
        processing_akt_number: card.processing_akt_number,
        
        // Редактируемые поля для document-service
        date_sort: card.date_sort || new Date().toISOString().split('T')[0].split('-').reverse().join('.'),
        org_name: card.org_name || '',
        site_manager: card.site_manager || '',
        worker: card.worker || '',
        
        // Начальное состояние (для валидации)
        initial_remainder: card.remainder,
        initial_sorted_metals: JSON.parse(JSON.stringify(card.sorted_metals)), // Глубокая копия
        initial_total_weight: card.remainder + card.sorted_metals.reduce((sum, m) => sum + m.weight_sort_metall, 0),
        
        // Текущее состояние (редактируемое)
        remainder: card.remainder,
        sorted_metals: JSON.parse(JSON.stringify(card.sorted_metals)), // Копия для редактирования
        new_metals: [] // Новые металлы
    };
    
    editState.editingCards.push(editCard);
    renderEditingCards();
    updateEditCardsCount();
    showAlert(`✅ Карточка добавлена для редактирования`, 'success');
}

// Отрисовка карточек для редактирования
function renderEditingCards() {
    const zone = document.getElementById('editCardsZone');
    
    if (editState.editingCards.length === 0) {
        zone.innerHTML = `
            <div class="text-center text-muted p-4">
                <p>Перетащите карточки сюда для редактирования</p>
            </div>
        `;
        return;
    }
    
    zone.innerHTML = '';
    
    editState.editingCards.forEach((card, index) => {
        const cardElem = createEditingCardElement(card, index);
        zone.appendChild(cardElem);
    });
}

// Создание элемента редактируемой карточки
function createEditingCardElement(card, index) {
    const cardElem = document.createElement('div');
    cardElem.className = 'sort-act-card';
    
    // Существующие металлы
    let existingMetalsRows = '';
    card.sorted_metals.forEach((metal, metalIndex) => {
        existingMetalsRows += `
            <tr>
                <td>${metal.sort_metall}</td>
                <td>
                    <input type="number" step="0.01" class="form-control form-control-sm" 
                           value="${metal.weight_sort_metall}"
                           onchange="updateExistingMetal(${index}, ${metalIndex}, parseFloat(this.value) || 0)">
                </td>
                <td class="text-muted small">${card.initial_sorted_metals[metalIndex].weight_sort_metall} тн</td>
            </tr>
        `;
    });
    
    // Новые металлы
    let newMetalsRows = '';
    card.new_metals.forEach((metal, metalIndex) => {
        newMetalsRows += `
            <tr>
                <td>
                    <input type="text" class="form-control form-control-sm" 
                           value="${metal.sort_metall}"
                           placeholder="Название"
                           onchange="updateNewMetal(${index}, ${metalIndex}, 'sort_metall', this.value)">
                </td>
                <td>
                    <input type="number" step="0.01" class="form-control form-control-sm" 
                           value="${metal.weight_sort_metall}"
                           onchange="updateNewMetal(${index}, ${metalIndex}, 'weight_sort_metall', parseFloat(this.value) || 0)">
                </td>
                <td class="text-center">
                    <button type="button" class="btn btn-danger btn-sm" onclick="removeNewMetal(${index}, ${metalIndex})">
                        ✕
                    </button>
                </td>
            </tr>
        `;
    });
    
    const validation = validateCardWeights(card);
    const validationClass = validation.valid ? 'text-success' : 'text-danger';
    
    cardElem.innerHTML = `
        <div class="sort-act-header">
            <span class="sort-act-title">Акт №${card.processing_akt_number} (ПСА ${card.akt_psa_number})</span>
            <button type="button" class="btn btn-danger btn-sm" onclick="removeEditingCard(${index})">
                Удалить
            </button>
        </div>
        
        <div class="row g-2 mb-3">
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Дата сортировки</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${card.date_sort}"
                           placeholder="ДД.ММ.ГГГГ"
                           onchange="updateEditCardField(${index}, 'date_sort', this.value)">
                </div>
            </div>
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Организация</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${card.org_name}"
                           placeholder="Название организации"
                           onchange="updateEditCardField(${index}, 'org_name', this.value)">
                </div>
            </div>
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Начальник площадки</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${card.site_manager}"
                           placeholder="ФИО"
                           onchange="updateEditCardField(${index}, 'site_manager', this.value)">
                </div>
            </div>
            <div class="col-md-6">
                <div class="sort-form-group">
                    <label>Работник</label>
                    <input type="text" class="form-control form-control-sm" 
                           value="${card.worker}"
                           placeholder="ФИО"
                           onchange="updateEditCardField(${index}, 'worker', this.value)">
                </div>
            </div>
        </div>
        
        <div class="mb-2">
            <strong>Материал:</strong> ${card.no_sort_metall}
        </div>
        
        <div class="mb-3">
            <strong>Остаток:</strong> ${card.remainder.toFixed(2)} тн
            <small class="text-muted">(начальный: ${card.initial_remainder.toFixed(2)} тн)</small>
        </div>
        
        <div class="mb-2">
            <strong>Существующие металлы:</strong>
        </div>
        <table class="metals-table mb-3">
            <thead>
                <tr>
                    <th>Металл</th>
                    <th width="120">Новый вес (тн)</th>
                    <th width="100">Исходный</th>
                </tr>
            </thead>
            <tbody>
                ${existingMetalsRows}
            </tbody>
        </table>
        
        <div class="mb-2 d-flex justify-content-between align-items-center">
            <strong>Новые металлы:</strong>
            <button type="button" class="btn btn-primary btn-sm" onclick="addNewMetal(${index})">
                + Добавить
            </button>
        </div>
        <table class="metals-table mb-3">
            <thead>
                <tr>
                    <th>Металл</th>
                    <th width="120">Вес (тн)</th>
                    <th width="60"></th>
                </tr>
            </thead>
            <tbody>
                ${newMetalsRows || '<tr><td colspan="3" class="text-center text-muted">Нет новых металлов</td></tr>'}
            </tbody>
        </table>
        
        <div class="alert ${validation.valid ? 'alert-success' : 'alert-danger'} py-2">
            <div class="d-flex justify-content-between">
                <span><strong>Итого металлов:</strong> ${validation.current_total.toFixed(2)} тн</span>
                <span><strong>Максимум:</strong> ${validation.max_total.toFixed(2)} тн</span>
            </div>
            <div class="mt-1 ${validationClass}">
                <strong>${validation.message}</strong>
            </div>
        </div>
    `;
    
    return cardElem;
}

// Обновление полей карточки
function updateEditCardField(cardIndex, field, value) {
    editState.editingCards[cardIndex][field] = value;
}

// Обновление веса существующего металла
function updateExistingMetal(cardIndex, metalIndex, newWeight) {
    editState.editingCards[cardIndex].sorted_metals[metalIndex].weight_sort_metall = newWeight;
    
    // Пересчитываем остаток
    recalculateRemainder(cardIndex);
    renderEditingCards();
}

// Добавление нового металла
function addNewMetal(cardIndex) {
    editState.editingCards[cardIndex].new_metals.push({
        sort_metall: '',
        weight_sort_metall: 0
    });
    renderEditingCards();
}

// Обновление нового металла
function updateNewMetal(cardIndex, metalIndex, field, value) {
    editState.editingCards[cardIndex].new_metals[metalIndex][field] = value;
    
    if (field === 'weight_sort_metall') {
        recalculateRemainder(cardIndex);
    }
    
    renderEditingCards();
}

// Удаление нового металла
function removeNewMetal(cardIndex, metalIndex) {
    editState.editingCards[cardIndex].new_metals.splice(metalIndex, 1);
    recalculateRemainder(cardIndex);
    renderEditingCards();
}

// Пересчет остатка
function recalculateRemainder(cardIndex) {
    const card = editState.editingCards[cardIndex];
    
    // Сумма всех текущих металлов
    const existingTotal = card.sorted_metals.reduce((sum, m) => sum + m.weight_sort_metall, 0);
    const newTotal = card.new_metals.reduce((sum, m) => sum + m.weight_sort_metall, 0);
    const currentTotal = existingTotal + newTotal;
    
    // Остаток = начальный_вес - текущая_сумма_металлов
    card.remainder = card.initial_total_weight - currentTotal;
}

// Валидация весов карточки
function validateCardWeights(card) {
    const existingTotal = card.sorted_metals.reduce((sum, m) => sum + m.weight_sort_metall, 0);
    const newTotal = card.new_metals.reduce((sum, m) => sum + m.weight_sort_metall, 0);
    const currentTotal = existingTotal + newTotal;
    
    const maxTotal = card.initial_total_weight;
    const valid = currentTotal <= maxTotal && currentTotal > 0;
    
    let message = '';
    if (currentTotal > maxTotal) {
        message = `⚠️ Превышен максимальный вес на ${(currentTotal - maxTotal).toFixed(2)} тн!`;
    } else if (currentTotal === 0) {
        message = '⚠️ Необходимо указать хотя бы один металл';
    } else {
        message = `✅ Остаток: ${card.remainder.toFixed(2)} тн`;
    }
    
    return {
        valid,
        current_total: currentTotal,
        max_total: maxTotal,
        remainder: card.remainder,
        message
    };
}

// Удаление карточки из редактирования
function removeEditingCard(index) {
    if (confirm('Удалить эту карточку из редактирования?')) {
        editState.editingCards.splice(index, 1);
        renderEditingCards();
        updateEditCardsCount();
    }
}

// Обновление счетчика редактируемых карточек
function updateEditCardsCount() {
    document.getElementById('editCardsCount').textContent = editState.editingCards.length;
}

// Сохранение отредактированных карточек
async function saveEditedCards() {
    if (editState.editingCards.length === 0) {
        showAlert('Нет карточек для сохранения', 'danger');
        return;
    }
    
    // Валидация всех карточек
    for (let i = 0; i < editState.editingCards.length; i++) {
        const card = editState.editingCards[i];
        const validation = validateCardWeights(card);
        
        if (!validation.valid) {
            showAlert(`Ошибка в карточке №${card.processing_akt_number}: ${validation.message}`, 'danger');
            return;
        }
    }
    
    const saveBtn = document.getElementById('saveEditedBtn');
    const spinner = document.getElementById('editLoadingSpinner');
    
    try {
        editState.isSaving = true;
        saveBtn.disabled = true;
        spinner.classList.remove('d-none');
        
        // Подготовка данных для data-service
        const dataServicePayload = prepareDataServicePayload();
        
        // Подготовка данных для document-service
        const documentServicePayload = prepareDocumentServicePayload();
        
        console.log('Data Service Payload:', dataServicePayload);
        console.log('Document Service Payload:', documentServicePayload);
        
        // Шаг 1: Обновление данных в БД
        showAlert('Обновление данных в БД...', 'info');
        
        const dataResponse = await fetch(`${DATA_SERVICE_URL}/api/records/complex-update`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(dataServicePayload)
        });
        
        if (!dataResponse.ok) {
            const error = await dataResponse.json();
            throw new Error(`Ошибка обновления БД: ${error.detail || 'Неизвестная ошибка'}`);
        }
        
        const dataResult = await dataResponse.json();
        console.log('Data service result:', dataResult);
        showAlert('✅ Данные обновлены в БД', 'success');
        
        // Шаг 2: Генерация документов
        showAlert('Генерация документов...', 'info');
        
        const docResponse = await fetch(`${DOCUMENT_SERVICE_URL}/generate-sort-documents`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(documentServicePayload)
        });
        
        if (!docResponse.ok) {
            const error = await docResponse.json();
            throw new Error(`Ошибка генерации документов: ${error.detail || 'Неизвестная ошибка'}`);
        }
        
        // Скачивание ZIP архива
        const blob = await docResponse.blob();
        const filename = 'updated_sort_documents.zip';
        downloadFile(blob, filename);
        
        showAlert('✅ Изменения сохранены, документы сгенерированы!', 'success');
        
        // Очистка после успешного сохранения
        editState.editingCards = [];
        renderEditingCards();
        updateEditCardsCount();
        
        // Перезагрузка карточек
        await loadSortCards();
        
    } catch (error) {
        console.error('Ошибка:', error);
        showAlert(`❌ Ошибка: ${error.message}`, 'danger');
    } finally {
        editState.isSaving = false;
        saveBtn.disabled = false;
        spinner.classList.add('d-none');
    }
}

// Подготовка данных для data-service
function prepareDataServicePayload() {
    return {
        update_items: editState.editingCards.map(card => ({
            akt_psa_number: card.akt_psa_number,
            akt_psa_date: card.akt_psa_date,
            no_sort_metall: card.no_sort_metall,
            remainder: card.remainder,
            processing_akt_number: card.processing_akt_number,
            date_sort: card.date_sort,
            update_sorted_metals: card.sorted_metals.map(m => ({
                sort_metall: m.sort_metall,
                weight_sort_metall: m.weight_sort_metall
            })),
            insert_metals: card.new_metals
                .filter(m => m.sort_metall && m.weight_sort_metall > 0)
                .map(m => ({
                    sort_metall: m.sort_metall,
                    weight_sort_metall: m.weight_sort_metall
                }))
        }))
    };
}

// Подготовка данных для document-service
function prepareDocumentServicePayload() {
    return {
        update_items: editState.editingCards.map(card => ({
            akt_psa_number: card.akt_psa_number,
            akt_psa_date: card.akt_psa_date,
            no_sort_metall: card.no_sort_metall,
            remainder: card.remainder,
            processing_akt_number: card.processing_akt_number,
            date_sort: card.date_sort,
            org_name: card.org_name,
            site_manager: card.site_manager,
            worker: card.worker,
            update_sorted_metals: card.sorted_metals.map(m => ({
                sort_metall: m.sort_metall,
                weight_sort_metall: m.weight_sort_metall
            })),
            insert_metals: card.new_metals
                .filter(m => m.sort_metall && m.weight_sort_metall > 0)
                .map(m => ({
                    sort_metall: m.sort_metall,
                    weight_sort_metall: m.weight_sort_metall
                }))
        }))
    };
}

