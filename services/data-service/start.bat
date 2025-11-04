@echo off
chcp 65001 >nul
echo ========================================
echo Запуск Data Service
echo ========================================
echo.

cd /d %~dp0

echo Проверка зависимостей...
python -m pip install -r requirements.txt --quiet

echo.
echo Запуск сервера на http://192.168.1.112:8100
echo.
echo Для остановки нажмите Ctrl+C
echo ========================================
echo.

python -m app.main

pause

