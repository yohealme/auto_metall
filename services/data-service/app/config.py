"""Конфигурация приложения и подключения к БД"""
import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки приложения"""
    
    # Информация о сервисе
    app_name: str = "Data Service"
    app_version: str = "1.0.0"
    app_description: str = "Микросервис для работы с PostgreSQL - учет металлолома"
    
    # Настройки сервера
    app_host: str = "0.0.0.0"
    app_port: int = 8100
    
    # Режим работы
    debug: bool = False
    environment: str = "production"  # production, development, testing
    
    # Настройки CORS
    cors_origins: List[str] = [
        "http://192.168.1.112:3000",  # web-interface
        "http://localhost:3000"        # для локальной разработки
    ]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]
    
    # Настройки PostgreSQL
    database_host: str = "192.168.1.94"
    database_port: int = 5432
    database_name: str = "auto_metall_db"
    database_user: str = "auto_metall_user"
    database_password: str = "auto_metall_password_2024"
    
    # Настройки логирования
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Глобальный объект настроек
settings = Settings()

