"""Funções utilitárias compartilhadas por todo o sistema.

Aqui ficam apenas funções puras (sem Streamlit), o que facilita os testes
automatizados e a explicação durante a apresentação.
"""

from __future__ import annotations

import html
import re
import unicodedata
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

import pandas as pd


class ErroDeNegocio(Exception):
    """Erro esperado de regra de negócio (mensagem amigável para a tela)."""


def agora_iso() -> str:
    """Retorna a data/hora atual no formato ISO usado nos CSVs."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def formatar_data_hora(valor) -> str:
    """Converte '2026-12-03 21:10:00' em '03/12/2026 21:10' para exibição."""
    try:
        return datetime.strptime(str(valor)[:19], "%Y-%m-%d %H:%M:%S").strftime(
            "%d/%m/%Y %H:%M"
        )
    except (ValueError, TypeError):
        return str(valor)


def arredondar(valor: float) -> float:
    """Arredonda valores monetários com ROUND_HALF_UP (evita surpresa de centavos)."""
    return float(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def brl(valor: float) -> str:
    """Formata um número no padrão brasileiro: R$ 1.234,56."""
    texto = f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def normalizar_texto(valor) -> str:
    """Minúsculas, sem acentos e sem espaços duplicados (para busca e unicidade)."""
    texto = unicodedata.normalize("NFKD", str(valor or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto).strip().lower()


def normalizar_tamanho(valor) -> str:
    """Padroniza tamanho/numeração ('p', ' 38 ', '38.0' -> 'P', '38', '38')."""
    texto = str(valor or "").strip().upper().replace(",", ".")
    if texto.endswith(".0"):
        texto = texto[:-2]
    return texto


def tamanho_legivel(valor) -> str:
    """Remove o '.0' que o pandas pode introduzir em numerações."""
    texto = str(valor)
    return texto[:-2] if texto.endswith(".0") else texto


def proximo_id(df: pd.DataFrame, coluna: str, prefixo: str) -> str:
    """Gera o próximo identificador sequencial, ex.: V0004 a partir de V0003."""
    maior = 0
    if not df.empty and coluna in df.columns:
        for valor in df[coluna].astype(str):
            achado = re.search(r"(\d+)$", valor)
            if achado:
                maior = max(maior, int(achado.group(1)))
    return f"{prefixo}{maior + 1:04d}"


def escapar(valor) -> str:
    """Escapa texto que vai para HTML (proteção contra quebra de layout)."""
    return html.escape(str(valor))
