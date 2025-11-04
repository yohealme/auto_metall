# SQL Скрипты для PostgreSQL

Скрипты для настройки базы данных PostgreSQL для системы учета металлолома.

## Порядок выполнения

### 1. Создание базы данных и пользователя

Выполните скрипт `01_create_database_and_user.sql` от имени суперпользователя PostgreSQL (обычно `postgres`):

```bash
# Windows (PowerShell)
psql -U postgres -f services\data-service\sql\01_create_database_and_user.sql

# Linux/Mac
psql -U postgres -f services/data-service/sql/01_create_database_and_user.sql
```

Или через интерактивную консоль:
```bash
psql -U postgres
\i services/data-service/sql/01_create_database_and_user.sql
```

**Созданные объекты:**
- База данных: `auto_metall_db`
- Пользователь: `auto_metall_user`
- Пароль: `auto_metall_password_2024`

### 2. Создание таблиц

Выполните скрипт `02_create_tables.sql` в созданной базе данных:

```bash
# Windows (PowerShell)
psql -U auto_metall_user -d auto_metall_db -f services\data-service\sql\02_create_tables.sql

# Linux/Mac
psql -U auto_metall_user -d auto_metall_db -f services/data-service/sql/02_create_tables.sql
```

**Созданные таблицы:**
- `metall_records` - основная таблица учета металлолома

### 3. Предоставление прав (опционально)

Если скрипт `02_create_tables.sql` был выполнен от имени суперпользователя, необходимо предоставить права:

```bash
psql -U postgres -d auto_metall_db -f services\data-service\sql\03_grant_privileges.sql
```

## Структура базы данных

### Таблица: metall_records

Основная таблица учета металлолома с информацией о приемке и переработке.

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | SERIAL | Первичный ключ |
| akt_psa_number | INTEGER | Номер акта ПСА |
| akt_psa_date | DATE | Дата акта ПСА |
| name | VARCHAR(255) | Название металлолома |
| weight_netto | NUMERIC(10,2) | Вес нетто (тонны) |
| weight_brutto | NUMERIC(10,2) | Вес брутто (тонны) |
| price | NUMERIC(12,2) | Цена за тонну (рубли) |
| cost | NUMERIC(15,2) | Стоимость (рубли) |
| remainder | NUMERIC(10,2) | Остаток (тонны) |
| processing_date | DATE | Дата переработки |
| processing_akt_number | INTEGER | Номер акта переработки |
| is_sold | BOOLEAN | Продан (TRUE) или нет (FALSE) |
| created_at | TIMESTAMP | Дата создания записи |
| updated_at | TIMESTAMP | Дата обновления записи |

## Подключение к базе данных

**Строка подключения:**
```
postgresql://auto_metall_user:auto_metall_password_2024@192.168.1.112:5432/auto_metall_db
```

**Python (psycopg2):**
```python
import psycopg2

conn = psycopg2.connect(
    host="192.168.1.112",
    port=5432,
    database="auto_metall_db",
    user="auto_metall_user",
    password="auto_metall_password_2024"
)
```

**SQLAlchemy:**
```python
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql://auto_metall_user:auto_metall_password_2024@192.168.1.112:5432/auto_metall_db"
)
```

## Примеры запросов

### Вставка записи о металлоломе

```sql
INSERT INTO metall_records (
    akt_psa_number, akt_psa_date, name, 
    weight_netto, weight_brutto, price, cost, remainder
) VALUES (
    1, '2024-10-19', 'Лом черных металлов',
    95.00, 100.00, 1000.00, 95000.00, 95.00
) RETURNING id;
```

### Обновление данных о переработке

```sql
UPDATE metall_records
SET 
    processing_date = '2024-10-20',
    processing_akt_number = 5,
    remainder = remainder - 50.00,
    updated_at = CURRENT_TIMESTAMP
WHERE id = 1;
```

### Пометка записи как проданной

```sql
UPDATE metall_records
SET 
    is_sold = TRUE,
    remainder = 0,
    updated_at = CURRENT_TIMESTAMP
WHERE id = 1;
```

### Получение всех непроданных записей

```sql
SELECT * 
FROM metall_records
WHERE is_sold = FALSE
ORDER BY akt_psa_date DESC;
```

### Получение записей с остатками

```sql
SELECT * 
FROM metall_records
WHERE remainder > 0
ORDER BY akt_psa_date DESC;
```

### Получение записей за период

```sql
SELECT * 
FROM metall_records
WHERE akt_psa_date BETWEEN '2024-10-01' AND '2024-10-31'
ORDER BY akt_psa_date DESC;
```

### Получение записей за текущий месяц

```sql
SELECT * 
FROM metall_records
WHERE akt_psa_date >= DATE_TRUNC('month', CURRENT_DATE)
  AND akt_psa_date < DATE_TRUNC('month', CURRENT_DATE) + INTERVAL '1 month'
ORDER BY akt_psa_date DESC;
```

### Поиск по номеру акта ПСА

```sql
SELECT * 
FROM metall_records
WHERE akt_psa_number = 1;
```

### Статистика по металлолому

```sql
SELECT 
    name,
    COUNT(*) as total_records,
    SUM(weight_netto) as total_weight_netto,
    SUM(cost) as total_cost,
    SUM(remainder) as total_remainder
FROM metall_records
GROUP BY name
ORDER BY total_cost DESC;
```

### Отчет по проданным и непроданным

```sql
SELECT 
    is_sold,
    COUNT(*) as count,
    SUM(weight_netto) as total_weight,
    SUM(cost) as total_cost
FROM metall_records
GROUP BY is_sold;
```

## Безопасность

⚠️ **ВАЖНО:** Пароль `auto_metall_password_2024` используется только для примера. 

Для production-среды:
1. Измените пароль на более надежный
2. Используйте переменные окружения для хранения учетных данных
3. Настройте SSL-соединение с базой данных
4. Ограничьте доступ по IP в `pg_hba.conf`

## Удаление (если нужно начать заново)

```sql
-- Подключиться как суперпользователь
DROP DATABASE IF EXISTS auto_metall_db;
DROP USER IF EXISTS auto_metall_user;
```

## Примечания

- Поле `remainder` (остаток) изначально равно `weight_netto` и уменьшается при переработке
- Поле `is_sold` по умолчанию `FALSE`, меняется на `TRUE` при продаже
- Поля `processing_date` и `processing_akt_number` заполняются при переработке металлолома
- Все денежные значения хранятся в рублях
- Все весовые значения хранятся в тоннах
- **Формат даты**: `DATE` - использовать формат `'YYYY-MM-DD'` (например: `'2024-10-19'`)
- PostgreSQL автоматически конвертирует дату при вставке и позволяет использовать функции для работы с датами

