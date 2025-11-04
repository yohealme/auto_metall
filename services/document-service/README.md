# Document Service

Микросервис для генерации приемосдаточных актов в формате `.docx` на основе шаблона.

## Возможности

- Приём JSON данных через HTTP POST
- Генерация документов `.docx` на основе шаблона
- Автоматическое вычисление итогов (вес нетто, сумма)
- Конвертация чисел в слова (прописью) на русском языке
- Динамическое заполнение таблиц с товарами

## Установка и запуск

### С использованием Docker

```bash
# Сборка образа
docker build -t document-service .

# Запуск контейнера
docker run -p 8001:8001 document-service
```

### Локально (без Docker)

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск сервиса
python -m app.main
```

Сервис будет доступен по адресу: http://192.168.1.112:8001

## API Endpoints

### GET /
Проверка работоспособности сервиса

### GET /health
Проверка здоровья сервиса и наличия шаблонов

### POST /generate
Генерация приемосдаточного акта

**Request Body (JSON):**
```json
{
  "akt_number": 1,
  "date": "19.10.2025",
  "recipient_name": "ООО Рога и копыта",
  "recipient_INN": 502203063564,
  "deliverer_name": "AAA",
  "deliverer_INN": 502203063566,
  "deliverer_bank": "Сбербанк",
  "deliverer_IND": "123456",
  "car": "КАМАЗ А123БВ",
  "base": "договор",
  "items": [
    {
      "name": "Металлолом",
      "OKPO_code": "12345",
      "weight_brutto": 100,
      "clogging": 5,
      "weight_netto": 95,
      "price": 1000,
      "summa": 95000
    }
  ]
}
```

**Response:**
Файл `.docx` для скачивания

### POST /process
Обработка актов сортировки с генерацией нескольких документов

**Функциональность:**
1. Принимает массив актов сортировки
2. Вычисляет `weight_garbage` и добавляет поле `garbage = "мусор"` для каждого акта
3. Отправляет все данные во второй микросервис (http://192.168.1.112:8100/api/stub)
4. Генерирует отдельный `.docx` документ для каждого элемента `sort_items`
5. Возвращает ZIP архив со всеми документами

**Request Body (JSON):**
```json
{
  "sort_items": [
    {
      "akt_sort": 1,
      "date_sort": "10.01.2024",
      "akt_psa": 2,
      "date_psa": "09.01.2024",
      "org_name": "ООО Завод",
      "site_manager": "Иванов И.И.",
      "worker": "Петров П.П.",
      "waste_metal": "Лом черных металлов",
      "weight_waste_metal": 100,
      "new_metal": [
        {
          "name_metal": "Сталь",
          "weight_metall": 80
        },
        {
          "name_metal": "Чугун",
          "weight_metall": 15
        }
      ]
    }
  ]
}
```

**Response:**
ZIP архив с документами `.docx` (по одному для каждого элемента `sort_items`)

**Примечания:**
- `weight_garbage` вычисляется как: `weight_waste_metal - sum(weight_metall)`
- Если второй микросервис недоступен или возвращает код != 200, метод вернёт ошибку
- В шаблоне поля `weight_garbage` и `garbage` добавляются только если `weight_garbage != 0`

## Структура проекта

```
document-service/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI приложение
│   ├── models.py        # Pydantic модели
│   ├── generator.py     # Генератор документов
│   └── utils.py         # Утилиты (число в слова)
├── templates/
│   ├── psa_1.docx       # Шаблон приемосдаточного акта
│   └── sort.docx        # Шаблон акта сортировки
├── requirements.txt
├── Dockerfile
└── README.md
```

## Шаблон документа

Шаблон использует синтаксис Jinja2 для подстановки значений:

**Простые поля:**
- `{{akt_number}}` - номер акта
- `{{date}}` - дата
- `{{recipient_name}}` - получатель
- и т.д.

**Динамическая таблица:**
```
{%tr for item in items %}
{{item.name}} | {{item.OKPO_code}} | ... | {{item.summa}}
{%tr endfor %}
```

**Вычисляемые поля:**
- `{{total_netto}}` - итоговый вес нетто (сумма)
- `{{total_summa}}` - итоговая сумма
- `{{weight_netto_prop}}` - вес прописью (например: "сто килограмм")
- `{{summa_prop}}` - сумма прописью (например: "девяносто пять тысяч рублей 00 копеек")

## Технологии

- FastAPI - веб-фреймворк
- Pydantic - валидация данных
- python-docx-template - работа с шаблонами docx
- Uvicorn - ASGI сервер



