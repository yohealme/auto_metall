"""FastAPI приложение для генерации документов"""
import zipfile
import httpx
from io import BytesIO
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from .models import AktRequest, SortRequest
from .generator import DocumentGenerator
from .config import settings

# Инициализация FastAPI приложения
app = FastAPI(
    title=settings.SERVICE_TITLE,
    description=settings.SERVICE_DESCRIPTION,
    version=settings.SERVICE_VERSION
)

# Настройка CORS для веб-интерфейса
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Инициализация генераторов документов
try:
    psa_generator = DocumentGenerator(str(settings.PSA_TEMPLATE_PATH))
except FileNotFoundError as e:
    print(f"Ошибка инициализации PSA генератора: {e}")
    psa_generator = None

try:
    sort_generator = DocumentGenerator(str(settings.SORT_TEMPLATE_PATH))
except FileNotFoundError as e:
    print(f"Ошибка инициализации Sort генератора: {e}")
    sort_generator = None


@app.get("/")
async def root():
    """Главная страница - проверка работоспособности сервиса"""
    return {
        "service": settings.SERVICE_TITLE,
        "status": "running",
        "version": settings.SERVICE_VERSION
    }


@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    psa_template_exists = settings.PSA_TEMPLATE_PATH.exists()
    sort_template_exists = settings.SORT_TEMPLATE_PATH.exists()
    
    return {
        "status": "healthy" if (psa_generator and sort_generator) else "partially_healthy",
        "psa_template_exists": psa_template_exists,
        "sort_template_exists": sort_template_exists,
        "psa_template_path": str(settings.PSA_TEMPLATE_PATH),
        "sort_template_path": str(settings.SORT_TEMPLATE_PATH),
        "second_service_url": settings.SECOND_SERVICE_URL
    }


@app.post("/generate")
async def generate_document(data: AktRequest):
    """
    Генерирует приемосдаточный акт на основе переданных данных
    
    Args:
        data: Данные для заполнения акта
        
    Returns:
        Файл .docx для скачивания
    """
    if not psa_generator:
        raise HTTPException(
            status_code=500, 
            detail="Генератор документов недоступен. Проверьте наличие шаблона."
        )
    
    try:
        # Генерируем документ
        document = psa_generator.generate_akt(data)
        
        # Формируем имя файла
        filename = f"akt_{data.akt_number}_{data.date.replace('.', '_')}.docx"
        
        # Возвращаем файл
        return StreamingResponse(
            document,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка генерации документа: {str(e)}")


@app.post("/process")
async def process_sort_documents(data: SortRequest):
    """
    Обрабатывает акты сортировки: генерирует документы и отправляет данные во второй микросервис
    
    Args:
        data: Данные актов сортировки
        
    Returns:
        ZIP архив с документами для каждого элемента sort_items
    """
    if not sort_generator:
        raise HTTPException(
            status_code=500,
            detail="Генератор документов сортировки недоступен. Проверьте наличие шаблона sort.docx"
        )
    
    try:
        # Шаг 1: Собираем уникальные номера ПСА
        psa_numbers = list(set([item.akt_psa for item in data.sort_items]))
        
        # Шаг 2: Запрашиваем счётчики обработки у второго микросервиса
        async with httpx.AsyncClient(timeout=settings.SECOND_SERVICE_TIMEOUT) as client:
            try:
                count_response = await client.post(
                    settings.SECOND_SERVICE_PROCESSING_COUNT_URL,
                    json={"psa_numbers": psa_numbers}
                )
                
                if count_response.status_code != 200:
                    raise HTTPException(
                        status_code=502,
                        detail=f"Второй микросервис (processing-count) вернул код {count_response.status_code}. Ожидался 200."
                    )
                
                count_data = count_response.json()
                
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Ошибка связи со вторым микросервисом (processing-count): {str(e)}"
                )
        
        # Шаг 3: Создаём словарь счётчиков {akt_psa_number: count}
        count_dict = {}
        if "records" in count_data:
            for record in count_data["records"]:
                count_dict[record["akt_psa_number"]] = record["count"]
        
        # Шаг 4: Обрабатываем каждый элемент sort_items
        items_with_garbage = []
        for item in data.sort_items:
            item_dict = item.model_dump()
            
            # Получаем текущий count для данного akt_psa
            current_count = count_dict.get(item.akt_psa, 0)
            
            # Формируем akt_sort = akt_psa.(count + 1)
            new_count = current_count + 1
            item_dict['akt_sort'] = f"{item.akt_psa}.{new_count}"
            
            # Обновляем счётчик в словаре
            count_dict[item.akt_psa] = new_count
            
            # Вычисляем weight_garbage
            total_weight_metal = sum(metal.weight_metall for metal in item.new_metal)
            weight_garbage = item.weight_waste_metal - total_weight_metal
            
            # Валидация: вес мусора не может быть отрицательным
            if weight_garbage < 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"Ошибка в акте сортировки №{item_dict['akt_sort']}: указан неверный вес отсортированных позиций. "
                           f"Сумма весов металлов ({total_weight_metal} тн) превышает вес отходов ({item.weight_waste_metal} тн)."
                )
            
            # Добавляем вычисляемые поля
            item_dict['weight_garbage'] = round(weight_garbage, 2)
            item_dict['garbage'] = f"отходы от {item.waste_metal}"
            
            items_with_garbage.append(item_dict)
        
        # Отправляем данные во второй микросервис
        payload = {"sort_items": items_with_garbage}
        
        async with httpx.AsyncClient(timeout=settings.SECOND_SERVICE_TIMEOUT) as client:
            try:
                response = await client.post(settings.SECOND_SERVICE_URL, json=payload)
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=502,
                        detail=f"Второй микросервис вернул код {response.status_code}. Ожидался 200."
                    )
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Ошибка связи со вторым микросервисом: {str(e)}"
                )
        
        # Генерируем документы для каждого элемента sort_items
        # Используем те же akt_sort, что были сформированы в items_with_garbage
        documents = []
        for idx, item in enumerate(data.sort_items):
            # Получаем akt_sort из обработанных данных (по индексу)
            akt_sort_value = items_with_garbage[idx]['akt_sort']
            
            # Генерируем документ с обновлённым akt_sort
            doc = sort_generator.generate_sort_akt(item, akt_sort_override=akt_sort_value)
            filename = f"akt_sort_{akt_sort_value}_{item.date_sort.replace('.', '_')}.docx"
            documents.append((filename, doc))
        
        # Создаём ZIP архив
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for filename, doc_content in documents:
                zip_file.writestr(filename, doc_content.getvalue())
        
        zip_buffer.seek(0)
        
        # Возвращаем ZIP архив
        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=sort_documents.zip"}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка обработки документов: {str(e)}")


@app.post("/generate-sort-documents")
async def generate_sort_documents(data: dict):
    """
    Генерирует документы сортировки без отправки во второй микросервис
    
    Принимает готовые данные актов сортировки и генерирует документы.
    Используется для обновления существующих актов.
    
    Args:
        data: JSON с данными актов сортировки
        
    Returns:
        ZIP архив с документами для каждого элемента update_items
    """
    if not sort_generator:
        raise HTTPException(
            status_code=500,
            detail="Генератор документов сортировки недоступен. Проверьте наличие шаблона sort.docx"
        )
    
    try:
        update_items = data.get("update_items", [])
        
        if not update_items:
            raise HTTPException(
                status_code=400,
                detail="Список update_items пуст"
            )
        
        documents = []
        
        for item_data in update_items:
            # Объединяем update_sorted_metals и insert_metals в один массив new_metal
            update_sorted_metals = item_data.get("update_sorted_metals", [])
            insert_metals = item_data.get("insert_metals", [])
            
            new_metal = []
            total_sorted_weight = 0  # Сумма весов всех отсортированных металлов
            
            for metal in update_sorted_metals:
                weight = metal.get("weight_sort_metall", 0)
                new_metal.append({
                    "name_metal": metal.get("sort_metall", ""),
                    "weight_metall": weight
                })
                total_sorted_weight += weight
            
            for metal in insert_metals:
                weight = metal.get("weight_sort_metall", 0)
                new_metal.append({
                    "name_metal": metal.get("sort_metall", ""),
                    "weight_metall": weight
                })
                total_sorted_weight += weight
            
            # Вычисляем weight_waste_metal = remainder + сумма всех weight_sort_metall
            remainder = item_data.get("remainder", 0)
            weight_waste_metal = remainder + total_sorted_weight
            
            # Создаём объект SortItem для генератора
            from .models import SortItem, NewMetal
            
            sort_item = SortItem(
                akt_psa=item_data.get("akt_psa_number"),
                date_sort=item_data.get("date_sort", ""),
                date_psa=item_data.get("akt_psa_date", ""),
                org_name=item_data.get("org_name", ""),
                site_manager=item_data.get("site_manager", ""),
                worker=item_data.get("worker", ""),
                waste_metal=item_data.get("no_sort_metall", ""),
                weight_waste_metal=weight_waste_metal,
                new_metal=[NewMetal(**metal) for metal in new_metal]
            )
            
            # Используем processing_akt_number как akt_sort
            akt_sort_value = item_data.get("processing_akt_number", "")
            
            # Генерируем документ
            doc = sort_generator.generate_sort_akt(sort_item, akt_sort_override=akt_sort_value)
            
            # Формируем имя файла
            date_sort = item_data.get("date_sort", "").replace(".", "_")
            filename = f"akt_sort_{akt_sort_value}_{date_sort}.docx"
            documents.append((filename, doc))
        
        # Создаём ZIP архив
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for filename, doc_content in documents:
                zip_file.writestr(filename, doc_content.getvalue())
        
        zip_buffer.seek(0)
        
        # Возвращаем ZIP архив
        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=sort_documents_update.zip"}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка генерации документов: {str(e)}")


@app.get("/sort-cards")
async def create_sort_cards(start_date: str, end_date: str):
    """
    Формирует карточки актов сортировки из записей data-service
    
    Вызывает метод /api/records/sorted-for-period из data-service,
    затем группирует записи по no_sort_metall и processing_akt_number,
    объединяя записи с одинаковыми значениями в одну карточку акта.
    
    Args:
        start_date: Дата начала периода (YYYY-MM-DD)
        end_date: Дата конца периода (YYYY-MM-DD)
        
    Returns:
        JSON с сгруппированными карточками актов сортировки
    """
    try:
        # Шаг 1: Получаем данные из data-service
        async with httpx.AsyncClient(timeout=settings.SECOND_SERVICE_TIMEOUT) as client:
            try:
                response = await client.get(
                    settings.SECOND_SERVICE_SORTED_FOR_PERIOD_URL,
                    params={"start_date": start_date, "end_date": end_date}
                )
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=502,
                        detail=f"Data-service вернул код {response.status_code}. Ожидался 200."
                    )
                
                data = response.json()
                
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Ошибка связи с data-service: {str(e)}"
                )
        
        # Шаг 2: Группируем записи
        records = data.get("records", [])
        
        # Словарь для группировки: ключ = (no_sort_metall, processing_akt_number)
        grouped_cards = {}
        
        for record in records:
            no_sort_metall = record.get("no_sort_metall", "")
            processing_akt_number = record.get("processing_akt_number", "")
            
            # Создаём уникальный ключ для группировки
            key = (no_sort_metall, processing_akt_number)
            
            # Если это новая карточка акта
            if key not in grouped_cards:
                grouped_cards[key] = {
                    "akt_psa_number": record.get("akt_psa_number"),
                    "akt_psa_date": record.get("akt_psa_date"),
                    "no_sort_metall": no_sort_metall,
                    "remainder": record.get("remainder"),
                    "processing_akt_number": processing_akt_number,
                    "sorted_metals": []  # Массив отсортированных металлов
                }
            
            # Добавляем отсортированный металл в карточку
            grouped_cards[key]["sorted_metals"].append({
                "sort_metall": record.get("sort_metall", ""),
                "weight_sort_metall": record.get("weight_sort_metall", 0)
            })
        
        # Преобразуем словарь в список карточек
        sort_cards = list(grouped_cards.values())
        
        # Формируем ответ
        response = {
            "status": "success",
            "period": data.get("period", {}),
            "cards_count": len(sort_cards),
            "sort_cards": sort_cards
        }
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка формирования карточек: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)

