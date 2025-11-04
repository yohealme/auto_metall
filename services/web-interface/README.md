# 🌐 Web Interface - AUTO-METALL

Веб-интерфейс для управления документами и данными металлолома.

## 📋 Описание

Это отдельный микросервис, который предоставляет веб-интерфейс для взаимодействия с:
- **document-service** (порт 8001) - генерация документов .docx
- **data-service** (порт 8100) - работа с базой данных PostgreSQL

## 🏗️ Архитектура

```
web-interface (порт 3000)
    │
    ├─► document-service (порт 8001)  ─► Генерация .docx
    │
    └─► data-service (порт 8100)      ─► Сохранение в БД
```

### Поток данных при создании ПСА:

1. Пользователь заполняет форму
2. Нажимает "Сгенерировать документ"
3. **Шаг 1:** Данные отправляются в `data-service` → POST `/api/psa` (сохранение в БД)
4. **Шаг 2:** Данные отправляются в `document-service` → POST `/generate` (генерация .docx)
5. Документ автоматически скачивается

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
cd services/web-interface
pip install -r requirements.txt
```

### 2. Конфигурация (опционально)

Создайте файл `.env`:

```bash
# URL микросервисов
DOCUMENT_SERVICE_URL=http://192.168.1.112:8001
DATA_SERVICE_URL=http://192.168.1.112:8100

# Настройки сервера
HOST=0.0.0.0
PORT=3000
```

### 3. Запуск

```bash
python -m app.main
```

Или через uvicorn:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 3000
```

### 4. Откройте браузер

```
http://192.168.1.112:3000
```

## 📦 Структура проекта

```
web-interface/
├── app/
│   ├── __init__.py           # Инициализация
│   ├── main.py               # FastAPI сервер
│   └── config.py             # Конфигурация
├── static/
│   ├── css/
│   │   └── style.css         # Минималистичные стили
│   └── js/
│       └── app.js            # Логика работы с API
├── templates/
│   └── index.html            # SPA страница
├── requirements.txt          # Python зависимости
└── README.md                 # Этот файл
```

## 🎨 Возможности

### Вкладка "Приемосдаточный акт" ✅

- ✅ Заполнение всех полей акта
- ✅ Динамическое добавление/удаление товаров
- ✅ Автоматический расчет суммы и итогов
- ✅ Валидация обязательных полей
- ✅ Автосохранение в localStorage
- ✅ **Сохранение данных в БД** (data-service)
- ✅ **Генерация документа** (document-service)
- ✅ Автоматическое скачивание .docx
- ✅ Уведомления о статусе операций

### Вкладка "Акт сортировки" ⏳

- В разработке

## 🔧 Конфигурация

### Переменные окружения

| Переменная | По умолчанию | Описание |
|-----------|--------------|----------|
| `APP_NAME` | "Web Interface" | Название сервиса |
| `HOST` | "0.0.0.0" | Хост сервера |
| `PORT` | 3000 | Порт сервера |
| `DOCUMENT_SERVICE_URL` | "http://192.168.1.112:8001" | URL document-service |
| `DATA_SERVICE_URL` | "http://192.168.1.112:8100" | URL data-service |

### Изменение портов микросервисов

Если ваши микросервисы работают на других портах, создайте `.env` файл:

```bash
DOCUMENT_SERVICE_URL=http://192.168.1.112:8001
DATA_SERVICE_URL=http://192.168.1.112:8100
```

## 📊 API Endpoints

### `GET /`
Главная страница с веб-интерфейсом.

**Ответ:** HTML страница

### `GET /health`
Проверка состояния сервиса.

**Ответ:**
```json
{
  "status": "healthy",
  "service": "Web Interface",
  "version": "1.0.0",
  "document_service_url": "http://192.168.1.112:8001",
  "data_service_url": "http://192.168.1.112:8100"
}
```

## 🎯 Использование

### 1. Создание приемосдаточного акта

1. Заполните обязательные поля:
   - Номер акта
   - ИНН получателя
   - ИНН поставщика

2. Добавьте товары (кнопка "+ Добавить товар")

3. Нажмите "Сгенерировать документ"

4. Данные будут:
   - Сохранены в базе данных (через data-service)
   - Преобразованы в документ .docx (через document-service)
   - Документ автоматически скачается

### 2. Автосохранение

Все данные формы автоматически сохраняются в localStorage браузера. При повторном открытии страницы данные восстановятся.

### 3. Очистка формы

Кнопка "Очистить форму" удаляет все данные и очищает localStorage.

## 🔍 Отладка

### Проверка доступности микросервисов

```bash
# document-service
curl http://192.168.1.112:8001/health

# data-service
curl http://192.168.1.112:8100/health

# web-interface
curl http://192.168.1.112:3000/health
```

### Просмотр логов

Все запросы к микросервисам логируются в консоль браузера (F12 → Console).

### Проблемы с CORS

Если возникают ошибки CORS, убедитесь, что в `document-service` и `data-service` настроен CORS middleware:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🚢 Развертывание

### Development

```bash
python -m app.main
```

### Production

```bash
uvicorn app.main:app --host 0.0.0.0 --port 3000 --workers 4
```

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "3000"]
```

## 🔐 Безопасность

- Все данные формы хранятся только в localStorage браузера
- Никакие данные не передаются на сервер web-interface
- Все запросы идут напрямую из браузера в document-service и data-service
- Рекомендуется настроить CORS для ограничения доступа

## 📝 Лицензия

© 2025 AUTO-METALL

## 🤝 Контакты

При возникновении проблем обращайтесь к документации микросервисов:
- [document-service README](../document-service/README.md)
- [data-service README](../data-service/README.md)

