# Inicializador do Pink Fashion para Windows (PowerShell).
# Se o PowerShell bloquear scripts, use o run.bat ou execute:
#   powershell -ExecutionPolicy Bypass -File .\run.ps1
#
# O run.py cuida de criar a .venv, instalar dependÃªncias e abrir o app.

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

if (Test-Path ".\.venv\Scripts\python.exe") {
    & ".\.venv\Scripts\python.exe" run.py @args
    exit $LASTEXITCODE
}

if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 run.py @args
    exit $LASTEXITCODE
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    & python run.py @args
    exit $LASTEXITCODE
}

Write-Error "Python 3.10+ nÃ£o encontrado. Instale em https://www.python.org/downloads/ e marque 'Add Python to PATH'."
exit 1
