"""Regras de trocas e devoluções.

Fluxo:
1. Seleciona-se uma venda anterior.
2. O sistema calcula quanto de cada item já foi devolvido/trocado
   (lendo o histórico de trocas), impedindo devolver mais do que foi vendido.
3. Devolução: o item volta ao estoque e o valor é registrado como crédito.
4. Troca: o item antigo volta ao estoque, o novo item é baixado (com validação
   de disponibilidade) e a diferença de valor é registrada.
"""

from __future__ import annotations

import json

import pandas as pd

from core.schema import COLUNAS_TROCAS
from core.sales import itens_da_venda
from core.utils import ErroDeNegocio, arredondar, proximo_id

TIPOS_MOVIMENTO = ["Devolução", "Troca"]


def devolucoes_por_item(trocas: pd.DataFrame, id_venda: str) -> dict[str, int]:
    """Soma quantas unidades de cada item já voltaram em trocas/devoluções."""
    totais: dict[str, int] = {}
    if trocas.empty:
        return totais

    movimentos = trocas[trocas["id_venda"] == id_venda]
    for _, movimento in movimentos.iterrows():
        try:
            devolvidos = json.loads(movimento["itens_devolvidos"])
        except (TypeError, ValueError):
            continue
        if not isinstance(devolvidos, list):
            continue
        for item in devolvidos:
            id_item = str(item.get("id_item", ""))
            totais[id_item] = totais.get(id_item, 0) + int(item.get("quantidade", 0))
    return totais


def itens_para_retorno(venda, trocas: pd.DataFrame) -> list[dict]:
    """Lista os itens da venda que ainda possuem unidades para devolver/trocar."""
    devolvidos = devolucoes_por_item(trocas, str(venda["id_venda"]))
    resultado: list[dict] = []
    for item in itens_da_venda(venda):
        ja_devolvida = devolvidos.get(str(item["id_item"]), 0)
        disponivel = int(item["quantidade"]) - ja_devolvida
        if disponivel > 0:
            resultado.append(
                {
                    **item,
                    "ja_devolvida": ja_devolvida,
                    "disponivel": disponivel,
                }
            )
    return resultado


def processar_movimento(
    estoque: pd.DataFrame,
    trocas: pd.DataFrame,
    venda,
    id_item: str,
    quantidade: int,
    tipo: str,
    id_item_novo: str | None,
    data_hora: str,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Processa uma devolução ou troca e atualiza o estoque.

    Retorna (novo_estoque, novas_trocas, movimento_registrado).
    Levanta ErroDeNegocio para qualquer inconsistência (nada é alterado).
    """
    if tipo not in TIPOS_MOVIMENTO:
        raise ErroDeNegocio("Tipo de movimento inválido.")
    if int(quantidade) <= 0:
        raise ErroDeNegocio("A quantidade precisa ser maior que zero.")

    itens_venda = itens_da_venda(venda)
    item_venda = next(
        (item for item in itens_venda if str(item.get("id_item")) == str(id_item)), None
    )
    if item_venda is None:
        raise ErroDeNegocio("O item selecionado não pertence a esta venda.")

    devolvidos = devolucoes_por_item(trocas, str(venda["id_venda"]))
    ja_devolvida = devolvidos.get(str(id_item), 0)
    disponivel = int(item_venda["quantidade"]) - ja_devolvida
    if quantidade > disponivel:
        raise ErroDeNegocio(
            f"Esta venda permite devolver no máximo {disponivel} unidade(s) deste item."
        )

    novo_estoque = estoque.copy()
    indices_antigo = novo_estoque.index[novo_estoque["id"] == str(id_item)]
    if len(indices_antigo) == 0:
        raise ErroDeNegocio("O item original não está mais cadastrado no estoque.")

    # 1) Devolve o item antigo ao estoque
    indice_antigo = indices_antigo[0]
    novo_estoque.at[indice_antigo, "quantidade"] = (
        int(novo_estoque.at[indice_antigo, "quantidade"]) + int(quantidade)
    )
    novo_estoque.at[indice_antigo, "atualizado_em"] = data_hora

    itens_devolvidos = [
        {
            "id_item": str(item_venda["id_item"]),
            "artigo": str(item_venda["artigo"]),
            "cor": str(item_venda["cor"]),
            "tamanho": str(item_venda["tamanho"]),
            "valor_unitario": float(item_venda["valor_unitario"]),
            "quantidade": int(quantidade),
        }
    ]
    itens_novos: list[dict] = []
    diferenca = arredondar(-float(item_venda["valor_unitario"]) * int(quantidade))
    observacao = (
        f"{tipo} de {quantidade} un. de {item_venda['artigo']} "
        f"({item_venda['cor']} · {item_venda['tamanho']})."
    )

    # 2) Se for troca, valida e baixa o item novo
    if tipo == "Troca":
        if not id_item_novo:
            raise ErroDeNegocio("Selecione o item novo para a troca.")
        if str(id_item_novo) == str(id_item):
            raise ErroDeNegocio(
                "Selecione um item diferente para a troca "
                "(para devolver o mesmo item, use 'Devolução')."
            )

        indices_novo = novo_estoque.index[novo_estoque["id"] == str(id_item_novo)]
        if len(indices_novo) == 0:
            raise ErroDeNegocio("O item novo escolhido não existe no estoque.")
        indice_novo = indices_novo[0]
        disponivel_novo = int(novo_estoque.at[indice_novo, "quantidade"])
        if disponivel_novo < int(quantidade):
            raise ErroDeNegocio(
                f"Estoque insuficiente do item novo (disponível: {disponivel_novo})."
            )

        novo_estoque.at[indice_novo, "quantidade"] = disponivel_novo - int(quantidade)
        novo_estoque.at[indice_novo, "atualizado_em"] = data_hora

        item_novo = novo_estoque.loc[indice_novo]
        itens_novos = [
            {
                "id_item": str(item_novo["id"]),
                "artigo": str(item_novo["artigo"]),
                "cor": str(item_novo["cor"]),
                "tamanho": str(item_novo["tamanho"]),
                "valor_unitario": float(item_novo["valor_unitario"]),
                "quantidade": int(quantidade),
            }
        ]
        diferenca = arredondar(
            (float(item_novo["valor_unitario"]) - float(item_venda["valor_unitario"]))
            * int(quantidade)
        )
        observacao += (
            f" Trocado por {item_novo['artigo']} "
            f"({item_novo['cor']} · {item_novo['tamanho']})."
        )

    movimento = {
        "id_movimento": proximo_id(trocas, "id_movimento", "T"),
        "data_hora": data_hora,
        "id_venda": str(venda["id_venda"]),
        "tipo": tipo,
        "itens_devolvidos": json.dumps(itens_devolvidos, ensure_ascii=False),
        "itens_novos": json.dumps(itens_novos, ensure_ascii=False),
        "diferenca_valor": diferenca,
        "observacao": observacao,
    }
    linha_movimento = pd.DataFrame([movimento], columns=COLUNAS_TROCAS)
    if trocas.empty:
        novas_trocas = linha_movimento
    else:
        novas_trocas = pd.concat([trocas, linha_movimento], ignore_index=True)
    return novo_estoque, novas_trocas, movimento
