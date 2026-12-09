"""Dados de exemplo criados automaticamente no primeiro uso.

Assim o sistema já abre com estoque em grade, vendas de demonstração
(inclusive com desconto progressivo) e um movimento de devolução.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta

import pandas as pd

from core.schema import COLUNAS_ESTOQUE, COLUNAS_TROCAS, COLUNAS_VENDAS, df_vazio
from core.sales import calcular_resumo
from core.utils import arredondar

# (artigo, categoria, cor, valor unitário, [(tamanho, quantidade), ...])
CATALOGO: list[tuple[str, str, str, float, list[tuple[str, int]]]] = [
    # Roupas ---------------------------------------------------------------
    ("Camiseta Oversized Básica", "Roupas", "Preto", 79.90, [("P", 10), ("M", 14), ("G", 12), ("GG", 6)]),
    ("Camiseta Oversized Básica", "Roupas", "Branco", 79.90, [("P", 8), ("M", 9), ("G", 7), ("GG", 0)]),
    ("Camiseta Oversized Pink", "Roupas", "Rosa", 89.90, [("P", 4), ("M", 6), ("G", 5), ("GG", 2)]),
    ("Cropped Moletom", "Roupas", "Lilás", 129.90, [("P", 5), ("M", 0), ("G", 4), ("GG", 0)]),
    ("Calça Cargo Wide", "Roupas", "Verde Militar", 189.90, [("P", 6), ("M", 8), ("G", 6), ("GG", 3)]),
    ("Calça Cargo Wide", "Roupas", "Preto", 189.90, [("P", 4), ("M", 7), ("G", 5), ("GG", 2)]),
    ("Vestido Slip", "Roupas", "Off White", 149.90, [("P", 3), ("M", 5), ("G", 2), ("GG", 0)]),
    ("Jaqueta Corta-Vento", "Roupas", "Rosa", 219.90, [("P", 3), ("M", 4), ("G", 3), ("GG", 2)]),
    ("Blusa Canelada", "Roupas", "Bege", 69.90, [("P", 9), ("M", 11), ("G", 8), ("GG", 4)]),
    ("Moletom Oversized", "Roupas", "Cinza", 179.90, [("P", 4), ("M", 6), ("G", 5), ("GG", 3)]),
    ("Bermuda Alfaiataria", "Roupas", "Preto", 119.90, [("P", 5), ("M", 6), ("G", 4), ("GG", 2)]),
    ("Regata Básica", "Roupas", "Branco", 49.90, [("P", 12), ("M", 10), ("G", 8), ("GG", 5)]),
    # Calçados ------------------------------------------------------------
    ("Tênis Chunky Platform", "Calçados", "Branco", 299.90, [("34", 3), ("35", 4), ("36", 6), ("37", 5), ("38", 4), ("39", 2), ("40", 0)]),
    ("Tênis Runner", "Calçados", "Rosa", 259.90, [("35", 2), ("36", 3), ("37", 4), ("38", 3), ("39", 2), ("40", 1)]),
    ("Mule Tratorada", "Calçados", "Preto", 229.90, [("34", 2), ("35", 3), ("36", 4), ("37", 3), ("38", 2), ("39", 1), ("40", 0)]),
    ("Coturno Bota", "Calçados", "Preto", 349.90, [("35", 1), ("36", 2), ("37", 3), ("38", 2), ("39", 1), ("40", 0)]),
    ("Sandália Plataforma", "Calçados", "Bege", 179.90, [("34", 2), ("35", 3), ("36", 2), ("37", 4), ("38", 3), ("39", 0)]),
    ("Chinelo Slide", "Calçados", "Rosa", 59.90, [("34", 6), ("35", 8), ("36", 9), ("37", 7), ("38", 5), ("39", 4), ("40", 3), ("41", 2), ("42", 1)]),
    # Acessórios ----------------------------------------------------------
    ("Boné Aba Reta", "Acessórios", "Rosa", 69.90, [("Único", 10)]),
    ("Bolsa Shoulder", "Acessórios", "Preto", 159.90, [("Único", 4)]),
    ("Cinto Couro Sintético", "Acessórios", "Bege", 89.90, [("Único", 6)]),
    ("Meia Listrada (par)", "Acessórios", "Branco", 29.90, [("Único", 15)]),
    ("Óculos Retro", "Acessórios", "Preto", 99.90, [("Único", 0)]),
]


def _montar_estoque() -> pd.DataFrame:
    """Gera uma linha por tamanho/numeração (a 'grade' do estoque)."""
    linhas = []
    for artigo, categoria, cor, valor, grade in CATALOGO:
        for tamanho, quantidade in grade:
            linhas.append(
                {
                    "id": f"E{len(linhas) + 1:04d}",
                    "artigo": artigo,
                    "categoria": categoria,
                    "tamanho": tamanho,
                    "cor": cor,
                    "valor_unitario": valor,
                    "quantidade": quantidade,
                    "atualizado_em": (datetime.now() - timedelta(days=10)).strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                }
            )
    return pd.DataFrame(linhas, columns=COLUNAS_ESTOQUE)


def _linha_estoque(estoque: pd.DataFrame, artigo: str, cor: str, tamanho: str) -> pd.Series:
    achado = estoque[
        (estoque["artigo"] == artigo)
        & (estoque["cor"] == cor)
        & (estoque["tamanho"] == tamanho)
    ]
    if achado.empty:
        raise ValueError(f"Item de exemplo não encontrado: {artigo} {cor} {tamanho}")
    return achado.iloc[0]


def _montar_venda(
    estoque: pd.DataFrame,
    numero: int,
    data_hora: str,
    definicoes: list[tuple[str, str, str, int]],
) -> dict:
    """Monta uma venda de exemplo usando as mesmas regras do sistema real."""
    itens = []
    for artigo, cor, tamanho, quantidade in definicoes:
        linha = _linha_estoque(estoque, artigo, cor, tamanho)
        itens.append(
            {
                "id_item": str(linha["id"]),
                "artigo": artigo,
                "categoria": str(linha["categoria"]),
                "tamanho": tamanho,
                "cor": cor,
                "valor_unitario": float(linha["valor_unitario"]),
                "quantidade": quantidade,
            }
        )
    resumo = calcular_resumo(itens)
    return {
        "id_venda": f"V{numero:04d}",
        "data_hora": data_hora,
        "itens": json.dumps(itens, ensure_ascii=False),
        **resumo,
    }


def _montar_vendas(estoque: pd.DataFrame) -> pd.DataFrame:
    agora = datetime.now()
    vendas = [
        _montar_venda(
            estoque,
            1,
            (agora - timedelta(days=5, hours=2)).strftime("%Y-%m-%d %H:%M:%S"),
            [
                ("Camiseta Oversized Básica", "Preto", "M", 1),
                ("Meia Listrada (par)", "Branco", "Único", 1),
            ],
        ),
        _montar_venda(
            estoque,
            2,
            (agora - timedelta(days=2, hours=1)).strftime("%Y-%m-%d %H:%M:%S"),
            [
                ("Tênis Runner", "Rosa", "38", 1),
                ("Camiseta Oversized Pink", "Rosa", "M", 1),
                ("Boné Aba Reta", "Rosa", "Único", 1),
            ],
        ),
        _montar_venda(
            estoque,
            3,
            (agora - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
            [
                ("Calça Cargo Wide", "Verde Militar", "M", 1),
                ("Blusa Canelada", "Bege", "M", 1),
                ("Chinelo Slide", "Rosa", "36", 1),
                ("Regata Básica", "Branco", "P", 1),
                ("Meia Listrada (par)", "Branco", "Único", 1),
            ],
        ),
    ]
    return pd.DataFrame(vendas, columns=COLUNAS_VENDAS)


def _montar_trocas(estoque: pd.DataFrame) -> pd.DataFrame:
    """Um movimento de devolução de exemplo (venda V0001, 1 meia)."""
    meia = _linha_estoque(estoque, "Meia Listrada (par)", "Branco", "Único")
    devolvido = {
        "id_item": str(meia["id"]),
        "artigo": "Meia Listrada (par)",
        "cor": "Branco",
        "tamanho": "Único",
        "valor_unitario": float(meia["valor_unitario"]),
        "quantidade": 1,
    }
    movimento = {
        "id_movimento": "T0001",
        "data_hora": (datetime.now() - timedelta(days=1, hours=3)).strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "id_venda": "V0001",
        "tipo": "Devolução",
        "itens_devolvidos": json.dumps([devolvido], ensure_ascii=False),
        "itens_novos": json.dumps([], ensure_ascii=False),
        "diferenca_valor": arredondar(-float(meia["valor_unitario"]) * 1),
        "observacao": "Devolução de 1 un. de Meia Listrada (par) (Branco · Único).",
    }
    return pd.DataFrame([movimento], columns=COLUNAS_TROCAS)


def criar_dados_exemplo() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Cria estoque, vendas e trocas de exemplo de forma consistente."""
    estoque = _montar_estoque()
    vendas = _montar_vendas(estoque)
    trocas = _montar_trocas(estoque)
    return estoque, vendas, trocas


def vendas_vazias() -> pd.DataFrame:
    return df_vazio(COLUNAS_VENDAS)


def trocas_vazias() -> pd.DataFrame:
    return df_vazio(COLUNAS_TROCAS)
