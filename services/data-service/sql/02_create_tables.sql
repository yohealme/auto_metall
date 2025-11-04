-- Скрипт для создания таблиц
-- Выполнять в базе данных auto_metall_db от имени auto_metall_user


-- Создание основной таблицы учета металлолома
CREATE TABLE IF NOT EXISTS metall_records (
    id SERIAL PRIMARY KEY,
    akt_psa_number INTEGER NOT NULL,
    akt_psa_date DATE NOT NULL,
    name VARCHAR(255) NOT NULL,
    weight_netto NUMERIC(10, 2) ,
    weight_brutto NUMERIC(10, 2) ,
    price NUMERIC(12, 2),
    cost NUMERIC(15, 2),
    remainder NUMERIC(10, 2) DEFAULT 0,
    processing_date DATE,
    processing_akt_number INTEGER,
    is_sold BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Создание индексов для ускорения поиска
CREATE INDEX idx_metall_akt_psa_number ON metall_records(akt_psa_number);
CREATE INDEX idx_metall_akt_psa_date ON metall_records(akt_psa_date);
CREATE INDEX idx_metall_name ON metall_records(name);
CREATE INDEX idx_metall_is_sold ON metall_records(is_sold);
CREATE INDEX idx_metall_processing_date ON metall_records(processing_date);
CREATE INDEX idx_metall_created_at ON metall_records(created_at);

-- Комментарии к таблице
COMMENT ON TABLE metall_records IS 'Таблица учета металлолома';

-- Комментарии к колонкам
COMMENT ON COLUMN metall_records.id IS 'Первичный ключ';
COMMENT ON COLUMN metall_records.akt_psa_number IS 'Номер акта ПСА';
COMMENT ON COLUMN metall_records.akt_psa_date IS 'Дата акта ПСА';
COMMENT ON COLUMN metall_records.name IS 'Название металлолома';
COMMENT ON COLUMN metall_records.weight_netto IS 'Вес нетто (тонны)';
COMMENT ON COLUMN metall_records.weight_brutto IS 'Вес брутто (тонны)';
COMMENT ON COLUMN metall_records.price IS 'Цена за тонну (рубли)';
COMMENT ON COLUMN metall_records.cost IS 'Стоимость (рубли)';
COMMENT ON COLUMN metall_records.remainder IS 'Остаток (тонны)';
COMMENT ON COLUMN metall_records.processing_date IS 'Дата переработки';
COMMENT ON COLUMN metall_records.processing_akt_number IS 'Номер акта переработки';
COMMENT ON COLUMN metall_records.is_sold IS 'Продан (TRUE) или нет (FALSE)';
COMMENT ON COLUMN metall_records.created_at IS 'Дата и время создания записи';
COMMENT ON COLUMN metall_records.updated_at IS 'Дата и время обновления записи';

