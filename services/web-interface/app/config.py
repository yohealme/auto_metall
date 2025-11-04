"""Конфигурация веб-интерфейса"""
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки веб-интерфейса"""
    
    # Информация о сервисе
    APP_NAME: str = "Web Interface"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Веб-интерфейс для управления документами и данными AUTO-METALL"
    
    # Настройки сервера
    HOST: str = "0.0.0.0"
    PORT: int = 3000
    
    # Режим работы
    DEBUG: bool = False
    ENVIRONMENT: str = "production"  # production, development, testing
    
    # URL микросервисов
    DOCUMENT_SERVICE_URL: str = "http://192.168.1.112:8001"
    DATA_SERVICE_URL: str = "http://192.168.1.112:8100"
    
    # Таймауты для запросов к микросервисам
    SERVICE_TIMEOUT: float = 60.0  # секунды
    SERVICE_RETRY_ATTEMPTS: int = 3
    SERVICE_RETRY_DELAY: float = 1.0  # секунды
    
    # Настройки логирования
    LOG_LEVEL: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Настройки безопасности
    ENABLE_CORS: bool = False  # веб-интерфейс обычно не нуждается в CORS
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Глобальный экземпляр настроек
settings = Settings()

