-- Скрипт для создания базы данных и пользователя
-- Выполнять от имени суперпользователя (postgres)

-- Создание нового пользователя
CREATE USER auto_metall_user WITH PASSWORD 'auto_metall_password_2024';

-- Создание новой базы данных
CREATE DATABASE auto_metall_db
    WITH 
    OWNER = auto_metall_user
    ENCODING = 'UTF8'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

-- Предоставление привилегий пользователю
GRANT ALL PRIVILEGES ON DATABASE auto_metall_db TO auto_metall_user;

-- Комментарий к базе данных
COMMENT ON DATABASE auto_metall_db IS 'База данных для системы учета металлолома';

