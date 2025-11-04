@echo off
chcp 65001 >nul
echo ========================================
echo Тест POST /api/sort
echo ========================================
echo.

echo Отправка данных из new_sort.json на /api/sort...
echo Проверьте консоль сервера - там должен появиться вывод!
echo.

curl -X POST http://192.168.1.112:8100/api/sort ^
  -H "Content-Type: application/json" ^
  -d @..\..\new_sort.json

echo.
echo.
echo ========================================
echo Тест завершен!
echo Проверьте консоль сервера для просмотра данных
echo ========================================
pause

