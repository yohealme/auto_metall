"""FastAPI приложение для работы с базой данных PostgreSQL"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .models import PsaAktRequest, BatchResponse, RecordResponse, SortRequest, UnprocessedRecordResponse, ProcessingCountRequest, SortedRecordResponse, ComplexUpdateRequest
from .database import db
from .config import settings

# Инициализация FastAPI приложения
app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    debug=settings.debug
)

# Настройка CORS для веб-интерфейса
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)


@app.get("/")
async def root():
    """Главная страница - проверка работоспособности сервиса"""
    return {
        "service": settings.app_name,
        "status": "running",
        "version": settings.app_version,
        "description": "Микросервис для работы с PostgreSQL"
    }


@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса и подключения к БД"""
    db_connected = db.test_connection()
    
    return {
        "status": "healthy" if db_connected else "unhealthy",
        "database_connected": db_connected,
        "database_host": db.host,
        "database_name": db.database
    }


@app.post("/api/psa", response_model=BatchResponse)
async def create_records_from_psa(data: PsaAktRequest):
    """
    Принимает акт ПСА и создает записи в БД для каждого элемента items
    
    Логика:
    - remainder = weight_netto (остаток равен весу нетто)
    - is_sold = false (по умолчанию не продан)
    - processing_date = null (дата переработки пустая)
    - processing_akt_number = null (номер акта переработки пустой)
    """
    try:
        # Парсим дату
        akt_date = db.parse_date(data.date)
        
        # Список созданных записей
        created_records = []
        
        # Для каждого элемента в items создаем запись в БД
        for item in data.items:
            # remainder = weight_netto
            remainder = item.weight_netto
            
            # Вставляем запись в БД
            record = db.insert_metall_record(
                akt_psa_number=data.akt_number,
                akt_psa_date=akt_date,
                name=item.name if item.name else "Без названия",
                weight_netto=item.weight_netto,
                weight_brutto=item.weight_brutto,
                price=item.price,
                cost=item.summa,  # summa -> cost
                remainder=remainder
            )
            
            # Преобразуем дату обратно в строку для ответа
            record['akt_psa_date'] = str(record['akt_psa_date'])
            
            created_records.append(RecordResponse(**record))
        
        return BatchResponse(
            success=True,
            message=f"Успешно создано {len(created_records)} записей",
            records_created=len(created_records),
            records=created_records
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при создании записей: {str(e)}"
        )


@app.post("/api/sort")
async def sort_endpoint(data: SortRequest):
    """
    Эндпоинт для обработки данных о сортировке металлолома
    
    Логика:
    1. Для каждого элемента в sort_items:
       a) INSERT новых записей из массива new_metal
       b) UPDATE исходной записи waste_metal (уменьшение остатка)
    """

    import json
    print("\n" + "="*60)
    print("POST /api/sort - Входящий запрос:")
    print("="*60)
    print(json.dumps(data.model_dump(), indent=2, ensure_ascii=False))
    print("="*60 + "\n")

    try:
        results = []
        
        for item in data.sort_items:
            akt_sort = item.akt_sort
            date_sort = db.parse_date(item.date_sort)
            akt_psa = item.akt_psa
            waste_metal = item.waste_metal
            weight_waste_metal = item.weight_waste_metal
            new_metals = item.new_metal
            
            # Вычисляем сумму весов всех металлов
            total_new_metal_weight = sum(metal.weight_metall for metal in new_metals)
            
            # 1. UPDATE для waste_metal (сначала)
            # remainder = remainder - (сумма всех weight_metall из new_metals)
            try:
                updated_record = db.update_waste_metal(
                    akt_psa_number=akt_psa,
                    waste_metal_name=waste_metal,
                    weight_waste_metal=total_new_metal_weight,
                    date_sort=date_sort,
                    akt_sort=akt_sort
                )
            except ValueError as e:
                updated_record = {"error": str(e)}
            
            # 2. INSERT всех new_metal одним массовым запросом (потом)
            values_list = []
            params = []
            
            for metal in new_metals:
                values_list.append("( %s, %s, %s, %s, %s, %s)")
                params.extend([
                    metal.name_metal,
                    metal.weight_metall,
                    metal.weight_metall,
                    date_sort,
                    akt_sort,
                    True
                ])
            
            values_placeholders = ",\n            ".join(values_list)
            inserted_records = db.insert_new_metals_batch(values_placeholders, params)
            
            results.append({
                "akt_sort": akt_sort,
                "inserted_count": len(inserted_records),
                "inserted_records": inserted_records,
                "updated_record": updated_record
            })
        
        return {
            "status": "success",
            "message": f"Обработано {len(data.sort_items)} элементов сортировки",
            "processed_count": len(data.sort_items),
            "results": results
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при обработке данных сортировки: {str(e)}"
        )


@app.get("/api/records/unprocessed")
async def get_unprocessed_records(date: str):
    """
    Получение непереработанных записей до указанной даты
    
    Возвращает записи где:
    - akt_psa_date < date (дата меньше указанной)
    - remainder = weight_netto (остаток равен весу нетто, т.е. не переработан)
    
    Args:
        date: дата в формате YYYY-MM-DD (например: 2024-10-21)
    
    Returns:
        Список записей с полями: akt_psa_number, name, weight_netto
    """
    try:
        # Парсим и валидируем дату
        parsed_date = db.parse_date(date)
        
        # Получаем записи из БД
        records = db.get_unprocessed_records_before_date(parsed_date)
        
        return {
            "status": "success",
            "date": parsed_date,
            "count": len(records),
            "records": records
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при получении записей: {str(e)}"
        )


@app.get("/api/records/processed")
async def get_processed_records(date: str):
    """
    Получение частично переработанных записей до указанной даты
    
    Возвращает записи где:
    - akt_psa_date < date (дата меньше указанной)
    - remainder != weight_netto (остаток не равен весу нетто, т.е. частично переработан)
    
    Args:
        date: дата в формате YYYY-MM-DD (например: 2024-10-21)
    
    Returns:
        Список записей с полями: akt_psa_number, name, weight_netto
    """
    try:
        # Парсим и валидируем дату
        parsed_date = db.parse_date(date)
        
        # Получаем записи из БД
        records = db.get_processed_records_before_date(parsed_date)
        
        return {
            "status": "success",
            "date": parsed_date,
            "count": len(records),
            "records": records
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при получении записей: {str(e)}"
        )


@app.post("/api/records/processing-count")
async def get_processing_count(data: ProcessingCountRequest):
    """
    Получение количества processing_akt_number для указанных номеров ПСА
    
    Выполняет SQL:
    SELECT akt_psa_number, COUNT(processing_akt_number)
    FROM metall_records
    WHERE akt_psa_number IN (массив номеров)
    GROUP BY akt_psa_number
    
    Args:
        data: объект с массивом psa_numbers
    
    Returns:
        Список с количеством переработок для каждого номера ПСА
    """
    try:
        # Получаем данные из БД
        records = db.get_processing_count_by_psa_numbers(data.psa_numbers)
        
        return {
            "status": "success",
            "count": len(records),
            "records": records
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при получении данных: {str(e)}"
        )


@app.get("/api/records/sorted-for-period")
async def get_sorted_for_period(start_date: str, end_date: str):
    """
    Получение данных о сортировке за период с JOIN таблиц
    
    Выполняет SQL с JOIN между metall_records и sorted_metall_records
    
    Args:
        start_date: дата начала периода в формате YYYY-MM-DD
        end_date: дата конца периода в формате YYYY-MM-DD
    
    Returns:
        Список записей с данными о сортированном металле где remainder != 0
    """
    try:
        # Парсим даты
        parsed_start_date = db.parse_date(start_date)
        parsed_end_date = db.parse_date(end_date)
        
        # Получаем данные из БД
        records = db.get_sorted_records_for_period(parsed_start_date, parsed_end_date)
        
        return {
            "status": "success",
            "period": {
                "start": parsed_start_date,
                "end": parsed_end_date
            },
            "count": len(records),
            "records": records
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при получении данных: {str(e)}"
        )


@app.post("/api/records/complex-update")
async def complex_update(data: ComplexUpdateRequest):
    """
    Комплексное обновление двух таблиц с массовым INSERT
    
    Логика для каждого элемента в update_items:
    1. UPDATE metall_records - обновить remainder по processing_akt_number
    2. UPDATE sorted_metall_records - обновить weight_netto для каждого update_sorted_metals
    3. INSERT в sorted_metall_records - вставить элементы из insert_metals
    
    Args:
        data: объект с массивом update_items
    
    Returns:
        Результат обработки всех элементов
    """
    import json
    print("\n" + "="*60)
    print("POST /api/records/complex-update - Входящий запрос:")
    print("="*60)
    print(json.dumps(data.model_dump(), indent=2, ensure_ascii=False))
    print("="*60 + "\n")
    
    try:
        results = []
        
        for item in data.update_items:
            processing_akt_number = item.processing_akt_number
            date_sort = db.parse_date(item.date_sort)
            
            # 1. UPDATE metall_records - обновить remainder и processing_date
            updated_metall_record = db.update_metall_record_remainder(
                processing_akt_number=processing_akt_number,
                remainder=item.remainder,
                processing_date=date_sort
            )
            
            # 2. UPDATE sorted_metall_records - для каждого update_sorted_metals
            updated_sorted_metals = []
            for sorted_metal in item.update_sorted_metals:
                updated_sorted = db.update_sorted_metal_weight(
                    sort_metall=sorted_metal.sort_metall,
                    processing_akt_number=processing_akt_number,
                    weight_netto=sorted_metal.weight_sort_metall,
                    processing_date=date_sort
                )
                updated_sorted_metals.append(updated_sorted)
            
            # 3. INSERT в sorted_metall_records - массовая вставка insert_metals
            inserted_metals = []
            if item.insert_metals:
                values_list = []
                params = []
                
                for metal in item.insert_metals:
                    values_list.append("(%s, %s, %s, %s, %s, %s)")
                    params.extend([
                        metal.sort_metall,           # name
                        metal.weight_sort_metall,    # weight_netto
                        metal.weight_sort_metall,    # remainder
                        date_sort,                   # processing_date
                        processing_akt_number,       # processing_akt_number
                        True                         # is_sold
                    ])
                
                values_placeholders = ",\n            ".join(values_list)
                inserted_metals = db.insert_sorted_metals_batch(values_placeholders, params)
            
            results.append({
                "processing_akt_number": processing_akt_number,
                "updated_metall_record": updated_metall_record,
                "updated_sorted_metals_count": len(updated_sorted_metals),
                "updated_sorted_metals": updated_sorted_metals,
                "inserted_metals_count": len(inserted_metals),
                "inserted_metals": inserted_metals
            })
        
        return {
            "status": "success",
            "message": f"Обработано {len(data.update_items)} элементов",
            "processed_count": len(data.update_items),
            "results": results
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при комплексном обновлении: {str(e)}"
        )


@app.post("/api/stub")
async def stub_endpoint(data: dict):
    """
    Заглушка для приема данных от document-service
    Просто возвращает 200 OK
    """
    return {
        "status": "ok",
        "message": "Данные получены",
        "received_items": len(data.get("sort_items", []))
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.app_host, port=settings.app_port)

