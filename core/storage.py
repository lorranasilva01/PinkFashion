"""Persistência em CSV + inicialização automática dos arquivos de exemplo.

Arquivos (na raiz do projeto):
- estoque.csv -> uma linha por artigo + cor + tamanho (grade)
- vendas.csv  -> uma linha por venda (itens em JSON)
- trocas.csv  -> uma linha por troca/devolução
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from core.schema import (
    COLUNAS_ESTOQUE,
    COLUNAS_TROCAS,
    COLUNAS_VENDAS,
    df_vazio,
)
from core.seed import criar_dados_exemplo

RAIZ = Path(__file__).resolve().parent.parent
ARQ_ESTOQUE = RAIZ / "estoque.csv"
ARQ_VENDAS = RAIZ / "vendas.csv"
ARQ_TROCAS = RAIZ / "trocas.csv"


def _ler_csv(caminho: Path, colunas: list[str]) -> pd.DataFrame | None:
    """Lê um CSV preservando textos (ids, tamanhos e JSON) como string."""
    if not caminho.exists():
        return None
    df = pd.read_csv(caminho, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    for coluna in colunas:
        if coluna not in df.columns:
            df[coluna] = ""
    return df[colunas].reset_index(drop=True)


def _converter_estoque(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["valor_unitario"] = pd.to_numeric(df["valor_unitario"], errors="coerce").fillna(0.0)
    df["quantidade"] = (
        pd.to_numeric(df["quantidade"], errors="coerce").fillna(0).astype(int)
    )
    df["tamanho"] = df["tamanho"].astype(str).str.replace(r"\.0$", "", regex=True)
    return df


def _converter_vendas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for coluna in ("total_pecas",):
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce").fillna(0).astype(int)
    for coluna in ("subtotal_bruto", "percentual_desconto", "valor_desconto", "total_final"):
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce").fillna(0.0)
    return df


def _converter_trocas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["diferenca_valor"] = pd.to_numeric(
        df["diferenca_valor"], errors="coerce"
    ).fillna(0.0)
    return df


def salvar_tudo(
    estoque: pd.DataFrame, vendas: pd.DataFrame, trocas: pd.DataFrame
) -> None:
    """Grava os três CSVs com BOM UTF-8 (abre corretamente no Excel)."""
    RAIZ.mkdir(parents=True, exist_ok=True)
    estoque.reindex(columns=COLUNAS_ESTOQUE).to_csv(
        ARQ_ESTOQUE, index=False, encoding="utf-8-sig"
    )
    vendas.reindex(columns=COLUNAS_VENDAS).to_csv(
        ARQ_VENDAS, index=False, encoding="utf-8-sig"
    )
    trocas.reindex(columns=COLUNAS_TROCAS).to_csv(
        ARQ_TROCAS, index=False, encoding="utf-8-sig"
    )


def carregar_tudo() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Carrega os CSVs; se não existirem, cria automaticamente com exemplos."""
    estoque = _ler_csv(ARQ_ESTOQUE, COLUNAS_ESTOQUE)
    vendas = _ler_csv(ARQ_VENDAS, COLUNAS_VENDAS)
    trocas = _ler_csv(ARQ_TROCAS, COLUNAS_TROCAS)

    criou_arquivo = False

    if estoque is None:
        estoque, vendas_exemplo, trocas_exemplo = criar_dados_exemplo()
        if vendas is None:
            vendas = vendas_exemplo
        if trocas is None:
            trocas = trocas_exemplo
        criou_arquivo = True

    if vendas is None:
        vendas = df_vazio(COLUNAS_VENDAS)
        criou_arquivo = True
    if trocas is None:
        trocas = df_vazio(COLUNAS_TROCAS)
        criou_arquivo = True

    estoque = _converter_estoque(estoque)
    vendas = _converter_vendas(vendas)
    trocas = _converter_trocas(trocas)

    if criou_arquivo:
        salvar_tudo(estoque, vendas, trocas)

    return estoque, vendas, trocas


def restaurar_exemplo() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Recria os CSVs com os dados de exemplo (usado para reiniciar a demo)."""
    estoque, vendas, trocas = criar_dados_exemplo()
    salvar_tudo(estoque, vendas, trocas)
    return estoque, vendas, trocas
