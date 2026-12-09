"""Regras de venda: carrinho, desconto progressivo e baixa de estoque.

Regra de desconto (exigida no trabalho):
- 1 a 2 peças  -> sem desconto
- 3 a 4 peças  -> 5%  (a regra "acima de 2 peças")
- 5 peças ou mais -> 15% (a regra "acima de 4 peças")
"""

from __future__ import annotations

import json

import pandas as pd

from core.schema import COLUNAS_VENDAS
from core.utils import ErroDeNegocio, arredondar, proximo_id

LIMIAR_DESCONTO_5 = 3   # 3 peças já entram nos 5%
LIMIAR_DESCONTO_15 = 5  # 5 peças já entram nos 15%


def percentual_desconto(total_pecas: int) -> float:
    """Calcula o percentual de desconto pela quantidade TOTAL de peças.

    >>> percentual_desconto(2)
    0.0
    >>> percentual_desconto(3)
    0.05
    >>> percentual_desconto(5)
    0.15
    """
    if total_pecas >= LIMIAR_DESCONTO_15:
        return 0.15
    if total_pecas >= LIMIAR_DESCONTO_5:
        return 0.05
    return 0.0


def descricao_regra_desconto() -> str:
    """Texto único usado na interface para deixar a regra explícita."""
    return (
        "1 a 2 peças: sem desconto · 3 a 4 peças: 5% · "
        "5 peças ou mais: 15% (progressivo, sobre o subtotal bruto)"
    )


def itens_da_venda(venda) -> list[dict]:
    """Converte a coluna JSON 'itens' da venda em uma lista de dicionários."""
    try:
        itens = json.loads(venda["itens"])
        return itens if isinstance(itens, list) else []
    except (TypeError, ValueError, KeyError):
        return []


def montar_itens_carrinho(carrinho: list[dict], estoque: pd.DataFrame) -> list[dict]:
    """Junta o carrinho (id + quantidade) com os dados atuais do estoque."""
    itens: list[dict] = []
    for linha in carrinho:
        achado = estoque.loc[estoque["id"] == linha["id_item"]]
        if achado.empty:
            continue
        item = achado.iloc[0]
        itens.append(
            {
                "id_item": str(item["id"]),
                "artigo": str(item["artigo"]),
                "categoria": str(item["categoria"]),
                "tamanho": str(item["tamanho"]),
                "cor": str(item["cor"]),
                "valor_unitario": float(item["valor_unitario"]),
                "quantidade": int(linha["quantidade"]),
            }
        )
    return itens


def calcular_resumo(itens: list[dict]) -> dict:
    """Calcula peças, subtotal, desconto e total final da venda."""
    total_pecas = sum(int(item["quantidade"]) for item in itens)
    subtotal = arredondar(
        sum(float(item["valor_unitario"]) * int(item["quantidade"]) for item in itens)
    )
    percentual = percentual_desconto(total_pecas)
    desconto = arredondar(subtotal * percentual)
    total_final = arredondar(subtotal - desconto)
    return {
        "total_pecas": total_pecas,
        "subtotal_bruto": subtotal,
        "percentual_desconto": percentual,
        "valor_desconto": desconto,
        "total_final": total_final,
    }


def quantidade_no_carrinho(carrinho: list[dict], id_item: str) -> int:
    """Soma quantas unidades de um item já estão reservadas no carrinho."""
    return sum(
        int(linha["quantidade"]) for linha in carrinho if linha["id_item"] == id_item
    )


def disponivel_para_venda(
    estoque: pd.DataFrame, carrinho: list[dict], id_item: str
) -> int:
    """Estoque físico menos o que já está no carrinho (evita vender duas vezes)."""
    achado = estoque.loc[estoque["id"] == id_item]
    if achado.empty:
        return 0
    return int(achado.iloc[0]["quantidade"]) - quantidade_no_carrinho(carrinho, id_item)


def adicionar_item_ao_carrinho(
    carrinho: list[dict], estoque: pd.DataFrame, id_item: str, quantidade: int
) -> tuple[list[dict], str | None]:
    """Adiciona/merge unidades no carrinho.

    Retorna (novo_carrinho, mensagem_de_erro). Se houver erro, o carrinho
    original é devolvido sem alterações.
    """
    if quantidade <= 0:
        return carrinho, "A quantidade precisa ser maior que zero."

    disponivel = disponivel_para_venda(estoque, carrinho, id_item)
    if disponivel <= 0:
        return carrinho, "Este item não possui mais unidades disponíveis para venda."
    if quantidade > disponivel:
        return carrinho, f"Estoque insuficiente: disponível {disponivel} unidade(s)."

    novo = [dict(linha) for linha in carrinho]
    for linha in novo:
        if linha["id_item"] == id_item:
            linha["quantidade"] = int(linha["quantidade"]) + quantidade
            return novo, None

    novo.append({"id_item": id_item, "quantidade": quantidade})
    return novo, None


def remover_item_do_carrinho(carrinho: list[dict], id_item: str) -> list[dict]:
    """Remove um item inteiro da comanda atual."""
    return [dict(linha) for linha in carrinho if linha["id_item"] != id_item]


def validar_carrinho(itens: list[dict], estoque: pd.DataFrame) -> list[str]:
    """Confere o carrinho contra o estoque atual (chamado antes de finalizar)."""
    problemas: list[str] = []
    if not itens:
        problemas.append("O carrinho está vazio. Adicione pelo menos um item.")
        return problemas

    for item in itens:
        achado = estoque.loc[estoque["id"] == item["id_item"]]
        if achado.empty:
            problemas.append(
                f"O item '{item['artigo']}' ({item['tamanho']}) não está mais no estoque."
            )
            continue
        disponivel = int(achado.iloc[0]["quantidade"])
        if item["quantidade"] > disponivel:
            problemas.append(
                f"Estoque insuficiente para {item['artigo']} ({item['cor']} · "
                f"{item['tamanho']}): pedido {item['quantidade']}, disponível {disponivel}."
            )
    return problemas


def finalizar_venda(
    estoque: pd.DataFrame,
    vendas: pd.DataFrame,
    carrinho: list[dict],
    data_hora: str,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Fecha a venda: valida, dá baixa no estoque e registra o histórico.

    Retorna (novo_estoque, novas_vendas, venda_registrada).
    Levanta ErroDeNegocio se algo estiver inválido (nada é alterado).
    """
    itens = montar_itens_carrinho(carrinho, estoque)
    problemas = validar_carrinho(itens, estoque)
    if problemas:
        raise ErroDeNegocio(" ".join(problemas))

    novo_estoque = estoque.copy()

    # Baixa de estoque linha a linha, sempre pelo id do item da grade.
    for item in itens:
        indices = novo_estoque.index[novo_estoque["id"] == item["id_item"]]
        if len(indices) == 0:
            raise ErroDeNegocio(
                f"Item '{item['artigo']}' ({item['tamanho']}) não encontrado no estoque."
            )
        indice = indices[0]
        nova_quantidade = int(novo_estoque.at[indice, "quantidade"]) - int(
            item["quantidade"]
        )
        if nova_quantidade < 0:
            raise ErroDeNegocio(
                f"Estoque insuficiente para {item['artigo']} ({item['tamanho']})."
            )
        novo_estoque.at[indice, "quantidade"] = nova_quantidade
        novo_estoque.at[indice, "atualizado_em"] = data_hora

    resumo = calcular_resumo(itens)
    venda = {
        "id_venda": proximo_id(vendas, "id_venda", "V"),
        "data_hora": data_hora,
        "itens": json.dumps(itens, ensure_ascii=False),
        **resumo,
    }
    linha_venda = pd.DataFrame([venda], columns=COLUNAS_VENDAS)
    if vendas.empty:
        novas_vendas = linha_venda
    else:
        novas_vendas = pd.concat([vendas, linha_venda], ignore_index=True)
    return novo_estoque, novas_vendas, venda
