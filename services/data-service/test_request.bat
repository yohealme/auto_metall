@echo off
chcp 65001 >nul
echo ========================================
echo Тест Data Service
echo ========================================
echo.

echo 1. Проверка работоспособности...
curl -s http://192.168.1.112:8100/
echo.
echo.

echo 2. Проверка подключения к БД...
curl -s http://192.168.1.112:8100/health
echo.
echo.

echo 3. Отправка тестовых данных...
curl -X POST http://192.168.1.112:8100/api/psa ^
  -H "Content-Type: application/json" ^
  -d @..\..\psa_akt_example.json
echo.
echo.

echo ========================================
echo Тест завершен!
echo ========================================
pause

