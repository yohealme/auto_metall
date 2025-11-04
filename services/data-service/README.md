# Data Service

Микросервис для работы с PostgreSQL - учет металлолома.

## Возможности

- Приём JSON данных с актами ПСА через HTTP POST
- Автоматическая запись данных в PostgreSQL
- Автоматическое заполнение полей:
  - `remainder = weight_netto`
  - `is_sold = false`
  - `processing_date = null`
  - `processing_akt_number = null`
- Проверка подключения к базе данных

## Установка и запуск

### Предварительные требования

1. PostgreSQL установлен и запущен
2. База данных и таблицы созданы (см. `sql/README.md`)

### Локально (без Docker)

```bash
# Установка зависимостей
cd services/data-service
pip install -r requirements.txt

# Настройка переменных окружения
# Скопируйте .env.example в .env и отредактируйте при необходимости
copy .env.example .env

# Запуск сервиса
python -m app.main
```

Сервис будет доступен по адресу: http://192.168.1.112:8100

## API Endpoints

### GET /
Проверка работоспособности сервиса

**Response:**
```json
{
  "service": "Data Service",
  "status": "running",
  "version": "1.0.0",
  "description": "Микросервис для работы с PostgreSQL"
}
```

### GET /health
Проверка здоровья сервиса и подключения к БД

**Response:**
```json
{
  "status": "healthy",
  "database_connected": true,
  "database_host": "192.168.1.112",
  "database_name": "auto_metall_db"
}
```

### POST /api/psa
Создание записей в БД из акта ПСА

**Request Body (JSON):**
```json
{
  "akt_number": 1,
  "date": "19.10.2024",
  "recipient_name": "ООО Рога и копыта",
  "recipient_INN": 502203063564,
  "deliverer_name": "AAA",
  "deliverer_INN": 502203063566,
  "deliverer_bank": "Сбербанк",
  "deliverer_IND": "123456",
  "car": "КАМАЗ А123БВ",
  "base": "договор",
  "items": [
    {
      "name": "Металлолом",
      "OKPO_code": "12345",
      "weight_brutto": 100,
      "clogging": 5,
      "weight_netto": 95,
      "price": 1000,
      "summa": 95000
    },
    {
      "name": "Лом черных металлов",
      "OKPO_code": "12346",
      "weight_brutto": 50,
      "clogging": 2,
      "weight_netto": 48,
      "price": 1200,
      "summa": 57600
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "message": "Успешно создано 2 записей",
  "records_created": 2,
  "records": [
    {
      "id": 1,
      "akt_psa_number": 1,
      "akt_psa_date": "2024-10-19",
      "name": "Металлолом",
      "weight_netto": 95.0,
      "weight_brutto": 100.0,
      "price": 1000.0,
      "cost": 95000.0,
      "remainder": 95.0,
      "is_sold": false
    },
    {
      "id": 2,
      "akt_psa_number": 1,
      "akt_psa_date": "2024-10-19",
      "name": "Лом черных металлов",
      "weight_netto": 48.0,
      "weight_brutto": 50.0,
      "price": 1200.0,
      "cost": 57600.0,
      "remainder": 48.0,
      "is_sold": false
    }
  ]
}
```

**Логика обработки:**
- Для каждого элемента в массиве `items` создается отдельная запись в БД
- `remainder` автоматически устанавливается равным `weight_netto`
- `is_sold` автоматически устанавливается в `false`
- `processing_date` и `processing_akt_number` устанавливаются в `null`
- Если `name` пустое, используется "Без названия"
- Если `date` пустая или некорректная, используется текущая дата

### POST /api/sort
Обработка данных о сортировке металлолома

**Логика обработки:**
1. Для каждого элемента в `sort_items`:
   - **INSERT** - создаются новые записи из массива `new_metal`
   - **UPDATE** - обновляется исходная запись `waste_metal` (уменьшается остаток)

**Request Body:**
```json
{
  "sort_items": [
    {
      "akt_sort": 1,
      "date_sort": "21.10.2024",
      "akt_psa": 123,
      "waste_metal": "Лом черных металлов",
      "weight_waste_metal": 1010.5,
      "new_metal": [
        {
          "name_metal": "Сталь 3А",
          "weight_metall": 80.0
        },
        {
          "name_metal": "Чугун",
          "weight_metall": 15.0
        }
      ]
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Обработано 1 элементов сортировки",
  "processed_count": 1,
  "results": [
    {
      "akt_sort": 1,
      "inserted_count": 2,
      "inserted_records": [
        {
          "id": 2,
          "akt_psa_number": 123,
          "name": "Сталь 3А",
          "weight_netto": 80.0,
          "remainder": 80.0
        }
      ],
      "updated_record": {
        "id": 1,
        "akt_psa_number": 123,
        "name": "Лом черных металлов",
        "remainder": 39.5,
        "processing_date": "2024-10-21",
        "processing_akt_number": 1
      }
    }
  ]
}
```

**SQL операции:**

1. **INSERT для new_metal** (для каждого элемента):
   ```sql
   INSERT INTO metall_records (
       akt_psa_number, akt_psa_date, name,
       weight_netto, remainder, ...
   ) VALUES (
       123, '2024-10-21', 'Сталь 3А',
       80.0, 80.0, ...
   )
   ```

2. **UPDATE для waste_metal**:
   ```sql
   UPDATE metall_records
   SET remainder = remainder - 1010.5,
       processing_date = '2024-10-21',
       processing_akt_number = 1
   WHERE akt_psa_number = 123 
     AND name = 'Лом черных металлов'
   ```

**Особенности:**
- Динамическая обработка любого количества элементов в `sort_items`
- Подробный вывод в консоль сервера
- Возвращает информацию о всех созданных и обновленных записях
- См. подробности в [SQL_QUERIES.md](SQL_QUERIES.md) и [TESTING.md](TESTING.md)

### POST /api/stub
Эндпоинт-заглушка для приема данных от document-service

**Request Body:** любой JSON

**Response:**
```json
{
  "status": "ok",
  "message": "Данные получены",
  "received_items": 2
}
```

## Структура проекта

```
data-service/
├── app/
│   ├── __init__.py         # Инициализация пакета
│   ├── main.py             # FastAPI приложение
│   ├── models.py           # Pydantic модели
│   └── database.py         # Работа с PostgreSQL
├── sql/                    # SQL скрипты для создания БД
├── requirements.txt        # Зависимости
├── .env.example           # Пример конфигурации
└── README.md              # Документация
```

## Переменные окружения

Создайте файл `.env` в корне `data-service/` со следующими переменными:

```env
DATABASE_HOST=192.168.1.112
DATABASE_PORT=5432
DATABASE_NAME=auto_metall_db
DATABASE_USER=auto_metall_user
DATABASE_PASSWORD=auto_metall_password_2024
```

## Примеры использования

### Отправка данных через curl

```bash
curl -X POST http://192.168.1.112:8100/api/psa \
  -H "Content-Type: application/json" \
  -d @C:\Users\Leonid\Documents\auto-metall\psa_akt.json
```

### Отправка данных через Python

```python
import requests

with open('psa_akt.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

response = requests.post('http://192.168.1.112:8100/api/psa', json=data)
print(response.json())
```

### Проверка здоровья сервиса

```bash
curl http://192.168.1.112:8100/health
```

### Тестирование POST /api/sort

```bash
# Используйте bat-файл для быстрого теста
cd services\data-service
test_sort.bat

# Или через curl
curl -X POST http://192.168.1.112:8100/api/sort -H "Content-Type: application/json" -d @sort_test.json
```

## Технологии

- **FastAPI** - современный веб-фреймворк
- **psycopg2** - PostgreSQL драйвер для Python
- **Pydantic** - валидация данных
- **Uvicorn** - ASGI сервер

## Обработка ошибок

Сервис возвращает HTTP 500 с описанием ошибки, если:
- Не удается подключиться к базе данных
- Ошибка при вставке данных
- Некорректный формат данных

## Маппинг полей

| JSON поле | Поле в БД | Примечание |
|-----------|-----------|------------|
| akt_number | akt_psa_number | Номер акта |
| date | akt_psa_date | Дата (конвертируется в формат DATE) |
| items[].name | name | Название |
| items[].weight_netto | weight_netto | Вес нетто |
| items[].weight_brutto | weight_brutto | Вес брутто |
| items[].price | price | Цена |
| items[].summa | cost | Стоимость |
| - | remainder | = weight_netto (автоматически) |
| - | is_sold | = false (автоматически) |
| - | processing_date | = null (автоматически) |
| - | processing_akt_number | = null (автоматически) |

## Отладка

Для просмотра логов запросов к БД можно включить debug режим в `database.py`.

## Безопасность

⚠️ **ВАЖНО:**
- Не храните пароли в коде
- Используйте `.env` файл для конфигурации
- Добавьте `.env` в `.gitignore`
- Для production используйте более безопасные методы хранения секретов

