# Конфигурация Document Service

## Основные параметры

### Сервер
- **HOST** - IP адрес для запуска (по умолчанию: `0.0.0.0`)
- **PORT** - Порт для запуска (по умолчанию: `8001`)

### Подключение к Data Service
- **DATA_SERVICE_BASE_URL** - Базовый URL data-service (по умолчанию: `http://192.168.1.112:8100`)
- **SECOND_SERVICE_URL** - URL эндпоинта /api/sort
- **SECOND_SERVICE_PROCESSING_COUNT_URL** - URL эндпоинта /api/records/processing-count
- **SECOND_SERVICE_SORTED_FOR_PERIOD_URL** - URL эндпоинта /api/records/sorted-for-period
- **SECOND_SERVICE_TIMEOUT** - Таймаут запросов в секундах (по умолчанию: `30.0`)
- **SECOND_SERVICE_RETRY_ATTEMPTS** - Количество попыток повторных запросов (по умолчанию: `3`)
- **SECOND_SERVICE_RETRY_DELAY** - Задержка между попытками в секундах (по умолчанию: `1.0`)

### Шаблоны документов
- **PSA_TEMPLATE_NAME** - Имя шаблона ПСА (по умолчанию: `psa_1.docx`)
- **SORT_TEMPLATE_NAME** - Имя шаблона сортировки (по умолчанию: `sort.docx`)

### Генерация документов
- **DEFAULT_ZIP_FILENAME** - Имя ZIP архива (по умолчанию: `sort_documents.zip`)
- **DEFAULT_ZIP_UPDATE_FILENAME** - Имя ZIP архива для обновлений (по умолчанию: `sort_documents_update.zip`)
- **PSA_FILENAME_TEMPLATE** - Шаблон имени файла ПСА (по умолчанию: `akt_{akt_number}_{date}.docx`)
- **SORT_FILENAME_TEMPLATE** - Шаблон имени файла сортировки (по умолчанию: `akt_sort_{akt_sort}_{date}.docx`)

### CORS (Cross-Origin Resource Sharing)
- **CORS_ORIGINS** - Список разрешенных источников (по умолчанию: `["http://192.168.1.112:3000", "http://localhost:3000"]`)

### Режим работы
- **DEBUG** - Режим отладки (по умолчанию: `false`)
- **ENVIRONMENT** - Окружение: production/development/testing (по умолчанию: `production`)

### Валидация
- **ALLOW_NEGATIVE_GARBAGE** - Разрешить отрицательный вес мусора (по умолчанию: `false`)

### Логирование
- **LOG_LEVEL** - Уровень логирования: DEBUG, INFO, WARNING, ERROR, CRITICAL (по умолчанию: `INFO`)

## Пример настройки через .env файл

Создайте файл `.env` в директории `services/document-service/`:

```env
# Для локальной разработки
DEBUG=true
ENVIRONMENT=development
LOG_LEVEL=DEBUG

# Подключение к data-service
DATA_SERVICE_BASE_URL=http://localhost:8100
SECOND_SERVICE_URL=http://localhost:8100/api/sort
SECOND_SERVICE_PROCESSING_COUNT_URL=http://localhost:8100/api/records/processing-count
SECOND_SERVICE_SORTED_FOR_PERIOD_URL=http://localhost:8100/api/records/sorted-for-period

# CORS для локальной разработки
CORS_ORIGINS=["http://localhost:3000"]

# Таймауты
SECOND_SERVICE_TIMEOUT=60.0
```

## Проверка работоспособности

После запуска сервиса проверьте:
- Главная страница: `http://localhost:8001/`
- Health check: `http://localhost:8001/health`
- API документация: `http://localhost:8001/docs`

## Требования

📄 **Шаблоны документов** должны находиться в директории `templates/`:
- `templates/psa_1.docx` - шаблон приемосдаточного акта
- `templates/sort.docx` - шаблон акта сортировки

🔗 **Data Service** должен быть запущен и доступен по указанному URL

## Важно

⚠️ **Безопасность**: Не коммитьте `.env` файлы в git!

✅ Файл `.env` должен быть в `.gitignore` (уже настроено)

