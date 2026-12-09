@echo off
cd /d "%~dp0"

echo ==========================================
echo   Pink Fashion - Equipe 12
echo ==========================================
echo.

REM Prefere a .venv do projeto; senao usa o Python do sistema.
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" run.py %*
    goto :fim
)

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 run.py %*
    goto :fim
)

where python >nul 2>nul
if %errorlevel%==0 (
    python run.py %*
    goto :fim
)

echo [ERRO] Python nao encontrado.
echo Instale o Python 3.11+ em https://www.python.org/downloads/
echo Marque a opcao "Add Python to PATH" na instalacao.
pause
exit /b 1

:fim
if errorlevel 1 (
    echo.
    echo Ocorreu um erro ao iniciar o Pink Fashion.
    pause
    exit /b 1
)
