"""Pydantic модели для валидации входящих данных"""
from pydantic import BaseModel, Field
from typing import List, Optional


class Item(BaseModel):
    """Модель товарной позиции в акте"""
    name: str = Field(default="", description="Наименование товара")
    OKPO_code: str = Field(default="", description="Код ОКПО")
    weight_brutto: float = Field(default=0, description="Вес брутто")
    clogging: float = Field(default=0, description="Засор")
    weight_netto: float = Field(default=0, description="Вес нетто")
    price: float = Field(default=0, description="Цена за единицу")
    summa: float = Field(default=0, description="Сумма")


class AktRequest(BaseModel):
    """Модель запроса на генерацию приемосдаточного акта"""
    akt_number: int = Field(..., description="Номер акта")
    date: str = Field(default="", description="Дата акта")
    recipient_name: str = Field(default="", description="Наименование получателя")
    recipient_INN: int = Field(..., description="ИНН получателя")
    deliverer_name: str = Field(..., description="Наименование поставщика")
    deliverer_INN: int = Field(..., description="ИНН поставщика")
    deliverer_bank: str = Field(default="", description="Банк поставщика")
    deliverer_IND: str = Field(default="", description="Индекс поставщика")
    car: str = Field(default="", description="Автомобиль")
    base: str = Field(default="договор", description="Основание")
    items: List[Item] = Field(..., description="Список товарных позиций")


class NewMetal(BaseModel):
    """Модель нового металла в акте сортировки"""
    name_metal: str = Field(default="", description="Название металла")
    weight_metall: float = Field(default=0, description="Вес металла")


class SortItem(BaseModel):
    """Модель элемента акта сортировки"""
    akt_sort: Optional[str] = Field(None, description="Номер акта сортировки (генерируется автоматически)")
    date_sort: str = Field(default="", description="Дата сортировки")
    akt_psa: int = Field(..., description="Номер акта ПСА")
    date_psa: str = Field(default="", description="Дата ПСА")
    org_name: str = Field(default="", description="Название организации")
    site_manager: str = Field(default="", description="Начальник площадки")
    worker: str = Field(default="", description="Работник")
    waste_metal: str = Field(default="", description="Отходы металла")
    weight_waste_metal: float = Field(..., description="Вес отходов металла")
    new_metal: List[NewMetal] = Field(..., description="Список нового металла")


class SortRequest(BaseModel):
    """Модель запроса на обработку актов сортировки"""
    sort_items: List[SortItem] = Field(..., description="Список актов сортировки")


