"""FastAPI приложение для веб-интерфейса"""
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .config import settings

# Инициализация FastAPI приложения
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION
)

# Пути к статическим файлам и шаблонам
BASE_DIR = Path(__file__).parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

# Монтирование статических файлов
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Инициализация шаблонизатора
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Главная страница - веб-интерфейс"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "document_service_url": settings.DOCUMENT_SERVICE_URL,
        "data_service_url": settings.DATA_SERVICE_URL
    })


@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "document_service_url": settings.DOCUMENT_SERVICE_URL,
        "data_service_url": settings.DATA_SERVICE_URL
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)

