"""Конфигурация приложения"""
import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки приложения"""
    
    # Информация о сервисе
    SERVICE_TITLE: str = "Document Service"
    SERVICE_DESCRIPTION: str = "Микросервис для генерации приемосдаточных актов"
    SERVICE_VERSION: str = "1.0.0"
    
    # Настройки сервера
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    
    # Режим работы
    DEBUG: bool = False
    ENVIRONMENT: str = "production"  # production, development, testing
    
    # Настройки CORS
    CORS_ORIGINS: List[str] = [
        "http://192.168.1.112:3000",  # web-interface
        "http://localhost:3000"        # для локальной разработки
    ]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    # Пути к шаблонам
    TEMPLATE_DIR: Path = Path(__file__).parent.parent / "templates"
    PSA_TEMPLATE_NAME: str = "psa_1.docx"
    SORT_TEMPLATE_NAME: str = "sort.docx"
    
    # URL второго микросервиса (data-service)
    DATA_SERVICE_BASE_URL: str = "http://192.168.1.112:8100"
    SECOND_SERVICE_URL: str = "http://192.168.1.112:8100/api/sort"
    SECOND_SERVICE_PROCESSING_COUNT_URL: str = "http://192.168.1.112:8100/api/records/processing-count"
    SECOND_SERVICE_SORTED_FOR_PERIOD_URL: str = "http://192.168.1.112:8100/api/records/sorted-for-period"
    SECOND_SERVICE_TIMEOUT: float = 30.0
    SECOND_SERVICE_RETRY_ATTEMPTS: int = 3
    SECOND_SERVICE_RETRY_DELAY: float = 1.0  # секунды
    
    # Настройки генерации документов
    DEFAULT_ZIP_FILENAME: str = "sort_documents.zip"
    DEFAULT_ZIP_UPDATE_FILENAME: str = "sort_documents_update.zip"
    PSA_FILENAME_TEMPLATE: str = "akt_{akt_number}_{date}.docx"
    SORT_FILENAME_TEMPLATE: str = "akt_sort_{akt_sort}_{date}.docx"
    
    # Настройки валидации
    ALLOW_NEGATIVE_GARBAGE: bool = False
    
    # Настройки логирования
    LOG_LEVEL: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    @property
    def PSA_TEMPLATE_PATH(self) -> Path:
        """Полный путь к шаблону приемосдаточного акта"""
        return self.TEMPLATE_DIR / self.PSA_TEMPLATE_NAME
    
    @property
    def SORT_TEMPLATE_PATH(self) -> Path:
        """Полный путь к шаблону акта сортировки"""
        return self.TEMPLATE_DIR / self.SORT_TEMPLATE_NAME
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Глобальный экземпляр настроек
settings = Settings()

