@echo off
title PaperFlow Startup

echo Checking dependencies...
python -c "import customtkinter, DrissionPage, pandas, openpyxl, requests, bs4" >nul 2>&1

if %errorlevel% neq 0 (
    echo.
    echo ----------------------------------------------------
    echo [WARNING] Required dependencies are missing!
    echo ----------------------------------------------------
    echo.
    set /p install="Do you want to install the required packages now? (Y/N): "
    if /i "%install%"=="Y" (
        echo.
        echo Installing requirements...
        pip install -r requirements.txt
        echo Installation complete!
    ) else (
        echo.
        echo Skipping installation. The application may crash or fail to start.
    )
) else (
    echo All dependencies are satisfied!
)

echo.
echo Starting PaperFlow UI...
python main.py

pause
