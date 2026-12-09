# Gera o .zip de entrega SEM a pasta .venv e SEM caches (__pycache__)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$destino = Join-Path $PSScriptRoot "Equipe12_Loja_PinkFashion.zip"
if (Test-Path $destino) { Remove-Item $destino -Force }

$staging = Join-Path $env:TEMP ("pinkfashion_" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $staging | Out-Null

$arquivos = @(
    "app.py",
    "requirements.txt",
    "requirements-dev.txt",
    "README.md",
    "APRESENTACAO.md",
    "APRESENTACAO.pdf",
    "run.py",
    "run.sh",
    "run.command",
    "run.ps1",
    "run.bat",
    "empacotar.ps1",
    ".gitignore",
    ".gitattributes",
    ".env.example",
    "estoque.csv",
    "vendas.csv",
    "trocas.csv"
)

$pastas = @(".streamlit", "core", "telas", "tests")

foreach ($arquivo in $arquivos) {
    if (Test-Path $arquivo) {
        Copy-Item -Path $arquivo -Destination (Join-Path $staging $arquivo) -Force
    }
}

foreach ($pasta in $pastas) {
    if (-not (Test-Path $pasta)) { continue }
    $origem = (Resolve-Path $pasta).Path
    Get-ChildItem -Path $pasta -Recurse -File |
        Where-Object { $_.FullName -notmatch "__pycache__" } |
        ForEach-Object {
            $relativo = $_.FullName.Substring($origem.Length + 1)
            $alvo = Join-Path (Join-Path $staging $pasta) $relativo
            $pai = Split-Path $alvo -Parent
            if (-not (Test-Path $pai)) {
                New-Item -ItemType Directory -Path $pai -Force | Out-Null
            }
            Copy-Item -Path $_.FullName -Destination $alvo -Force
        }
}

# -Force garante que pastas/arquivos ocultos (como .streamlit) entrem no zip.
$itens = Get-ChildItem -Path $staging -Force | Select-Object -ExpandProperty FullName
Compress-Archive -Path $itens -DestinationPath $destino -Force
Remove-Item -Path $staging -Recurse -Force

Write-Host "Arquivo gerado: $destino" -ForegroundColor Green
