# 🏗️ Архитектура Web Interface

## 📐 Общая схема системы

```
┌─────────────────────────────────────────────────────────────┐
│                    БРАУЗЕР (Chrome)                          │
│                   http://192.168.1.112:3000                      │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Web Interface (Frontend SPA)               │   │
│  │  • HTML (templates/index.html)                       │   │
│  │  • CSS (static/css/style.css)                        │   │
│  │  • JS (static/js/app.js)                             │   │
│  └───────────┬─────────────────────┬────────────────────┘   │
│              │                     │                         │
└──────────────┼─────────────────────┼─────────────────────────┘
               │                     │
               │                     │
       ┌───────▼──────┐      ┌──────▼──────┐
       │ Шаг 1:       │      │ Шаг 2:      │
       │ Сохранение   │      │ Генерация   │
       │ в БД         │      │ документа   │
       └───────┬──────┘      └──────┬──────┘
               │                    │
               │                    │
┌──────────────▼────────────────────▼──────────────────────────┐
│                    BACKEND СЕРВИСЫ                           │
│                                                              │
│  ┌────────────────────────────┐  ┌──────────────────────┐   │
│  │    data-service            │  │  document-service    │   │
│  │    192.168.1.112:8100          │  │  192.168.1.112:8001      │   │
│  │                            │  │                      │   │
│  │  POST /api/psa             │  │  POST /generate      │   │
│  │  ├─ Валидация данных       │  │  ├─ Валидация       │   │
│  │  ├─ Сохранение в PostgreSQL│  │  ├─ Заполнение      │   │
│  │  └─ Возврат ID записей     │  │  │   шаблона        │   │
│  │                            │  │  └─ Генерация .docx  │   │
│  └────────────┬───────────────┘  └──────────┬───────────┘   │
│               │                             │               │
│               │                             │               │
│          ┌────▼─────┐                  ┌────▼────┐          │
│          │PostgreSQL│                  │Templates│          │
│          │   БД     │                  │ (.docx) │          │
│          └──────────┘                  └─────────┘          │
└──────────────────────────────────────────────────────────────┘
```

## 🔄 Поток данных

### Создание приемосдаточного акта (ПСА)

```
Пользователь
    │
    │ 1. Заполняет форму
    ▼
localStorage (автосохранение)
    │
    │ 2. Нажимает "Сгенерировать"
    ▼
app.js (валидация)
    │
    ├────────────────────┬─────────────────────┐
    │                    │                     │
    │ 3a. POST           │ 3b. POST            │
    ▼                    ▼                     │
data-service        document-service          │
:8100/api/psa       :8001/generate            │
    │                    │                     │
    │ 4a. Сохраняет      │ 4b. Генерирует      │
    ▼                    ▼                     │
PostgreSQL          .docx файл                │
    │                    │                     │
    │ 5a. Возврат:       │ 5b. Возврат:        │
    │ {success, count}   │ blob (.docx)        │
    │                    │                     │
    └────────────────────┴─────────────────────┘
                         │
                         │ 6. Уведомления
                         ▼
                    showAlert()
                         │
                         │ 7. Скачивание
                         ▼
                  downloadFile()
                         │
                         ▼
                Папка загрузок
```

## 📁 Структура компонентов

### Frontend (Browser)

```
web-interface/
├── templates/
│   └── index.html                    # SPA страница
│       ├── <head>                    # Bootstrap 5 CDN
│       ├── <body data-*>             # URL сервисов
│       ├── <header>                  # Шапка
│       ├── <nav tabs>                # Вкладки
│       ├── <div #psa>                # Форма ПСА
│       │   ├── Основная информация
│       │   ├── Получатель
│       │   ├── Поставщик
│       │   └── Таблица товаров
│       └── <div #sort>               # Форма сортировки (заглушка)
│
├── static/
│   ├── css/
│   │   └── style.css                 # Минималистичные стили
│   │       ├── :root variables
│   │       ├── .header
│   │       ├── .nav-tabs
│   │       ├── .card
│   │       ├── .form-control
│   │       ├── .btn
│   │       ├── .items-table
│   │       └── .alert
│   │
│   └── js/
│       └── app.js                    # Логика приложения
│           ├── appState              # Глобальное состояние
│           ├── initializeApp()       # Инициализация
│           ├── renderItemsTable()    # Отрисовка товаров
│           ├── addItem()             # Добавление товара
│           ├── removeItem()          # Удаление товара
│           ├── updateItem()          # Обновление товара
│           ├── handleFormSubmit()    # Обработка формы
│           ├── generateDocument()    # ⚡ Главная функция
│           │   ├── 1. POST data-service
│           │   └── 2. POST document-service
│           ├── validateFormData()    # Валидация
│           ├── saveToLocalStorage()  # Автосохранение
│           └── showAlert()           # Уведомления
```

### Backend (FastAPI)

```
web-interface/
└── app/
    ├── __init__.py                   # Версия
    ├── config.py                     # Конфигурация
    │   └── Settings
    │       ├── APP_NAME
    │       ├── PORT = 3000
    │       ├── DOCUMENT_SERVICE_URL
    │       └── DATA_SERVICE_URL
    │
    └── main.py                       # FastAPI сервер
        ├── app = FastAPI()
        ├── StaticFiles(/static)      # Статика
        ├── Jinja2Templates()         # Шаблоны
        ├── GET  /                    # index.html
        └── GET  /health              # Статус
```

## 🔧 Взаимодействие с микросервисами

### 1. data-service

**URL:** `http://192.168.1.112:8100`

**Endpoint:** `POST /api/psa`

**Тело запроса:**
```json
{
  "akt_number": 123,
  "date": "25.10.2025",
  "recipient_name": "ООО \"Компания\"",
  "recipient_INN": 1234567890,
  "deliverer_name": "ООО \"Поставщик\"",
  "deliverer_INN": 9876543210,
  "deliverer_bank": "ПАО Сбербанк",
  "deliverer_IND": "123456",
  "car": "А123АА77",
  "base": "договор",
  "items": [
    {
      "name": "Лом черных металлов",
      "OKPO_code": "51111",
      "weight_brutto": 10.5,
      "clogging": 0.5,
      "weight_netto": 10.0,
      "price": 15000,
      "summa": 150000
    }
  ]
}
```

**Ответ:**
```json
{
  "success": true,
  "message": "Успешно создано 1 записей",
  "records_created": 1,
  "records": [...]
}
```

### 2. document-service

**URL:** `http://192.168.1.112:8001`

**Endpoint:** `POST /generate`

**Тело запроса:** (такое же, как для data-service)

**Ответ:** Binary (application/vnd.openxmlformats-officedocument.wordprocessingml.document)

## 🎯 Ключевые функции

### generateDocument() в app.js

```javascript
async function generateDocument(data) {
    try {
        // Шаг 1: Сохранение в БД
        const dataResponse = await fetch(
            `${DATA_SERVICE_URL}/api/psa`,
            {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            }
        );
        
        if (!dataResponse.ok) {
            throw new Error('Ошибка сохранения в БД');
        }
        
        const dataResult = await dataResponse.json();
        showAlert(`✅ Данные сохранены: ${dataResult.records_created} записей`);
        
        // Шаг 2: Генерация документа
        const docResponse = await fetch(
            `${DOCUMENT_SERVICE_URL}/generate`,
            {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            }
        );
        
        if (!docResponse.ok) {
            throw new Error('Ошибка генерации документа');
        }
        
        // Скачивание файла
        const blob = await docResponse.blob();
        downloadFile(blob, filename);
        
        showAlert('✅ Документ успешно сгенерирован и сохранен!');
        
    } catch (error) {
        showAlert(`❌ Ошибка: ${error.message}`, 'danger');
    }
}
```

## 🔐 Безопасность

### Что хранится где

| Данные | Где | Безопасно? |
|--------|-----|-----------|
| Форма (незаконченная) | localStorage (браузер) | ✅ Локально |
| ПСА (законченный) | PostgreSQL через data-service | ✅ В БД |
| Документ .docx | Папка загрузок пользователя | ✅ Локально |

### CORS

Для работы необходимо настроить CORS в backend сервисах:

```python
# В document-service и data-service
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://192.168.1.112:3000"],  # web-interface
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📊 Преимущества архитектуры

1. **Разделение ответственности:**
   - web-interface → UI/UX
   - document-service → Генерация документов
   - data-service → Работа с БД

2. **Независимость:**
   - Каждый сервис может обновляться отдельно
   - Можно масштабировать отдельно

3. **Гибкость:**
   - Легко добавить мобильное приложение
   - Легко добавить API для интеграции

4. **Отказоустойчивость:**
   - Если data-service упал → документ все равно сгенерируется
   - Если document-service упал → данные все равно сохранятся

## 🔄 Потенциальные улучшения

### Короткий срок
- [ ] Обработка ошибок с retry логикой
- [ ] Индикатор прогресса для двух запросов
- [ ] Валидация ответов от сервисов

### Средний срок
- [ ] WebSocket для real-time уведомлений
- [ ] Очередь задач (RabbitMQ/Redis)
- [ ] Кэширование на фронтенде

### Долгий срок
- [ ] API Gateway для единой точки входа
- [ ] Service Mesh (Istio)
- [ ] Микрофронтенды

---

**Версия:** 1.0.0  
**Дата:** 25.10.2025

