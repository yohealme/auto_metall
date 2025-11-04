"""Генератор документов на основе шаблонов docx"""
import os
from pathlib import Path
from io import BytesIO
from docxtpl import DocxTemplate
from .models import AktRequest, SortItem
from .utils import weight_to_words, money_to_words


class DocumentGenerator:
    """Класс для генерации документов из шаблонов"""
    
    def __init__(self, template_path: str):
        """
        Инициализация генератора
        
        Args:
            template_path: Путь к файлу шаблона .docx
        """
        self.template_path = template_path
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Шаблон не найден: {template_path}")
    
    def generate_akt(self, data: AktRequest) -> BytesIO:
        """
        Генерирует приемосдаточный акт на основе данных
        
        Args:
            data: Данные для заполнения акта
            
        Returns:
            BytesIO объект с готовым документом
        """
        # Загружаем шаблон
        doc = DocxTemplate(self.template_path)
        
        # Подготавливаем контекст для шаблона
        context = data.model_dump()
        
        # Вычисляем итоговые значения
        total_netto = sum(item.weight_netto for item in data.items)
        total_summa = sum(item.summa for item in data.items)
        
        # Добавляем итоги в контекст
        context['total_netto'] = round(total_netto, 2)
        context['total_summa'] = round(total_summa, 2)
        
        # Преобразуем числа в слова
        context['weight_netto_prop'] = weight_to_words(total_netto)
        context['summa_prop'] = money_to_words(total_summa)
        
        # Заполняем шаблон
        doc.render(context)
        
        # Сохраняем в BytesIO
        output = BytesIO()
        doc.save(output)
        output.seek(0)
        
        return output
    
    def generate_sort_akt(self, data: SortItem, akt_sort_override: str = None) -> BytesIO:
        """
        Генерирует акт сортировки на основе данных
        
        Args:
            data: Данные для заполнения акта сортировки
            akt_sort_override: Переопределённое значение akt_sort (опционально)
            
        Returns:
            BytesIO объект с готовым документом
        """
        # Загружаем шаблон
        doc = DocxTemplate(self.template_path)
        
        # Подготавливаем контекст для шаблона
        context = data.model_dump()
        
        # Если передан akt_sort_override, используем его
        if akt_sort_override:
            context['akt_sort'] = akt_sort_override
        
        # Вычисляем weight_garbage
        total_weight_metal = sum(metal.weight_metall for metal in data.new_metal)
        weight_garbage = data.weight_waste_metal - total_weight_metal
        
        # Добавляем вычисляемые поля
        context['weight_garbage'] = round(weight_garbage, 2)
        context['garbage'] = f"отходы от {data.waste_metal}"
        
        # Заполняем шаблон
        doc.render(context)
        
        # Сохраняем в BytesIO
        output = BytesIO()
        doc.save(output)
        output.seek(0)
        
        return output


