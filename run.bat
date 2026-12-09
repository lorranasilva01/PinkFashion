@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo   Pink Fashion - Equipe 12
echo ==========================================
echo.

REM Usa a venv se ela ja existir; senao procura o Python instalado.
set "PYEXE="
if exist ".venv\Scripts\python.exe" set "PYEXE=.venv\Scripts\python.exe"
if not defined PYEXE (
    where py >nul 2>nul && set "PYEXE=py -3"
)
if not defined PYEXE (
    where python >nul 2>nul && set "PYEXE=python"
)

if not defined PYEXE (
    echo [ERRO] Python nao encontrado.
    echo Instale o Python 3.10+ em https://www.python.org/downloads/
    echo Marque a opcao "Add Python to PATH" na instalacao.
    echo.
    pause
    exit /b 1
)

REM O run.py cuida de criar a .venv, instalar dependencias e abrir o app.
%PYEXE% run.py %*
if errorlevel 1 (
    echo.
    echo Ocorreu um erro ao iniciar o Pink Fashion.
    pause
    exit /b 1
)
