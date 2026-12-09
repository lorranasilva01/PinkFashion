"""Regras de inventário: cadastro com grade, soma de duplicados e filtros."""

from __future__ import annotations

import pandas as pd

from core.schema import COLUNAS_ESTOQUE
from core.utils import (
    ErroDeNegocio,
    arredondar,
    normalizar_tamanho,
    normalizar_texto,
    proximo_id,
    tamanho_legivel,
)


def chave_item(artigo: str, cor: str, tamanho: str) -> tuple[str, str, str]:
    """Chave de unicidade: mesmo artigo + cor + tamanho = mesma linha da grade."""
    return (
        normalizar_texto(artigo),
        normalizar_texto(cor),
        normalizar_tamanho(tamanho),
    )


def adicionar_ou_somar(
    estoque: pd.DataFrame,
    artigo: str,
    categoria: str,
    tamanho: str,
    cor: str,
    valor_unitario: float,
    quantidade: int,
    data_hora: str,
) -> tuple[pd.DataFrame, dict]:
    """Cadastra um item da grade ou soma a quantidade se ele já existir.

    - Se já existir (artigo + cor + tamanho), SOMA a quantidade e mantém o
      preço atual, avisando claramente o que aconteceu.
    - Se não existir, cria uma nova linha com id sequencial (E0001, E0002...).

    Retorna (novo_estoque, resultado) com:
    resultado = {"status": "criado" | "somado", "id": ..., "quantidade_anterior": ..., "preco": ...}
    """
    artigo = str(artigo or "").strip()
    cor = str(cor or "").strip()
    tamanho = tamanho_legivel(tamanho)

    if not artigo:
        raise ErroDeNegocio("Informe o nome do artigo.")
    if not cor:
        raise ErroDeNegocio("Informe a cor do artigo.")
    if categoria not in ("Roupas", "Calçados", "Acessórios"):
        raise ErroDeNegocio("Categoria inválida.")
    if float(valor_unitario) <= 0:
        raise ErroDeNegocio("O valor unitário precisa ser maior que zero.")
    if int(quantidade) <= 0:
        raise ErroDeNegocio("A quantidade precisa ser maior que zero.")

    novo = estoque.copy()
    alvo = chave_item(artigo, cor, tamanho)

    mascara = novo.apply(
        lambda linha: chave_item(linha["artigo"], linha["cor"], linha["tamanho"]) == alvo,
        axis=1,
    )

    if mascara.any():
        indice = novo.index[mascara][0]
        quantidade_anterior = int(novo.at[indice, "quantidade"])
        novo.at[indice, "quantidade"] = quantidade_anterior + int(quantidade)
        novo.at[indice, "atualizado_em"] = data_hora
        return novo, {
            "status": "somado",
            "id": str(novo.at[indice, "id"]),
            "quantidade_anterior": quantidade_anterior,
            "preco": float(novo.at[indice, "valor_unitario"]),
        }

    novo_item = {
        "id": proximo_id(novo, "id", "E"),
        "artigo": artigo,
        "categoria": categoria,
        "tamanho": tamanho,
        "cor": cor,
        "valor_unitario": arredondar(valor_unitario),
        "quantidade": int(quantidade),
        "atualizado_em": data_hora,
    }
    novo = pd.concat([novo, pd.DataFrame([novo_item], columns=COLUNAS_ESTOQUE)], ignore_index=True)
    return novo, {
        "status": "criado",
        "id": novo_item["id"],
        "quantidade_anterior": 0,
        "preco": novo_item["valor_unitario"],
    }


def ajustar_item(
    estoque: pd.DataFrame,
    id_item: str,
    nova_quantidade: int,
    novo_valor: float,
    data_hora: str,
) -> pd.DataFrame:
    """Ajuste manual de quantidade/preço de uma linha da grade (inventário)."""
    if int(nova_quantidade) < 0:
        raise ErroDeNegocio("A quantidade não pode ser negativa.")
    if float(novo_valor) <= 0:
        raise ErroDeNegocio("O valor unitário precisa ser maior que zero.")

    indices = estoque.index[estoque["id"] == id_item]
    if len(indices) == 0:
        raise ErroDeNegocio("Item não encontrado no estoque.")

    novo = estoque.copy()
    indice = indices[0]
    novo.at[indice, "quantidade"] = int(nova_quantidade)
    novo.at[indice, "valor_unitario"] = arredondar(novo_valor)
    novo.at[indice, "atualizado_em"] = data_hora
    return novo


def filtrar_estoque(
    estoque: pd.DataFrame,
    busca: str = "",
    categorias: list[str] | None = None,
    tamanhos: list[str] | None = None,
    apenas_esgotados: bool = False,
    apenas_baixo: bool = False,
) -> pd.DataFrame:
    """Filtros da consulta de estoque (nome/cor, categoria, tamanho e status)."""
    filtrado = estoque.copy()

    if busca.strip():
        termo = normalizar_texto(busca)
        mascara = (
            filtrado["artigo"].map(normalizar_texto).str.contains(termo, regex=False)
            | filtrado["cor"].map(normalizar_texto).str.contains(termo, regex=False)
        )
        filtrado = filtrado[mascara]

    if categorias:
        filtrado = filtrado[filtrado["categoria"].isin(categorias)]

    if tamanhos:
        filtrado = filtrado[
            filtrado["tamanho"].map(normalizar_tamanho).isin(
                [normalizar_tamanho(t) for t in tamanhos]
            )
        ]

    if apenas_esgotados:
        filtrado = filtrado[filtrado["quantidade"] <= 0]
    elif apenas_baixo:
        filtrado = filtrado[filtrado["quantidade"] <= 3]

    return filtrado.reset_index(drop=True)


def resumo_estoque(estoque: pd.DataFrame) -> dict:
    """Indicadores usados nos cartões do topo das telas."""
    return {
        "artigos": int(len(estoque)),
        "pecas": int(estoque["quantidade"].sum()),
        "valor_potencial": float((estoque["quantidade"] * estoque["valor_unitario"]).sum()),
        "esgotados": int((estoque["quantidade"] <= 0).sum()),
        "baixo": int(((estoque["quantidade"] > 0) & (estoque["quantidade"] <= 3)).sum()),
    }
