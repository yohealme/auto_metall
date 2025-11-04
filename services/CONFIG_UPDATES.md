# Обновление конфигурационных файлов

## Дата обновления: 31.10.2025

### Что было изменено

Обновлены конфигурационные файлы всех трех сервисов для улучшения гибкости настройки и упрощения развертывания.

---

## 1. Data Service (`services/data-service/app/config.py`)

### Добавленные параметры:

#### Режим работы
- `debug` (bool) - режим отладки (по умолчанию: `False`)
- `environment` (str) - окружение: production/development/testing (по умолчанию: `production`)

#### Настройки CORS
- `cors_origins` (List[str]) - разрешенные источники для CORS
  - По умолчанию: `["http://192.168.1.112:3000", "http://localhost:3000"]`
- `cors_allow_credentials` (bool) - разрешить отправку credentials (по умолчанию: `True`)
- `cors_allow_methods` (List[str]) - разрешенные HTTP методы (по умолчанию: `["*"]`)
- `cors_allow_headers` (List[str]) - разрешенные HTTP заголовки (по умолчанию: `["*"]`)

#### Настройки логирования
- `log_level` (str) - уровень логирования: DEBUG/INFO/WARNING/ERROR/CRITICAL (по умолчанию: `INFO`)
- `log_format` (str) - формат логов

### Обновления в main.py:
- CORS настройки теперь берутся из конфига (убран хардкод)
- Добавлен параметр `debug` в инициализацию FastAPI
- Добавлен `app_description` в инициализацию FastAPI

---

## 2. Document Service (`services/document-service/app/config.py`)

### Добавленные параметры:

#### Режим работы
- `DEBUG` (bool) - режим отладки (по умолчанию: `False`)
- `ENVIRONMENT` (str) - окружение: production/development/testing (по умолчанию: `production`)

#### Настройки CORS
- `CORS_ORIGINS` (List[str]) - разрешенные источники для CORS
  - По умолчанию: `["http://192.168.1.112:3000", "http://localhost:3000"]`
- `CORS_ALLOW_CREDENTIALS` (bool) - разрешить отправку credentials (по умолчанию: `True`)
- `CORS_ALLOW_METHODS` (List[str]) - разрешенные HTTP методы (по умолчанию: `["*"]`)
- `CORS_ALLOW_HEADERS` (List[str]) - разрешенные HTTP заголовки (по умолчанию: `["*"]`)

#### Настройки подключения к data-service
- `DATA_SERVICE_BASE_URL` (str) - базовый URL data-service (по умолчанию: `http://192.168.1.112:8100`)
- `SECOND_SERVICE_RETRY_ATTEMPTS` (int) - количество попыток повторных запросов (по умолчанию: `3`)
- `SECOND_SERVICE_RETRY_DELAY` (float) - задержка между попытками в секундах (по умолчанию: `1.0`)

#### Настройки генерации документов
- `DEFAULT_ZIP_FILENAME` (str) - имя ZIP архива по умолчанию (по умолчанию: `sort_documents.zip`)
- `DEFAULT_ZIP_UPDATE_FILENAME` (str) - имя ZIP архива для обновлений (по умолчанию: `sort_documents_update.zip`)
- `PSA_FILENAME_TEMPLATE` (str) - шаблон имени файла ПСА (по умолчанию: `akt_{akt_number}_{date}.docx`)
- `SORT_FILENAME_TEMPLATE` (str) - шаблон имени файла сортировки (по умолчанию: `akt_sort_{akt_sort}_{date}.docx`)

#### Настройки логирования
- `LOG_LEVEL` (str) - уровень логирования: DEBUG/INFO/WARNING/ERROR/CRITICAL (по умолчанию: `INFO`)
- `LOG_FORMAT` (str) - формат логов

### Обновления в main.py:
- CORS настройки теперь берутся из конфига (убран хардкод)

---

## 3. Web Interface (`services/web-interface/app/config.py`)

### Добавленные параметры:

#### Режим работы
- `DEBUG` (bool) - режим отладки (по умолчанию: `False`)
- `ENVIRONMENT` (str) - окружение: production/development/testing (по умолчанию: `production`)

#### Таймауты для запросов к микросервисам
- `SERVICE_TIMEOUT` (float) - таймаут запросов в секундах (по умолчанию: `60.0`)
- `SERVICE_RETRY_ATTEMPTS` (int) - количество попыток повторных запросов (по умолчанию: `3`)
- `SERVICE_RETRY_DELAY` (float) - задержка между попытками в секундах (по умолчанию: `1.0`)

#### Настройки логирования
- `LOG_LEVEL` (str) - уровень логирования: DEBUG/INFO/WARNING/ERROR/CRITICAL (по умолчанию: `INFO`)
- `LOG_FORMAT` (str) - формат логов

#### Настройки безопасности
- `ENABLE_CORS` (bool) - включить CORS (по умолчанию: `False`, так как веб-интерфейс обычно не нуждается в CORS)

---

## Преимущества обновлений

### 1. Гибкость настройки
- Все важные параметры теперь можно изменить через переменные окружения без изменения кода
- Легко переключаться между окружениями (production/development/testing)

### 2. Безопасность
- CORS настройки вынесены в конфиг - легко настроить для разных окружений
- Учетные данные БД по-прежнему можно переопределить через `.env` файл

### 3. Отладка
- Добавлен режим отладки (`debug`)
- Настраиваемые уровни логирования для разных окружений

### 4. Надежность
- Добавлены настройки для повторных попыток запросов между сервисами
- Настраиваемые таймауты

### 5. Стандартизация
- Единообразный подход к конфигурации всех сервисов
- Четкая структура параметров (информация о сервисе, настройки сервера, режим работы и т.д.)

---

## Как использовать

### Для локальной разработки:
Создайте `.env` файл в корне каждого сервиса и переопределите нужные параметры:

```env
DEBUG=true
ENVIRONMENT=development
LOG_LEVEL=DEBUG
```

### Для production:
Установите переменные окружения на сервере или через Docker:

```bash
export DEBUG=false
export ENVIRONMENT=production
export LOG_LEVEL=INFO
export DATABASE_HOST=your-db-host
export CORS_ORIGINS='["http://your-domain.com"]'
```

### Для Docker Compose:
Добавьте переменные окружения в `docker-compose.yml`:

```yaml
services:
  data-service:
    environment:
      - DEBUG=false
      - ENVIRONMENT=production
      - DATABASE_HOST=postgres
      - CORS_ORIGINS=["http://web-interface:3000"]
```

---

## Миграция существующих настроек

Если у вас уже были настроены `.env` файлы:

1. Старые параметры остались неизменными и будут работать
2. Новые параметры имеют разумные значения по умолчанию
3. Рекомендуется добавить CORS настройки в соответствии с вашим окружением

---

## Совместимость

- ✅ Полная обратная совместимость с существующими настройками
- ✅ Все старые параметры сохранены
- ✅ Новые параметры имеют разумные значения по умолчанию
- ✅ Никаких breaking changes

---

## Рекомендации

1. **Для разработки**: установите `DEBUG=true` и `LOG_LEVEL=DEBUG`
2. **Для production**: используйте `DEBUG=false` и `LOG_LEVEL=INFO`
3. **CORS**: настройте `cors_origins` / `CORS_ORIGINS` в соответствии с вашими доменами
4. **Безопасность**: храните `.env` файлы в `.gitignore` (уже настроено)
5. **Мониторинг**: используйте настройки логирования для отслеживания работы сервисов

---

## Структура конфигурации

Все три сервиса теперь следуют единой структуре:

```
1. Информация о сервисе (название, версия, описание)
2. Настройки сервера (хост, порт)
3. Режим работы (debug, environment)
4. Настройки CORS (для data-service и document-service)
5. Специфичные настройки сервиса
6. Настройки логирования
```

Это облегчает понимание конфигурации и поддержку проекта.

