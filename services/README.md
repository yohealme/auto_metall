# 🏭 AUTO-METALL Services

Система микросервисов для управления документами и данными металлолома.

## 📐 Архитектура

```
┌─────────────────────────────────────────────┐
│  web-interface                              │
│  192.168.1.112:3000                             │
│  Frontend (HTML/CSS/JavaScript)             │
└──────────┬────────────────────┬─────────────┘
           │                    │
           │                    │
┌──────────▼──────────┐  ┌──────▼─────────────┐
│  data-service       │  │ document-service   │
│  192.168.1.112:8100     │  │ 192.168.1.112:8001     │
│  Backend (БД)       │  │ Backend (Документы)│
└─────────────────────┘  └────────────────────┘
```

## 🎯 Микросервисы

### 1. web-interface (порт 3000)
**Назначение:** Веб-интерфейс для пользователей

**Функции:**
- 🖥️ Отображение форм
- ✅ Валидация данных
- 📨 Отправка запросов в backend сервисы
- 💾 Автосохранение в localStorage

**Технологии:** FastAPI, HTML/CSS/JavaScript, Bootstrap 5

**Документация:** [web-interface/README.md](web-interface/README.md)

---

### 2. document-service (порт 8001)
**Назначение:** Генерация документов .docx

**Функции:**
- 📄 Генерация приемосдаточных актов
- 📦 Генерация актов сортировки
- 🗜️ Создание ZIP архивов

**Технологии:** FastAPI, python-docx, docxtpl

**Документация:** [document-service/README.md](document-service/README.md)

---

### 3. data-service (порт 8100)
**Назначение:** Работа с базой данных

**Функции:**
- 💾 Сохранение актов ПСА
- 📊 Обработка актов сортировки
- 🔄 Обновление записей
- 📈 Учет остатков

**Технологии:** FastAPI, PostgreSQL, psycopg2

**Документация:** [data-service/README.md](data-service/README.md)

---

## 🚀 Быстрый старт

### За 4 шага:

#### 1. Запустите PostgreSQL
```bash
# Убедитесь, что PostgreSQL запущен
```

#### 2. Запустите data-service
```bash
cd services/data-service
pip install -r requirements.txt
python -m app.main
```

#### 3. Запустите document-service
```bash
cd services/document-service
pip install -r requirements.txt
python -m app.main
```

#### 4. Запустите web-interface
```bash
cd services/web-interface
pip install -r requirements.txt
python -m app.main
```

### Откройте браузер:
```
http://192.168.1.112:3000
```

## 📊 Поток данных

### Создание приемосдаточного акта (ПСА):

```
Пользователь → web-interface
                    │
                    ├─► data-service      (Сохранение в БД)
                    │   └─ PostgreSQL
                    │
                    └─► document-service  (Генерация .docx)
                        └─ Шаблон psa_1.docx
                            │
                            ▼
                    Скачивание документа
```

## 🔧 Конфигурация

> 📖 **Полное руководство:** [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)  
> 🆕 **Что нового:** [CONFIG_UPDATES.md](CONFIG_UPDATES.md)

### Порты по умолчанию:

| Сервис | Порт | Изменить в |
|--------|------|-----------|
| web-interface | 3000 | `web-interface/.env` → `PORT` |
| document-service | 8001 | `document-service/.env` → `PORT` |
| data-service | 8100 | `data-service/.env` → `APP_PORT` |
| PostgreSQL | 5432 | `data-service/.env` → `DATABASE_PORT` |

### Быстрая настройка:

**web-interface/.env:**
```bash
DOCUMENT_SERVICE_URL=http://192.168.1.112:8001
DATA_SERVICE_URL=http://192.168.1.112:8100
PORT=3000
DEBUG=false
LOG_LEVEL=INFO
```

**document-service/.env:**
```bash
PORT=8001
DATA_SERVICE_BASE_URL=http://192.168.1.112:8100
CORS_ORIGINS=["http://192.168.1.112:3000"]
DEBUG=false
LOG_LEVEL=INFO
```

**data-service/.env:**
```bash
APP_PORT=8100
DATABASE_HOST=192.168.1.94
DATABASE_PASSWORD=your_password
CORS_ORIGINS=["http://192.168.1.112:3000"]
DEBUG=false
LOG_LEVEL=INFO
```

### Детальная конфигурация по сервисам:
- 📋 [Data Service Configuration](data-service/CONFIG.md)
- 📋 [Document Service Configuration](document-service/CONFIG.md)
- 📋 [Web Interface Configuration](web-interface/CONFIG.md)

## ⚙️ CORS

✅ **CORS уже настроен** во всех backend сервисах!  
Веб-интерфейс (`192.168.1.112:3000`) может свободно обращаться к:
- `document-service` (`192.168.1.112:8001`)
- `data-service` (`192.168.1.112:8100`)

## 📚 Документация

### Главные файлы:
- 🚀 **[START_ALL_SERVICES.md](START_ALL_SERVICES.md)** - Подробная инструкция по запуску
- 📊 **[SUMMARY.md](SUMMARY.md)** - Итоговое резюме реорганизации
- ⚙️ **[CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)** - Полное руководство по конфигурации (NEW!)
- 🆕 **[CONFIG_UPDATES.md](CONFIG_UPDATES.md)** - Описание обновлений конфигурации (NEW!)
- 📖 **[README.md](README.md)** - Этот файл

### По сервисам:
- [web-interface/README.md](web-interface/README.md) - Веб-интерфейс
- [web-interface/QUICKSTART.md](web-interface/QUICKSTART.md) - Быстрый старт
- [web-interface/ARCHITECTURE.md](web-interface/ARCHITECTURE.md) - Архитектура
- [document-service/README.md](document-service/README.md) - Генерация документов
- [data-service/README.md](data-service/README.md) - База данных

### Конфигурация сервисов:
- [data-service/CONFIG.md](data-service/CONFIG.md) - Настройки Data Service
- [document-service/CONFIG.md](document-service/CONFIG.md) - Настройки Document Service
- [web-interface/CONFIG.md](web-interface/CONFIG.md) - Настройки Web Interface

## ✅ Проверка работоспособности

```bash
# Проверка data-service
curl http://192.168.1.112:8100/health

# Проверка document-service
curl http://192.168.1.112:8001/health

# Проверка web-interface
curl http://192.168.1.112:3000/health
```

## 🎯 Примеры использования

### 1. Через веб-интерфейс (рекомендуется)

1. Откройте http://192.168.1.112:3000
2. Заполните форму
3. Нажмите "Сгенерировать документ"
4. Документ скачается автоматически
5. Данные сохранятся в БД

### 2. Через API напрямую

**Сохранение в БД:**
```bash
curl -X POST http://192.168.1.112:8100/api/psa \
  -H "Content-Type: application/json" \
  -d '{"akt_number": 1, "date": "25.10.2025", ...}'
```

**Генерация документа:**
```bash
curl -X POST http://192.168.1.112:8001/generate \
  -H "Content-Type: application/json" \
  -d '{"akt_number": 1, "date": "25.10.2025", ...}' \
  --output akt_1.docx
```

## 🐛 Troubleshooting

### Проблема: CORS ошибки в браузере
**Решение:** Добавьте CORS middleware (см. выше)

### Проблема: Не удается подключиться к PostgreSQL
**Решение:** 
- Проверьте, запущен ли PostgreSQL
- Проверьте настройки в `data-service/.env`

### Проблема: Шаблон не найден
**Решение:**
- Убедитесь, что `psa_1.docx` и `sort.docx` находятся в `document-service/templates/`

### Проблема: Порт занят
**Решение:**
- Измените порт в `.env` файле соответствующего сервиса
- Или остановите процесс, занимающий порт

## 🔐 Безопасность

- 🔒 Все данные форм хранятся локально в браузере (localStorage)
- 🔒 Связь между сервисами только через HTTP API
- 🔒 Рекомендуется настроить HTTPS для продакшена
- 🔒 Настройте CORS только для доверенных доменов

## 🚢 Развертывание

### Development:
```bash
python -m app.main  # для каждого сервиса
```

### Production:
```bash
uvicorn app.main:app --host 0.0.0.0 --port <PORT> --workers 4
```

### Docker Compose:
См. [START_ALL_SERVICES.md](START_ALL_SERVICES.md) для примера `docker-compose.yml`

## 📊 Статус

| Функция | Статус |
|---------|--------|
| Веб-интерфейс | ✅ Готово |
| Генерация ПСА | ✅ Готово |
| Сохранение ПСА в БД | ✅ Готово |
| Акты сортировки | ⏳ В разработке |

## 📞 Поддержка

При возникновении проблем:
1. Проверьте логи каждого сервиса
2. Проверьте `/health` endpoints
3. Проверьте конфигурацию в `.env` файлах
4. См. документацию конкретного сервиса

---

**Версия:** 2.1.0 (Microservices Architecture + Enhanced Configuration)  
**Дата:** 31.10.2025  
**Статус:** ✅ Готово к использованию

© 2025 AUTO-METALL

