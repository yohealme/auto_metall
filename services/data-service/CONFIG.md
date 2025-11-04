# Конфигурация Data Service

## Основные параметры

### Сервер
- **APP_HOST** - IP адрес для запуска (по умолчанию: `0.0.0.0`)
- **APP_PORT** - Порт для запуска (по умолчанию: `8100`)

### База данных PostgreSQL
- **DATABASE_HOST** - Хост PostgreSQL (по умолчанию: `192.168.1.94`)
- **DATABASE_PORT** - Порт PostgreSQL (по умолчанию: `5432`)
- **DATABASE_NAME** - Имя базы данных (по умолчанию: `auto_metall_db`)
- **DATABASE_USER** - Пользователь БД (по умолчанию: `auto_metall_user`)
- **DATABASE_PASSWORD** - Пароль БД (по умолчанию: `auto_metall_password_2024`)

### CORS (Cross-Origin Resource Sharing)
- **CORS_ORIGINS** - Список разрешенных источников (по умолчанию: `["http://192.168.1.112:3000", "http://localhost:3000"]`)

### Режим работы
- **DEBUG** - Режим отладки (по умолчанию: `false`)
- **ENVIRONMENT** - Окружение: production/development/testing (по умолчанию: `production`)

### Логирование
- **LOG_LEVEL** - Уровень логирования: DEBUG, INFO, WARNING, ERROR, CRITICAL (по умолчанию: `INFO`)

## Пример настройки через .env файл

Создайте файл `.env` в директории `services/data-service/`:

```env
# Для локальной разработки
DEBUG=true
ENVIRONMENT=development
LOG_LEVEL=DEBUG

# База данных
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=auto_metall_db
DATABASE_USER=postgres
DATABASE_PASSWORD=your_password

# CORS для локальной разработки
CORS_ORIGINS=["http://localhost:3000"]
```

## Проверка работоспособности

После запуска сервиса проверьте:
- Главная страница: `http://localhost:8100/`
- Health check: `http://localhost:8100/health`
- API документация: `http://localhost:8100/docs`

## Важно

⚠️ **Безопасность**: Никогда не коммитьте `.env` файлы с реальными паролями в git!

✅ Файл `.env` должен быть в `.gitignore` (уже настроено)

