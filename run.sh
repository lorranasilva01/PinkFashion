#!/usr/bin/env bash
# Inicializador do Pink Fashion para macOS e Linux.
# Uso: ./run.sh   (ou: bash run.sh)
set -euo pipefail

cd "$(dirname "$0")"

if [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON="python"
else
    echo "[ERRO] Python 3.10+ não encontrado." >&2
    echo "Instale em https://www.python.org/downloads/ e tente novamente." >&2
    exit 1
fi

exec "$PYTHON" run.py "$@"
