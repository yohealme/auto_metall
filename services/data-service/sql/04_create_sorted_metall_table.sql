-- Скрипт для создания таблицы отсортированных металлов
-- Выполнять в базе данных auto_metall_db от имени auto_metall_user


-- Создание таблицы для хранения металлов после сортировки
CREATE TABLE IF NOT EXISTS sorted_metall_records (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    weight_netto NUMERIC(10, 2),
    remainder NUMERIC(10, 2) DEFAULT 0,
    processing_date DATE,
    processing_akt_number INTEGER,
    is_sold BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- Комментарии к таблице
COMMENT ON TABLE sorted_metall_records IS 'Таблица учета металлолома после сортировки';

-- Комментарии к колонкам
COMMENT ON COLUMN sorted_metall_records.id IS 'Первичный ключ';
COMMENT ON COLUMN sorted_metall_records.name IS 'Название металлолома после сортировки';
COMMENT ON COLUMN sorted_metall_records.weight_netto IS 'Вес нетто (тонны)';
COMMENT ON COLUMN sorted_metall_records.remainder IS 'Остаток (тонны)';
COMMENT ON COLUMN sorted_metall_records.processing_date IS 'Дата переработки';
COMMENT ON COLUMN sorted_metall_records.processing_akt_number IS 'Номер акта переработки';
COMMENT ON COLUMN sorted_metall_records.is_sold IS 'Продан (TRUE) или нет (FALSE)';
COMMENT ON COLUMN sorted_metall_records.created_at IS 'Дата и время создания записи';
COMMENT ON COLUMN sorted_metall_records.updated_at IS 'Дата и время обновления записи';

