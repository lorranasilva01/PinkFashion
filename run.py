#!/usr/bin/env python3
"""Inicializador universal do Pink Fashion — funciona em Windows, macOS e Linux.

Uso:
    python run.py                 # cria a .venv, instala as dependências e abre o app
    python run.py --test          # instala as dependências de teste e roda o pytest
    python run.py --reinstall     # força a reinstalação das dependências
    python run.py --no-browser    # não abre o navegador automaticamente
    python run.py --server.port 8502   # (ou qualquer outra opção do Streamlit)

Na primeira execução o script cria a pasta `.venv`, instala o que está em
`requirements.txt` e inicia o Streamlit. Nas execuções seguintes ele reaproveita
o ambiente, então abre em poucos segundos.
"""

from __future__ import annotations

import hashlib
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
VENV = RAIZ / ".venv"
REQ_APP = RAIZ / "requirements.txt"
REQ_DEV = RAIZ / "requirements-dev.txt"


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def _python_da_venv() -> Path:
    """Caminho do Python dentro da .venv no sistema atual."""
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def _venv_existe() -> bool:
    return _python_da_venv().exists()


def _executar(comando: list[str]) -> None:
    print(f"\n$ {' '.join(comando)}", flush=True)
    subprocess.run(comando, cwd=RAIZ, check=True)


def _hash_arquivo(caminho: Path) -> str:
    if not caminho.exists():
        return ""
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def _porta_livre(porta_inicial: int = 8501) -> int:
    """Devolve a primeira porta livre a partir de 8501."""
    for porta in range(porta_inicial, porta_inicial + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as socket_teste:
            try:
                socket_teste.bind(("127.0.0.1", porta))
            except OSError:
                continue
            return porta
    return porta_inicial


def _porta_dos_argumentos(argumentos: list[str]) -> int | None:
    for indice, argumento in enumerate(argumentos):
        if argumento == "--server.port" and indice + 1 < len(argumentos):
            try:
                return int(argumentos[indice + 1])
            except ValueError:
                return None
        if argumento.startswith("--server.port="):
            try:
                return int(argumento.split("=", 1)[1])
            except ValueError:
                return None
    return None


def _abrir_navegador(url: str) -> None:
    def abrir() -> None:
        time.sleep(3.0)
        try:
            webbrowser.open(url)
        except Exception:
            pass  # em servidores sem interface gráfica, apenas ignora

    threading.Thread(target=abrir, daemon=True).start()


# ---------------------------------------------------------------------------
# Preparação do ambiente
# ---------------------------------------------------------------------------
def _criar_venv() -> None:
    if _venv_existe():
        return

    print("[1/3] Criando o ambiente virtual (.venv)...", flush=True)
    try:
        _executar([sys.executable, "-m", "venv", str(VENV)])
    except subprocess.CalledProcessError as erro:
        print(
            "\n[ERRO] Não foi possível criar a .venv.\n"
            "No Linux (Debian/Ubuntu) talvez seja necessário instalar:\n"
            "    sudo apt install python3-venv\n"
            "No Windows, reinstale o Python marcando 'Add Python to PATH'.\n",
            file=sys.stderr,
        )
        raise SystemExit(1) from erro


def _garantir_dependencias(
    python: Path,
    arquivo: Path,
    marcador: Path,
    modulos: list[str],
    forcar: bool = False,
) -> None:
    if not arquivo.exists():
        print(f"[ERRO] Arquivo não encontrado: {arquivo.name}", file=sys.stderr)
        raise SystemExit(1)

    hash_atual = _hash_arquivo(arquivo)
    hash_instalado = ""
    if marcador.exists():
        hash_instalado = marcador.read_text(encoding="utf-8").strip()

    if not forcar and hash_atual == hash_instalado:
        teste = subprocess.run(
            [str(python), "-c", f"import {', '.join(modulos)}"],
            cwd=RAIZ,
            capture_output=True,
        )
        if teste.returncode == 0:
            return

    print("[2/3] Instalando dependências (pode levar alguns minutos)...", flush=True)
    _executar(
        [str(python), "-m", "pip", "install", "--upgrade", "pip", "--disable-pip-version-check"]
    )
    _executar(
        [str(python), "-m", "pip", "install", "--disable-pip-version-check", "-r", str(arquivo)]
    )
    marcador.write_text(hash_atual, encoding="utf-8")


# ---------------------------------------------------------------------------
# Execução
# ---------------------------------------------------------------------------
def main() -> int:
    if sys.version_info < (3, 11):
        print(
            "[ERRO] O Pink Fashion precisa de Python 3.11 ou superior.\n"
            f"Versão encontrada: {sys.version.split()[0]}\n"
            "Baixe em https://www.python.org/downloads/ e marque 'Add Python to PATH'.",
            file=sys.stderr,
        )
        return 1

    argumentos = list(sys.argv[1:])
    modo_teste = "--test" in argumentos
    forcar = "--reinstall" in argumentos
    sem_navegador = "--no-browser" in argumentos
    argumentos = [
        argumento
        for argumento in argumentos
        if argumento not in {"--test", "--reinstall", "--no-browser"}
    ]

    _criar_venv()
    python = _python_da_venv()

    if modo_teste:
        _garantir_dependencias(
            python,
            REQ_APP,
            VENV / ".deps-app-ok",
            ["streamlit", "pandas", "plotly"],
            forcar,
        )
        _garantir_dependencias(
            python,
            REQ_DEV,
            VENV / ".deps-dev-ok",
            ["pytest"],
            forcar,
        )
        print("\nExecutando os testes...\n", flush=True)
        _executar([str(python), "-m", "pytest", "-q", *argumentos])
        return 0

    _garantir_dependencias(
        python,
        REQ_APP,
        VENV / ".deps-app-ok",
        ["streamlit", "pandas", "plotly"],
        forcar,
    )

    porta = _porta_dos_argumentos(argumentos)
    if porta is None:
        porta = _porta_livre()
        argumentos.extend(["--server.port", str(porta)])

    url = f"http://localhost:{porta}"
    print("[3/3] Iniciando o Pink Fashion...", flush=True)
    print(f"      Acesse: {url}", flush=True)
    print("      Para parar: Ctrl+C\n", flush=True)

    abrir_navegador = not sem_navegador and not any(
        argumento.startswith("--server.headless") for argumento in argumentos
    )
    if abrir_navegador:
        _abrir_navegador(url)

    comando = [
        str(python),
        "-m",
        "streamlit",
        "run",
        str(RAIZ / "app.py"),
        *argumentos,
    ]
    try:
        _executar(comando)
    except KeyboardInterrupt:
        print("\nPink Fashion encerrado.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as erro:
        print(
            "\n[ERRO] Não foi possível concluir a execução.\n"
            "Se o problema continuar, apague a pasta .venv e rode o launcher de novo.\n"
            f"(código de saída: {erro.returncode})",
            file=sys.stderr,
        )
        raise SystemExit(erro.returncode or 1) from erro
    except FileNotFoundError as erro:
        print(
            "\n[ERRO] O Python da .venv não foi encontrado.\n"
            "Apague a pasta .venv e rode o launcher novamente.",
            file=sys.stderr,
        )
        raise SystemExit(1) from erro
