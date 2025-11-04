"""Модуль для работы с PostgreSQL"""
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from datetime import datetime
from .config import settings


class Database:
    """Класс для работы с PostgreSQL"""
    
    def __init__(self):
        self.host = settings.database_host
        self.port = settings.database_port
        self.database = settings.database_name
        self.user = settings.database_user
        self.password = settings.database_password
    
    @contextmanager
    def get_connection(self):
        """Контекстный менеджер для подключения к БД"""
        conn = psycopg2.connect(
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            password=self.password
        )
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def test_connection(self):
        """Проверка подключения к БД"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    return True
        except Exception as e:
            print(f"Ошибка подключения к БД: {e}")
            return False
    
    def insert_metall_record(self, akt_psa_number, akt_psa_date, name, 
                            weight_netto, weight_brutto, price, cost, remainder):
        """Вставка записи о металлоломе"""
        query = """
        INSERT INTO metall_records (
            akt_psa_number, akt_psa_date, name,
            weight_netto, weight_brutto, price, cost, remainder,
            processing_date, processing_akt_number, is_sold
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, NULL, NULL, FALSE
        ) RETURNING id, akt_psa_number, akt_psa_date, name, 
                    weight_netto, weight_brutto, price, cost, remainder, is_sold
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, (
                    akt_psa_number, akt_psa_date, name,
                    weight_netto, weight_brutto, price, cost, remainder
                ))
                result = cursor.fetchone()
                return dict(result)
    
    def parse_date(self, date_str):
        """Парсинг даты из разных форматов в PostgreSQL DATE формат"""
        if not date_str or date_str == "":
            # Если дата пустая, используем текущую дату
            return datetime.now().date().isoformat()
        
        # Пробуем разные форматы
        formats = [
            "%d.%m.%Y",  # 19.10.2024
            "%Y-%m-%d",  # 2024-10-19
            "%d/%m/%Y",  # 19/10/2024
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date().isoformat()
            except ValueError:
                continue
        
        # Если не удалось распарсить, возвращаем текущую дату
        return datetime.now().date().isoformat()
    
    def insert_new_metals_batch(self, values_placeholders, params):
        """
        Массовая вставка записей о новых металлах после сортировки в sorted_metall_records
        
        Args:
            values_placeholders: строка с плейсхолдерами VALUES, например:
                "(%s, %s, %s, %s, %s, %s)"
            params: список всех параметров для подстановки
                [name, weight_netto, remainder, processing_date, processing_akt_number, is_sold]
        
        Returns:
            list: список созданных записей
        """
        query = f"""
        INSERT INTO sorted_metall_records (
            name, weight_netto, remainder,
            processing_date, processing_akt_number, is_sold
        ) VALUES
            {values_placeholders}
        RETURNING id, name, weight_netto, remainder, 
                  processing_date, processing_akt_number, is_sold
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
    
    def update_waste_metal(self, akt_psa_number, waste_metal_name, 
                          weight_waste_metal, date_sort, akt_sort):
        """
        Обновление записи об исходном металле (waste_metal) после сортировки
        
        UPDATE metall_records:
        - Найти: WHERE akt_psa_number = akt_psa AND name = waste_metal
        - Обновить:
          - remainder = remainder - weight_waste_metal (уменьшаем остаток)
          - processing_date = date_sort (дата переработки)
          - processing_akt_number = akt_sort (номер акта сортировки)
          - updated_at = текущее время
        """
        query = """
        UPDATE metall_records
        SET 
            remainder = remainder - %s,
            processing_date = %s,
            processing_akt_number = %s,
            updated_at = CURRENT_TIMESTAMP
        WHERE akt_psa_number = %s 
          AND name = %s
        RETURNING id, akt_psa_number, name, remainder, 
                  processing_date, processing_akt_number
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, (
                    weight_waste_metal, date_sort, akt_sort,
                    akt_psa_number, waste_metal_name
                ))
                result = cursor.fetchone()
                
                if result is None:
                    raise ValueError(
                        f"Запись не найдена: akt_psa_number={akt_psa_number}, "
                        f"name='{waste_metal_name}'"
                    )
                
                return dict(result)
    

        """
        Массовая вставка записей об отсортированных металлах
        
        Args:
            values_placeholders: строка с плейсхолдерами VALUES, например:
                "(%s, %s, %s, %s, %s, %s, %s, %s, %s),
                 (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
            params: список всех параметров для подстановки
        
        Returns:
            list: список созданных записей
        """
        query = f"""
        INSERT INTO sorted_metall_records (
            akt_psa_number, name,
            weight_netto, price, cost, remainder,
            processing_date, processing_akt_number, is_sold
        ) VALUES
            {values_placeholders}
        RETURNING id, akt_psa_number, name, 
                  weight_netto, price, cost, remainder, 
                  processing_date, processing_akt_number, is_sold
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
    
    def get_unprocessed_records_before_date(self, target_date):
        """
        Получение записей, которые не были переработаны (remainder = weight_netto)
        до указанной даты
        
        Args:
            target_date: дата в формате 'YYYY-MM-DD'
        
        Returns:
            list: список записей с полями [akt_psa_number, name, weight_netto]
        """
        query = """
        SELECT akt_psa_number, name, weight_netto
        FROM metall_records
        WHERE akt_psa_date < %s 
          AND remainder = weight_netto
        ORDER BY akt_psa_date, akt_psa_number
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, (target_date,))
                results = cursor.fetchall()
                return [dict(row) for row in results]
    
    def get_processed_records_before_date(self, target_date):
        """
        Получение записей, которые были частично переработаны (remainder != weight_netto)
        до указанной даты
        
        Args:
            target_date: дата в формате 'YYYY-MM-DD'
        
        Returns:
            list: список записей с полями [akt_psa_number, name, weight_netto]
        """
        query = """
        SELECT akt_psa_number, name, weight_netto
        FROM metall_records
        WHERE akt_psa_date < %s 
          AND remainder != weight_netto
        ORDER BY akt_psa_date, akt_psa_number
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, (target_date,))
                results = cursor.fetchall()
                return [dict(row) for row in results]
    
    def get_processing_count_by_psa_numbers(self, psa_numbers):
        """
        Подсчет количества processing_akt_number для указанных номеров ПСА
        
        Args:
            psa_numbers: список номеров ПСА [123, 124, 125]
        
        Returns:
            list: список записей с полями [akt_psa_number, count]
        """
        if not psa_numbers:
            return []
        
        # Формируем плейсхолдеры для IN (%s, %s, %s)
        placeholders = ', '.join(['%s'] * len(psa_numbers))
        
        query = f"""
        SELECT akt_psa_number, COUNT(processing_akt_number) as count
        FROM metall_records
        WHERE akt_psa_number IN ({placeholders})
        GROUP BY akt_psa_number
        ORDER BY akt_psa_number
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, psa_numbers)
                results = cursor.fetchall()
                return [dict(row) for row in results]
    
    def get_sorted_records_for_period(self, start_date, end_date):
        """
        Получение данных о сортировке за период с JOIN таблиц
        
        Args:
            start_date: дата начала периода в формате 'YYYY-MM-DD'
            end_date: дата конца периода в формате 'YYYY-MM-DD'
        
        Returns:
            list: список записей с данными о сортировке
        """
        query = """
        SELECT 
            rec.akt_psa_number, 
            rec.akt_psa_date,
            rec.name as no_sort_metall, 
            rec.remainder, 
            sort.name as sort_metall, 
            rec.processing_akt_number, 
            sort.weight_netto as weight_sort_metall
        FROM metall_records as rec 
        INNER JOIN sorted_metall_records as sort 
            ON rec.processing_akt_number = sort.processing_akt_number 
        WHERE rec.remainder != 0 
          AND rec.akt_psa_date BETWEEN %s AND %s
        ORDER BY rec.processing_akt_number
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, (start_date, end_date))
                results = cursor.fetchall()
                return [dict(row) for row in results]
    
    def update_metall_record_remainder(self, processing_akt_number, remainder, processing_date):
        """
        Обновление remainder и processing_date в metall_records по processing_akt_number
        
        Args:
            processing_akt_number: номер акта переработки
            remainder: новое значение остатка
            processing_date: дата переработки
        
        Returns:
            dict: обновленная запись
        """
        query = """
        UPDATE metall_records
        SET 
            remainder = %s,
            processing_date = %s,
            updated_at = CURRENT_TIMESTAMP
        WHERE processing_akt_number = %s
        RETURNING id, akt_psa_number, name, remainder, processing_date, processing_akt_number
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, (remainder, processing_date, processing_akt_number))
                result = cursor.fetchone()
                
                if result is None:
                    raise ValueError(
                        f"Запись не найдена: processing_akt_number={processing_akt_number}"
                    )
                
                return dict(result)
    
    def update_sorted_metal_weight(self, sort_metall, processing_akt_number, weight_netto, processing_date):
        """
        Обновление weight_netto и processing_date в sorted_metall_records
        
        Args:
            sort_metall: название отсортированного металла
            processing_akt_number: номер акта переработки
            weight_netto: новый вес нетто
            processing_date: дата переработки
        
        Returns:
            dict: обновленная запись
        """
        query = """
        UPDATE sorted_metall_records
        SET 
            weight_netto = %s,
            processing_date = %s,
            updated_at = CURRENT_TIMESTAMP
        WHERE name = %s 
          AND processing_akt_number = %s
        RETURNING id, name, weight_netto, processing_date, processing_akt_number
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, (weight_netto, processing_date, sort_metall, processing_akt_number))
                result = cursor.fetchone()
                
                if result is None:
                    raise ValueError(
                        f"Запись не найдена: name={sort_metall}, "
                        f"processing_akt_number={processing_akt_number}"
                    )
                
                return dict(result)
    
    def insert_sorted_metals_batch(self, values_placeholders, params):
        """
        Массовая вставка отсортированных металлов в sorted_metall_records
        
        Args:
            values_placeholders: строка с плейсхолдерами VALUES
            params: список параметров
        
        Returns:
            list: список созданных записей
        """
        query = f"""
        INSERT INTO sorted_metall_records (
            name, weight_netto, remainder,
            processing_date, processing_akt_number, is_sold
        ) VALUES
            {values_placeholders}
        RETURNING id, name, weight_netto, remainder, 
                  processing_date, processing_akt_number, is_sold
        """
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]


# Глобальный экземпляр базы данных
db = Database()
