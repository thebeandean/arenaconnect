@echo off
REM Arena Connect - Start Backend
REM Windows batch script

echo ========================================
echo Starting Arena Connect Backend API
echo ========================================
echo.

cd backend
call venv\Scripts\activate
python app.py

pause

