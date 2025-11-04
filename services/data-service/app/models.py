"""Pydantic модели для валидации данных"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ItemData(BaseModel):
    """Модель элемента товара из акта ПСА"""
    name: str = Field(default="", description="Название металлолома")
    OKPO_code: Optional[str] = Field(default=None, description="Код ОКПО")
    weight_brutto: float = Field(..., description="Вес брутто")
    clogging: Optional[float] = Field(default=None, description="Засор")
    weight_netto: float = Field(..., description="Вес нетто")
    price: float = Field(..., description="Цена за тонну")
    summa: float = Field(..., description="Сумма (стоимость)")


class PsaAktRequest(BaseModel):
    """Модель запроса с актом ПСА"""
    akt_number: int = Field(..., description="Номер акта ПСА")
    date: str = Field(..., description="Дата акта ПСА")
    recipient_name: Optional[str] = Field(default=None)
    recipient_INN: Optional[int] = Field(default=None)
    deliverer_name: Optional[str] = Field(default=None)
    deliverer_INN: Optional[int] = Field(default=None)
    deliverer_bank: Optional[str] = Field(default=None)
    deliverer_IND: Optional[str] = Field(default=None)
    car: Optional[str] = Field(default=None)
    base: Optional[str] = Field(default=None)
    items: List[ItemData] = Field(..., description="Список товаров")


class RecordResponse(BaseModel):
    """Модель ответа о созданной записи"""
    id: int
    akt_psa_number: int
    akt_psa_date: str
    name: str
    weight_netto: float
    weight_brutto: float
    price: float
    cost: float
    remainder: float
    is_sold: bool


class BatchResponse(BaseModel):
    """Модель ответа при создании нескольких записей"""
    success: bool
    message: str
    records_created: int
    records: List[RecordResponse]


# Модели для /api/sort

class NewMetalItem(BaseModel):
    """Модель элемента нового металла после сортировки"""
    name_metal: str = Field(..., description="Название металла")
    weight_metall: float = Field(..., description="Вес металла (тонны)")


class SortItem(BaseModel):
    """Модель элемента акта сортировки"""
    akt_sort: str = Field(..., description="Номер акта сортировки")
    date_sort: str = Field(..., description="Дата сортировки")
    akt_psa: int = Field(..., description="Номер акта ПСА")
    date_psa: Optional[str] = Field(None, description="Дата акта ПСА")
    org_name: Optional[str] = Field(None, description="Название организации")
    site_manager: Optional[str] = Field(None, description="Начальник площадки")
    worker: Optional[str] = Field(None, description="Работник")
    waste_metal: str = Field(..., description="Исходный металл (отходы)")
    weight_waste_metal: float = Field(..., description="Вес отходов металла (тонны)")
    new_metal: List[NewMetalItem] = Field(..., description="Список отсортированных металлов")
    weight_garbage: Optional[float] = Field(None, description="Вес мусора (тонны)")
    garbage: Optional[str] = Field(None, description="Описание мусора")


class SortRequest(BaseModel):
    """Модель запроса на обработку актов сортировки"""
    sort_items: List[SortItem] = Field(..., description="Список актов сортировки")


class UnprocessedRecordResponse(BaseModel):
    """Модель ответа с непереработанной записью"""
    akt_psa_number: int = Field(..., description="Номер акта ПСА")
    name: str = Field(..., description="Название металла")
    weight_netto: float = Field(..., description="Вес нетто (тонны)")
    
    class Config:
        from_attributes = True


class ProcessingCountRequest(BaseModel):
    """Модель запроса для получения количества переработок по номерам ПСА"""
    psa_numbers: List[int] = Field(..., description="Массив номеров актов ПСА")


class ProcessingCountResponse(BaseModel):
    """Модель ответа с количеством переработок"""
    akt_psa_number: int = Field(..., description="Номер акта ПСА")
    count: int = Field(..., description="Количество записей с processing_akt_number")
    
    class Config:
        from_attributes = True


class SortedRecordResponse(BaseModel):
    """Модель ответа с данными о сортировке"""
    akt_psa_number: int = Field(..., description="Номер акта ПСА")
    akt_psa_date: str = Field(..., description="Дата акта ПСА")
    no_sort_metall: str = Field(..., description="Название несортированного металла")
    remainder: float = Field(..., description="Остаток (тонны)")
    sort_metall: str = Field(..., description="Название отсортированного металла")
    processing_akt_number: int = Field(..., description="Номер акта переработки")
    weight_sort_metall: float = Field(..., description="Вес отсортированного металла (тонны)")
    
    class Config:
        from_attributes = True


# Модели для комплексного обновления

class UpdateSortedMetal(BaseModel):
    """Модель для обновления отсортированного металла"""
    sort_metall: str = Field(..., description="Название отсортированного металла")
    weight_sort_metall: float = Field(..., description="Вес отсортированного металла (тонны)")


class InsertMetal(BaseModel):
    """Модель для вставки нового отсортированного металла"""
    sort_metall: str = Field(..., description="Название отсортированного металла")
    weight_sort_metall: float = Field(..., description="Вес отсортированного металла (тонны)")


class UpdateItem(BaseModel):
    """Модель элемента для комплексного обновления"""
    akt_psa_number: int = Field(..., description="Номер акта ПСА")
    akt_psa_date: str = Field(..., description="Дата акта ПСА")
    no_sort_metall: str = Field(..., description="Название несортированного металла")
    remainder: float = Field(..., description="Остаток (тонны)")
    processing_akt_number: str = Field(..., description="Номер акта переработки")
    date_sort: str = Field(..., description="Дата сортировки")
    update_sorted_metals: List[UpdateSortedMetal] = Field(default_factory=list, description="Металлы для обновления")
    insert_metals: List[InsertMetal] = Field(default_factory=list, description="Металлы для вставки")


class ComplexUpdateRequest(BaseModel):
    """Модель запроса для комплексного обновления"""
    update_items: List[UpdateItem] = Field(..., description="Список элементов для обновления")

