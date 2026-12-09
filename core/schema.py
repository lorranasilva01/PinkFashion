"""Constantes de esquema dos arquivos CSV e DataFrames vazios."""

from __future__ import annotations

import pandas as pd

COLUNAS_ESTOQUE = [
    "id",
    "artigo",
    "categoria",
    "tamanho",
    "cor",
    "valor_unitario",
    "quantidade",
    "atualizado_em",
]

COLUNAS_VENDAS = [
    "id_venda",
    "data_hora",
    "itens",
    "total_pecas",
    "subtotal_bruto",
    "percentual_desconto",
    "valor_desconto",
    "total_final",
]

COLUNAS_TROCAS = [
    "id_movimento",
    "data_hora",
    "id_venda",
    "tipo",
    "itens_devolvidos",
    "itens_novos",
    "diferenca_valor",
    "observacao",
]

CATEGORIAS = ["Roupas", "Calçados", "Acessórios"]

TAMANHOS_POR_CATEGORIA = {
    "Roupas": ["P", "M", "G", "GG"],
    "Calçados": [str(n) for n in range(34, 45)],
    "Acessórios": ["Único"],
}

EMOJI_CATEGORIA = {
    "Roupas": "👕",
    "Calçados": "👟",
    "Acessórios": "👜",
}


def df_vazio(colunas: list[str]) -> pd.DataFrame:
    """Cria um DataFrame vazio já com as colunas esperadas."""
    return pd.DataFrame(columns=colunas)
