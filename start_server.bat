@echo off
echo Waiting for dependencies to install...
:loop
if exist "venv\Lib\site-packages\deepface" (
    echo Installations complete. Starting Uvicorn...
    venv\Scripts\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
    goto end
) else (
    timeout /t 5 >nul
    goto loop
)
:end
