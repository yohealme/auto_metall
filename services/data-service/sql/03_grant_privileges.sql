-- Скрипт для предоставления прав пользователю на таблицы
-- Выполнять в базе данных auto_metall_db от имени суперпользователя

-- Предоставление прав на таблицу
GRANT ALL PRIVILEGES ON TABLE metall_records TO auto_metall_user;

-- Предоставление прав на последовательность (для SERIAL)
GRANT USAGE, SELECT ON SEQUENCE metall_records_id_seq TO auto_metall_user;

-- Предоставление прав на схему public
GRANT ALL ON SCHEMA public TO auto_metall_user;

