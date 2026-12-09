# Roda a aplicação usando a venv do projeto (não precisa ativar nada).
#
# Se o PowerShell bloquear scripts ("execução de scripts foi desabilitada"),
# use o run.bat ou execute:
#   powershell -ExecutionPolicy Bypass -File .\run.ps1
#
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
& ".\.venv\Scripts\python.exe" -m streamlit run app.py @args
