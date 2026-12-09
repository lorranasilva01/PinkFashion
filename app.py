"""Pink Fashion - Equipe 12 (app unico).

Rode com:
    python run.py
ou:
    streamlit run app.py
"""

from __future__ import annotations
import html
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import unicodedata
import webbrowser
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from datetime import datetime

# ---------------------------------------------------------------------------
# Utilidades / regras de negocio / dados / interface
# ---------------------------------------------------------------------------


# ==== core/utils.py ====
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

# ==== core/schema.py ====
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

# ==== core/sales.py ====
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

# ==== core/inventory.py ====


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

# ==== core/exchanges.py ====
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

# ==== core/seed.py ====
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

# ==== core/storage.py ====

RAIZ = Path(__file__).resolve().parent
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

# ==== telas/inicio.py ====
def _hero() -> None:
    st.title("Pink Fashion")
    st.subheader("Seu estilo. Suas regras. Seu pink.")
    st.write(
        "Sistema completo de vendas, grade de estoque e trocas para a loja Pink Fashion. "
        "Roupas e calçados sem rótulos, com atitude e com controle total do negócio."
    )
    st.caption("Nova coleção • Equipe 12 | Feminino • Masculino • Unissex • Calçados • Acessórios")
    st.info("**SEM GÊNERO • COM ATITUDE • MODA SEM RÓTULOS • ESTILO PARA TODOS • PINK É ATITUDE**")

def _radar_estoque(estoque) -> None:
    esgotados = estoque[estoque["quantidade"] <= 0]
    baixos = estoque[(estoque["quantidade"] > 0) & (estoque["quantidade"] <= 3)]

    with st.container(border=True):
        st.markdown("#### 📦 Radar do estoque")
        c1, c2 = st.columns(2)
        c1.metric("Esgotados", len(esgotados))
        c2.metric("Estoque baixo", len(baixos))
        st.caption(
            "Reponha os itens no módulo **Inventário**. Em qualquer tela, "
            "use o botão **⚡ Regras de desconto** para consultar as regras."
        )

    if len(esgotados):
        nomes = ", ".join(
            f"{linha.artigo} ({linha.tamanho})" for linha in esgotados.head(4).itertuples()
        )
        st.warning(
            f"🔴 {len(esgotados)} item(ns) esgotado(s): {nomes}"
            + ("..." if len(esgotados) > 4 else "")
        )
    else:
        st.success("🟢 Nenhum item esgotado no momento.")

    if len(baixos):
        st.info(f"🟡 {len(baixos)} item(ns) com estoque baixo (3 unidades ou menos).")


def _ultimas_vendas(vendas) -> None:
    ui.secao("🧾 Últimas vendas")
    if vendas.empty:
        st.info("Nenhuma venda registrada ainda. Abra o terminal de vendas para começar.")
        return

    ultimas = vendas.sort_values("data_hora", ascending=False).head(5).copy()
    tabela = ultimas[["id_venda", "data_hora", "total_pecas", "valor_desconto", "total_final"]].copy()
    tabela["data_hora"] = tabela["data_hora"].map(formatar_data_hora)
    tabela["valor_desconto"] = tabela["valor_desconto"].map(brl)
    tabela["total_final"] = tabela["total_final"].map(brl)
    tabela.columns = ["Venda", "Data/hora", "Peças", "Desconto", "Total"]

    st.dataframe(tabela, hide_index=True, width="stretch")


def render_inicio() -> None:
    estoque = st.session_state["estoque"]
    vendas = st.session_state["vendas"]

    _hero()

    col1, col2, _ = st.columns([1.3, 1.1, 2.6])
    with col1:
        ui.botao_navegar(
            "Abrir terminal de vendas",
            ui.PAGINA_VENDAS,
            type="primary",
            width="stretch",
        )
    with col2:
        ui.botao_navegar(
            "Cadastrar item na grade",
            ui.PAGINA_INVENTARIO,
            width="stretch",
        )

    receita = float(vendas["total_final"].sum()) if not vendas.empty else 0.0
    ticket = float(vendas["total_final"].mean()) if len(vendas) else 0.0
    ui.linha_metricas(
        [
            {"rotulo": "Peças em estoque", "valor": f"{int(estoque['quantidade'].sum())}"},
            {"rotulo": "Itens na grade", "valor": f"{len(estoque)}"},
            {
                "rotulo": "Vendas registradas",
                "valor": f"{len(vendas)}",
                "detalhe": f"ticket médio {brl(ticket)}",
            },
            {
                "rotulo": "Receita líquida",
                "valor": brl(receita),
                "detalhe": "após descontos progressivos",
                "destaque": True,
            },
        ]
    )

    ui.secao("🗂️ Categorias da loja")
    ui.cartoes_categorias(estoque)

    esquerda, direita = st.columns([1.15, 1], gap="large")
    with esquerda:
        _radar_estoque(estoque)
    with direita:
        _ultimas_vendas(vendas)

    with st.expander("🎤 Roteiro sugerido para a apresentação"):
        st.markdown(
            "1. **Início** — mostre os indicadores, categorias e a regra de desconto (botão ⚡).\n"
            "2. **Inventário** — cadastre um item novo e depois o mesmo item/tamanho "
            "novamente para provar que o sistema **soma** em vez de duplicar.\n"
            "3. **Terminal de vendas** — monte uma comanda com 2 peças (sem desconto), "
            "depois com 3 peças (5%) e por fim 5 peças (15%), mostrando o resumo.\n"
            "4. **Trocas** — selecione uma venda, devolva um item e faça uma troca por "
            "outro tamanho, mostrando o estoque atualizado nas duas linhas.\n"
            "5. **Relatórios** — filtre o estoque, veja os esgotados e o histórico "
            "com totais e detalhes de cada venda.\n"
            "6. **Persistência** — use “Salvar agora” na barra lateral e recarregue a "
            "página do navegador para provar que os dados continuam nos CSVs."
        )

    ui.rodape()

# ==== telas/inventario.py ====


def _status(quantidade: int) -> str:
    if quantidade <= 0:
        return "🔴 Esgotado"
    if quantidade <= 3:
        return "🟡 Baixo"
    return "🟢 OK"


def _processar_cadastro(
    estoque: pd.DataFrame,
    artigo: str,
    categoria: str,
    cor: str,
    valor: float,
    quantidades: dict[str, int],
) -> None:
    """Valida os campos e cadastra/soma cada tamanho informado na grade."""
    erros = []
    if not artigo.strip():
        erros.append("Informe o nome do artigo.")
    if not cor.strip():
        erros.append("Informe a cor do artigo.")
    if float(valor) <= 0:
        erros.append("O valor unitário precisa ser maior que zero.")
    if not any(int(qtd) > 0 for qtd in quantidades.values()):
        erros.append("Informe pelo menos um tamanho/numeração com quantidade maior que zero.")

    if erros:
        for erro in erros:
            st.error(erro)
        return

    novo_estoque = estoque
    criados: list[str] = []
    somados: list[str] = []
    agora = agora_iso()

    try:
        for tamanho, quantidade in quantidades.items():
            if int(quantidade) <= 0:
                continue
            novo_estoque, resultado = adicionar_ou_somar(
                novo_estoque,
                artigo.strip(),
                categoria,
                tamanho,
                cor.strip(),
                float(valor),
                int(quantidade),
                agora,
            )
            if resultado["status"] == "criado":
                criados.append(tamanho_legivel(tamanho))
            else:
                somados.append(
                    f"{tamanho_legivel(tamanho)} (+{int(quantidade)} → "
                    f"{resultado['quantidade_anterior'] + int(quantidade)})"
                )
    except ErroDeNegocio as erro:
        st.error(str(erro))
        return

    ui.atualizar_dados(estoque=novo_estoque)

    partes = []
    if criados:
        partes.append(f"{len(criados)} novo(s): {', '.join(criados)}")
    if somados:
        partes.append(f"{len(somados)} atualizado(s): {', '.join(somados)} (preço mantido)")

    ui.avisar(
        "success",
        "Grade processada com sucesso — " + " · ".join(partes) + ".",
    )
    st.rerun()


def _formulario_cadastro(estoque: pd.DataFrame) -> None:
    ui.secao("➕ Cadastrar item / grade")
    with st.container(border=True):
        c1, c2, c3 = st.columns([2.2, 1, 1])
        artigo = c1.text_input(
            "Nome do artigo",
            placeholder="Ex.: Camiseta Oversized Básica",
            key="inv_artigo",
        )
        categoria = c2.selectbox("Categoria", CATEGORIAS, key="inv_categoria")
        cor = c3.text_input("Cor", placeholder="Ex.: Rosa", key="inv_cor")

        c4, c5 = st.columns([1, 2])
        valor = c4.number_input(
            "Valor unitário (R$)",
            min_value=0.01,
            step=1.0,
            format="%.2f",
            value=79.90,
            key="inv_valor",
        )
        with c5:
            st.write("")
            modo_grade = st.toggle(
                "Cadastrar grade completa (vários tamanhos de uma vez)",
                key="inv_modo_grade",
                help="Ative para informar a quantidade de todos os tamanhos da categoria.",
            )

        tamanhos = TAMANHOS_POR_CATEGORIA.get(categoria, ["Único"])

        if modo_grade:
            colunas = st.columns(min(4, len(tamanhos)))
            quantidades: dict[str, int] = {}
            for indice, tamanho in enumerate(tamanhos):
                with colunas[indice % len(colunas)]:
                    quantidades[tamanho] = st.number_input(
                        f"Tam. {tamanho}",
                        min_value=0,
                        step=1,
                        value=0,
                        key=f"inv_grade_{categoria}_{tamanho}",
                    )
            if st.button("Cadastrar grade", type="primary", key="inv_btn_grade"):
                _processar_cadastro(estoque, artigo, categoria, cor, valor, quantidades)
        else:
            c6, c7, c8 = st.columns([1, 1, 2])
            tamanho = c6.selectbox(
                "Tamanho / numeração", tamanhos, key=f"inv_tamanho_{categoria}"
            )
            quantidade = c7.number_input(
                "Quantidade",
                min_value=1,
                step=1,
                value=1,
                key=f"inv_quantidade_{categoria}",
            )
            with c8:
                st.write("")
                adicionar = st.button(
                    "Adicionar ao estoque", type="primary", key="inv_btn_add"
                )
            if adicionar:
                _processar_cadastro(
                    estoque, artigo, categoria, cor, valor, {tamanho: int(quantidade)}
                )


def _tabela_estoque(estoque: pd.DataFrame) -> None:
    if estoque.empty:
        st.info("Nenhum item cadastrado ainda. Use o formulário acima para começar.")
        return

    df_view = estoque.copy()
    df_view = df_view.sort_values(["categoria", "artigo", "tamanho"]).reset_index(drop=True)
    df_view["status"] = df_view["quantidade"].map(_status)
    df_view["atualizado_em"] = df_view["atualizado_em"].map(formatar_data_hora)
    df_view = df_view[
        [
            "id",
            "status",
            "artigo",
            "categoria",
            "tamanho",
            "cor",
            "valor_unitario",
            "quantidade",
            "atualizado_em",
        ]
    ]

    st.dataframe(
        df_view,
        hide_index=True,
        width="stretch",
        column_config={
            "id": st.column_config.TextColumn("Código", width="small"),
            "status": st.column_config.TextColumn("Status", width="small"),
            "artigo": st.column_config.TextColumn("Artigo"),
            "categoria": st.column_config.TextColumn("Categoria", width="small"),
            "tamanho": st.column_config.TextColumn("Tam.", width="small"),
            "cor": st.column_config.TextColumn("Cor", width="small"),
            "valor_unitario": st.column_config.NumberColumn(
                "Valor", format="R$ %.2f", width="small"
            ),
            "quantidade": st.column_config.NumberColumn("Qtd", format="%d", width="small"),
            "atualizado_em": st.column_config.TextColumn("Atualizado em", width="medium"),
        },
    )


def _consulta(estoque: pd.DataFrame) -> None:
    ui.secao("🔎 Consulta de estoque")
    if estoque.empty:
        st.info("Sem dados para consultar.")
        return

    f1, f2, f3 = st.columns([2, 1, 1])
    busca = f1.text_input(
        "Buscar por nome ou cor", placeholder="Ex.: camiseta rosa", key="inv_busca"
    )
    categorias = f2.multiselect("Categoria", CATEGORIAS, key="inv_filtro_categoria")
    tamanhos_disponiveis = sorted(
        estoque["tamanho"].map(normalizar_tamanho).unique().tolist(),
        key=lambda t: (len(t), t),
    )
    tamanhos = f3.multiselect(
        "Tamanho / numeração", tamanhos_disponiveis, key="inv_filtro_tamanho"
    )

    f4, f5, f6 = st.columns([1, 1, 1.4])
    apenas_esgotados = f4.checkbox("Somente esgotados", key="inv_f_esgotados")
    apenas_baixo = f5.checkbox("Somente estoque baixo (≤ 3)", key="inv_f_baixo")

    filtrado = filtrar_estoque(
        estoque,
        busca=busca,
        categorias=categorias,
        tamanhos=tamanhos,
        apenas_esgotados=apenas_esgotados,
        apenas_baixo=apenas_baixo,
    )

    with f6:
        st.write("")
        if not filtrado.empty:
            ui.botao_download_csv(
                filtrado,
                "estoque_filtrado.csv",
                "⬇️ Baixar consulta em CSV",
                "download_estoque_filtrado",
            )

    if filtrado.empty:
        st.warning("Nenhum item encontrado com os filtros atuais.")
        return

    _tabela_estoque(filtrado)
    st.caption(
        f"{len(filtrado)} linha(s) na grade · "
        f"{int(filtrado['quantidade'].sum())} peça(s) · "
        f"valor potencial {brl((filtrado['quantidade'] * filtrado['valor_unitario']).sum())}"
    )

    with st.expander("🛠️ Ajustar item existente (quantidade / preço)"):
        mapa = {
            f"{linha.id} · {linha.artigo} · {linha.cor} · {linha.tamanho}": linha.id
            for linha in estoque.itertuples()
        }
        escolha = st.selectbox("Item da grade", list(mapa.keys()), key="ajuste_item")
        id_item = mapa[escolha]
        atual = estoque[estoque["id"] == id_item].iloc[0]

        a1, a2, a3 = st.columns([1, 1, 1.2])
        nova_quantidade = a1.number_input(
            "Nova quantidade",
            min_value=0,
            step=1,
            value=int(atual["quantidade"]),
            key=f"ajuste_qtd_{id_item}",
        )
        novo_valor = a2.number_input(
            "Novo valor (R$)",
            min_value=0.01,
            step=1.0,
            format="%.2f",
            value=float(atual["valor_unitario"]),
            key=f"ajuste_valor_{id_item}",
        )
        with a3:
            st.write("")
            salvar = st.button("Salvar ajuste", key=f"ajuste_btn_{id_item}")

        if salvar:
            try:
                novo_estoque = ajustar_item(
                    estoque, id_item, int(nova_quantidade), float(novo_valor), agora_iso()
                )
            except ErroDeNegocio as erro:
                st.error(str(erro))
            else:
                ui.atualizar_dados(estoque=novo_estoque)
                ui.avisar(
                    "success",
                    f"Item {id_item} ajustado para {int(nova_quantidade)} un. "
                    f"a {brl(float(novo_valor))}.",
                )
                st.rerun()


def render_inventario() -> None:
    estoque = st.session_state["estoque"]
    resumo = resumo_estoque(estoque)

    ui.cabecalho(
        "Inventário com grade",
        "Cadastre artigos por tamanho/numeração, some quantidades sem duplicar "
        "e consulte o estoque com filtros por categoria, tamanho e status.",
        emoji="👕",
    )

    ui.linha_metricas(
        [
            {"rotulo": "Linhas na grade", "valor": resumo["artigos"]},
            {"rotulo": "Peças disponíveis", "valor": resumo["pecas"]},
            {
                "rotulo": "Valor potencial",
                "valor": brl(resumo["valor_potencial"]),
                "detalhe": "estoque × preço",
            },
            {
                "rotulo": "Esgotados",
                "valor": resumo["esgotados"],
                "detalhe": f"{resumo['baixo']} com estoque baixo",
                "destaque": resumo["esgotados"] > 0,
            },
        ]
    )

    _formulario_cadastro(estoque)
    st.divider()
    _consulta(estoque)

    ui.rodape()

# ==== telas/vendas.py ====


def _produtos_disponiveis(estoque: pd.DataFrame, carrinho: list[dict]) -> pd.DataFrame:
    """Estoque físico menos o que já está reservado no carrinho."""
    no_carrinho: dict[str, int] = {}
    for linha in carrinho:
        no_carrinho[linha["id_item"]] = no_carrinho.get(linha["id_item"], 0) + int(
            linha["quantidade"]
        )

    base = estoque.copy()
    base["reservado"] = base["id"].map(no_carrinho).fillna(0).astype(int)
    base["disponivel"] = base["quantidade"] - base["reservado"]
    return base[base["disponivel"] > 0]


def _montar_comanda(estoque: pd.DataFrame, carrinho: list[dict]) -> None:
    ui.secao("🛍️ Montar comanda")

    disponiveis = _produtos_disponiveis(estoque, carrinho)
    if disponiveis.empty:
        st.warning(
            "Não há itens disponíveis para venda. Cadastre estoque no módulo "
            "Inventário ou finalize a comanda atual."
        )
    else:
        f1, f2 = st.columns([1, 1.6])
        categorias = ["Todas"] + sorted(disponiveis["categoria"].unique().tolist())
        filtro_categoria = f1.selectbox("Categoria", categorias, key="venda_filtro_cat")
        busca = f2.text_input(
            "Buscar artigo ou cor", placeholder="Ex.: tênis rosa", key="venda_busca"
        )

        filtrado = disponiveis.copy()
        if filtro_categoria != "Todas":
            filtrado = filtrado[filtrado["categoria"] == filtro_categoria]
        if busca.strip():
            termo = normalizar_texto(busca)
            filtrado = filtrado[
                filtrado["artigo"].map(normalizar_texto).str.contains(termo, regex=False)
                | filtrado["cor"].map(normalizar_texto).str.contains(termo, regex=False)
            ]

        if filtrado.empty:
            st.info("Nenhum produto encontrado com esse filtro.")
        else:
            rotulos = {
                (
                    f"{linha.id} · {linha.artigo} · {linha.cor} · {linha.tamanho} — "
                    f"{brl(linha.valor_unitario)} ({linha.disponivel} disp.)"
                ): linha.id
                for linha in filtrado.itertuples()
            }
            escolha = st.selectbox(
                "Produto da grade", list(rotulos.keys()), key="venda_produto"
            )
            id_item = rotulos[escolha]
            selecionado = filtrado[filtrado["id"] == id_item].iloc[0]
            disponivel = int(selecionado["disponivel"])

            c1, c2, c3 = st.columns([1, 1, 1.4])
            quantidade = c1.number_input(
                "Quantidade",
                min_value=1,
                max_value=disponivel,
                value=1,
                step=1,
                key=f"venda_qtd_{id_item}",
            )
            with c2:
                st.write("")
                adicionar = st.button(
                    "Adicionar ao carrinho", type="primary", key="venda_btn_add"
                )
            c3.caption(
                f"Disponível: {disponivel} un. · Subtotal do item: "
                f"{brl(float(selecionado['valor_unitario']) * int(quantidade))}"
            )

            if adicionar:
                novo_carrinho, erro = adicionar_item_ao_carrinho(
                    carrinho, estoque, id_item, int(quantidade)
                )
                if erro:
                    st.error(erro)
                else:
                    st.session_state["carrinho"] = novo_carrinho
                    st.rerun()

    st.markdown("")
    itens = montar_itens_carrinho(carrinho, estoque)
    if not itens:
        st.info(
            "Comanda vazia. Selecione produtos acima e clique em "
            "**Adicionar ao carrinho**."
        )
        return

    tabela = pd.DataFrame(itens)
    tabela["subtotal"] = tabela["valor_unitario"] * tabela["quantidade"]
    tabela = tabela[
        ["artigo", "categoria", "tamanho", "cor", "quantidade", "valor_unitario", "subtotal"]
    ]
    st.dataframe(
        tabela,
        hide_index=True,
        width="stretch",
        column_config={
            "artigo": st.column_config.TextColumn("Artigo"),
            "categoria": st.column_config.TextColumn("Categoria", width="small"),
            "tamanho": st.column_config.TextColumn("Tam.", width="small"),
            "cor": st.column_config.TextColumn("Cor", width="small"),
            "quantidade": st.column_config.NumberColumn("Qtd", format="%d", width="small"),
            "valor_unitario": st.column_config.NumberColumn(
                "Unitário", format="R$ %.2f", width="small"
            ),
            "subtotal": st.column_config.NumberColumn(
                "Subtotal", format="R$ %.2f", width="small"
            ),
        },
    )

    opcoes_remover = {
        f"{item['id_item']} · {item['artigo']} · {item['cor']} · {item['tamanho']}": item[
            "id_item"
        ]
        for item in itens
    }
    r1, r2, r3 = st.columns([2.2, 1, 1])
    escolha_remover = r1.selectbox(
        "Remover item da comanda", list(opcoes_remover.keys()), key="venda_remover"
    )
    with r2:
        st.write("")
        remover = st.button("Remover item", key="venda_btn_remover")
    with r3:
        st.write("")
        limpar = st.button("Limpar comanda", key="venda_btn_limpar")

    if remover:
        st.session_state["carrinho"] = remover_item_do_carrinho(
            carrinho, opcoes_remover[escolha_remover]
        )
        st.rerun()
    if limpar:
        st.session_state["carrinho"] = []
        st.rerun()


def _resumo_venda(estoque: pd.DataFrame, carrinho: list[dict]) -> None:
    ui.secao("🧮 Resumo da comanda")
    itens = montar_itens_carrinho(carrinho, estoque)
    resumo = calcular_resumo(itens)

    percentual_txt = f"{resumo['percentual_desconto'] * 100:.0f}%"
    with st.container(border=True):
        c1, c2 = st.columns(2)
        c1.metric("Peças na venda", int(resumo["total_pecas"]))
        c2.metric("Subtotal bruto", brl(resumo["subtotal_bruto"]))
        c3, c4 = st.columns(2)
        c3.metric(f"Desconto ({percentual_txt})", f"- {brl(resumo['valor_desconto'])}")
        c4.metric("Total a pagar", brl(resumo["total_final"]))

    # Mensagem que orienta o vendedor sobre o próximo nível de desconto
    total_pecas = resumo["total_pecas"]
    if total_pecas == 0:
        st.caption("Adicione peças para ver o desconto progressivo.")
    elif total_pecas < 3:
        st.caption(f"Faltam {3 - total_pecas} peça(s) para ganhar 5% de desconto.")
    elif total_pecas < 5:
        st.caption(f"Faltam {5 - total_pecas} peça(s) para ganhar 15% de desconto.")
    else:
        st.caption("🎉 Desconto máximo de 15% aplicado a esta venda.")

    st.markdown("")
    finalizar = st.button(
        "✅ Finalizar venda",
        type="primary",
        width="stretch",
        disabled=not itens,
        key="venda_btn_finalizar",
    )
    if finalizar:
        try:
            novo_estoque, novas_vendas, venda = finalizar_venda(
                estoque, st.session_state["vendas"], carrinho, agora_iso()
            )
        except ErroDeNegocio as erro:
            st.error(str(erro))
        else:
            ui.atualizar_dados(estoque=novo_estoque, vendas=novas_vendas)
            st.session_state["carrinho"] = []
            st.session_state["ultima_venda"] = venda
            ui.avisar(
                "success",
                f"Venda {venda['id_venda']} finalizada com sucesso: "
                f"{venda['total_pecas']} peça(s), desconto de "
                f"{brl(venda['valor_desconto'])} e total de {brl(venda['total_final'])}. "
                "O estoque já foi atualizado.",
            )
            st.rerun()

    with st.expander("ℹ️ Como o desconto é calculado"):
        st.markdown(
            f"**{descricao_regra_desconto()}**\n\n"
            "1. Somamos as quantidades de **todos os itens** da comanda.\n"
            "2. O percentual é escolhido pela faixa atingida (5% ou 15%).\n"
            "3. O desconto incide sobre o **subtotal bruto** e o total final "
            "é arredondado com duas casas decimais.\n\n"
            "Finalizar a venda dá baixa automática no estoque e grava o "
            "registro em `vendas.csv`."
        )


def _recibo_ultima_venda() -> None:
    venda = st.session_state.get("ultima_venda")
    if not venda:
        return

    itens = []
    try:
        import json

        itens = json.loads(venda["itens"])
    except (TypeError, ValueError):
        pass

    with st.expander(
        f"🧾 Última venda finalizada — {venda['id_venda']} · {formatar_data_hora(venda['data_hora'])}"
    ):
        if itens:
            tabela = pd.DataFrame(itens)
            tabela["subtotal"] = tabela["valor_unitario"] * tabela["quantidade"]
            tabela = tabela[
                ["artigo", "tamanho", "cor", "quantidade", "valor_unitario", "subtotal"]
            ]
            tabela.columns = ["Artigo", "Tam.", "Cor", "Qtd", "Unitário", "Subtotal"]
            st.dataframe(
                tabela,
                hide_index=True,
                width="stretch",
                column_config={
                    "Unitário": st.column_config.NumberColumn(format="R$ %.2f"),
                    "Subtotal": st.column_config.NumberColumn(format="R$ %.2f"),
                },
            )

        st.markdown(
            f"**Peças:** {int(venda['total_pecas'])} · "
            f"**Subtotal:** {brl(venda['subtotal_bruto'])} · "
            f"**Desconto:** {venda['percentual_desconto'] * 100:.0f}% "
            f"({brl(venda['valor_desconto'])}) · "
            f"**Total:** {brl(venda['total_final'])}"
        )


def render_vendas() -> None:
    estoque = st.session_state["estoque"]
    carrinho = st.session_state.setdefault("carrinho", [])

    ui.cabecalho(
        "Terminal de vendas",
        "Monte a comanda com múltiplos itens. O desconto progressivo é aplicado "
        "automaticamente pela quantidade total de peças.",
        emoji="🛒",
    )

    st.caption(
        "💡 O desconto é aplicado automaticamente pela quantidade total de peças. "
        "Toque na bola ⚡ no canto inferior direito para ver a regra completa."
    )
    st.write("")

    esquerda, direita = st.columns([1.55, 1], gap="large")
    with esquerda:
        _montar_comanda(estoque, carrinho)
    with direita:
        _resumo_venda(estoque, st.session_state.get("carrinho", []))

    _recibo_ultima_venda()

    st.info(
        "ℹ️ O sistema bloqueia adicionar mais unidades do que o estoque disponível "
        "e revalida tudo ao finalizar a venda."
    )
    ui.rodape()

# ==== telas/trocas.py ====


def _itens_do_movimento(texto: str) -> list[dict]:
    try:
        itens = json.loads(texto)
        return itens if isinstance(itens, list) else []
    except (TypeError, ValueError):
        return []


def _detalhe_venda(venda, trocas: pd.DataFrame) -> None:
    itens = itens_da_venda(venda)
    devolvidos = devolucoes_por_item(trocas, str(venda["id_venda"]))

    linhas = []
    for item in itens:
        ja = devolvidos.get(str(item["id_item"]), 0)
        linhas.append(
            {
                "Artigo": item["artigo"],
                "Tam.": item["tamanho"],
                "Cor": item["cor"],
                "Qtd vendida": int(item["quantidade"]),
                "Já devolvida": ja,
                "Disponível": int(item["quantidade"]) - ja,
                "Unitário": float(item["valor_unitario"]),
            }
        )

    tabela = pd.DataFrame(linhas)
    st.dataframe(
        tabela,
        hide_index=True,
        width="stretch",
        column_config={
            "Unitário": st.column_config.NumberColumn(format="R$ %.2f"),
        },
    )
    st.caption(
        f"Venda {venda['id_venda']} · {formatar_data_hora(venda['data_hora'])} · "
        f"subtotal {brl(venda['subtotal_bruto'])} · desconto "
        f"{venda['percentual_desconto'] * 100:.0f}% · total {brl(venda['total_final'])}"
    )


def _historico(trocas: pd.DataFrame) -> None:
    ui.secao("🗃️ Histórico de trocas e devoluções")
    if trocas.empty:
        st.info("Nenhuma troca ou devolução registrada ainda.")
        return

    historico = trocas.sort_values("data_hora", ascending=False).reset_index(drop=True)

    linhas = []
    for _, movimento in historico.iterrows():
        devolvidos = _itens_do_movimento(movimento["itens_devolvidos"])
        novos = _itens_do_movimento(movimento["itens_novos"])
        pecas = sum(int(item.get("quantidade", 0)) for item in devolvidos)
        linhas.append(
            {
                "Movimento": movimento["id_movimento"],
                "Data/hora": formatar_data_hora(movimento["data_hora"]),
                "Venda": movimento["id_venda"],
                "Tipo": movimento["tipo"],
                "Peças devolvidas": pecas,
                "Item novo": novos[0]["artigo"] if novos else "—",
                "Diferença": float(movimento["diferenca_valor"]),
            }
        )

    tabela = pd.DataFrame(linhas)
    st.dataframe(
        tabela,
        hide_index=True,
        width="stretch",
        column_config={
            "Diferença": st.column_config.NumberColumn(format="R$ %.2f"),
        },
    )

    with st.expander("🔍 Ver detalhes dos movimentos"):
        for _, movimento in historico.head(15).iterrows():
            devolvidos = _itens_do_movimento(movimento["itens_devolvidos"])
            novos = _itens_do_movimento(movimento["itens_novos"])

            def _resumo(itens: list[dict]) -> str:
                return ", ".join(
                    f"{int(item.get('quantidade', 0))}x {item.get('artigo', '?')} "
                    f"({item.get('cor', '?')} • {item.get('tamanho', '?')})"
                    for item in itens
                )

            st.markdown(
                f"**{movimento['id_movimento']} · {movimento['tipo']}** — "
                f"venda {movimento['id_venda']} em "
                f"{formatar_data_hora(movimento['data_hora'])}  \n"
                f"↩️ Devolvido: {_resumo(devolvidos) or '—'}  \n"
                f"↪️ Novo: {_resumo(novos) or '—'}  \n"
                f"💰 Diferença: {brl(movimento['diferenca_valor'])}"
            )
            st.divider()


def render_trocas() -> None:
    estoque = st.session_state["estoque"]
    vendas = st.session_state["vendas"]
    trocas = st.session_state["trocas"]

    ui.cabecalho(
        "Trocas e devoluções",
        "Selecione uma venda anterior, devolva unidades ao estoque e, se quiser, "
        "troque por outro item da grade com validação de disponibilidade.",
        emoji="🔁",
    )

    total_devolvido = 0
    for _, movimento in trocas.iterrows():
        total_devolvido += sum(
            int(item.get("quantidade", 0))
            for item in _itens_do_movimento(movimento["itens_devolvidos"])
        )

    saldo = float(trocas["diferenca_valor"].sum()) if not trocas.empty else 0.0
    ui.linha_metricas(
        [
            {"rotulo": "Vendas disponíveis", "valor": len(vendas)},
            {"rotulo": "Movimentos registrados", "valor": len(trocas)},
            {"rotulo": "Peças devolvidas", "valor": total_devolvido},
            {
                "rotulo": "Saldo de diferenças",
                "valor": brl(saldo),
                "detalhe": "positivo = cliente paga",
            },
        ]
    )

    if vendas.empty:
        st.info(
            "Ainda não há vendas para trocar. Registre uma venda no terminal de vendas "
            "e volte para este módulo."
        )
        ui.botao_navegar(
            "Ir para o terminal de vendas",
            ui.PAGINA_VENDAS,
            type="primary",
        )
        ui.rodape()
        return

    ui.secao("1️⃣ Escolher a venda")
    ordenadas = vendas.sort_values("data_hora", ascending=False).reset_index(drop=True)
    mapa_vendas = {
        ui.resumo_valores_venda(linha): linha["id_venda"]
        for _, linha in ordenadas.iterrows()
    }
    escolha_venda = st.selectbox(
        "Venda anterior", list(mapa_vendas.keys()), key="troca_venda"
    )
    venda = ordenadas[ordenadas["id_venda"] == mapa_vendas[escolha_venda]].iloc[0]

    _detalhe_venda(venda, trocas)

    st.divider()
    ui.secao("2️⃣ Processar devolução ou troca")

    disponiveis_retorno = itens_para_retorno(venda, trocas)
    if not disponiveis_retorno:
        st.warning(
            "Todos os itens desta venda já foram devolvidos ou trocados. "
            "Escolha outra venda para continuar."
        )
        _historico(trocas)
        ui.rodape()
        return

    mapa_itens = {
        (
            f"{item['artigo']} · {item['cor']} · {item['tamanho']} — "
            f"vendida {item['quantidade']}, já devolvida {item['ja_devolvida']}, "
            f"disponível {item['disponivel']}"
        ): str(item["id_item"])
        for item in disponiveis_retorno
    }
    escolha_item = st.selectbox(
        "Item a devolver", list(mapa_itens.keys()), key="troca_item"
    )
    id_item = mapa_itens[escolha_item]
    item_venda = next(
        item for item in disponiveis_retorno if str(item["id_item"]) == id_item
    )

    c1, c2 = st.columns([1, 2])
    quantidade = c1.number_input(
        "Quantidade",
        min_value=1,
        max_value=int(item_venda["disponivel"]),
        value=1,
        step=1,
        key=f"troca_qtd_{venda['id_venda']}_{id_item}",
    )
    tipo = c2.radio(
        "O que deseja fazer?",
        TIPOS_MOVIMENTO,
        horizontal=True,
        key="troca_tipo",
    )

    id_novo: str | None = None
    if tipo == "Troca":
        candidatos = estoque[estoque["quantidade"] > 0].copy()
        candidatos = candidatos[candidatos["id"] != id_item]

        if candidatos.empty:
            st.warning(
                "Não há outro item com estoque disponível para realizar a troca. "
                "Use a opção Devolução ou cadastre estoque."
            )
        else:
            mapa_novos = {
                (
                    f"{linha.id} · {linha.artigo} · {linha.cor} · {linha.tamanho} — "
                    f"{brl(linha.valor_unitario)} ({int(linha.quantidade)} disp.)"
                ): str(linha.id)
                for linha in candidatos.itertuples()
            }
            escolha_novo = st.selectbox(
                "Item novo para a troca", list(mapa_novos.keys()), key="troca_item_novo"
            )
            id_novo = mapa_novos[escolha_novo]
            novo = estoque[estoque["id"] == id_novo].iloc[0]

            diferenca_prevista = (
                float(novo["valor_unitario"]) - float(item_venda["valor_unitario"])
            ) * int(quantidade)
            if diferenca_prevista > 0:
                st.warning(
                    f"O cliente deverá pagar {brl(diferenca_prevista)} de diferença."
                )
            elif diferenca_prevista < 0:
                st.info(
                    f"A loja deve devolver/creditar {brl(-diferenca_prevista)} ao cliente."
                )
            else:
                st.caption("Troca sem diferença de valor.")

    st.caption(
        "A troca movimenta o estoque na hora: o item devolvido volta e o item novo "
        "é baixado, com validação de disponibilidade."
    )

    if st.button("Processar movimento", type="primary", key="troca_btn_processar"):
        try:
            novo_estoque, novas_trocas, movimento = processar_movimento(
                estoque,
                trocas,
                venda,
                id_item,
                int(quantidade),
                tipo,
                id_novo,
                agora_iso(),
            )
        except ErroDeNegocio as erro:
            st.error(str(erro))
        else:
            ui.atualizar_dados(estoque=novo_estoque, trocas=novas_trocas)
            ui.avisar(
                "success",
                f"{movimento['tipo']} {movimento['id_movimento']} registrada com sucesso "
                f"para a venda {movimento['id_venda']}. O estoque foi atualizado.",
            )
            st.rerun()

    st.divider()
    _historico(trocas)
    ui.rodape()

# ==== telas/relatorios.py ====
def _status(quantidade: int) -> str:
    if quantidade <= 0:
        return "🔴 Esgotado"
    if quantidade <= 3:
        return "🟡 Baixo"
    return "🟢 OK"


def _tabela_estoque(estoque: pd.DataFrame) -> None:
    tabela = estoque.sort_values(["categoria", "artigo", "tamanho"]).copy()
    tabela["status"] = tabela["quantidade"].map(_status)
    tabela = tabela[
        ["id", "status", "artigo", "categoria", "tamanho", "cor", "valor_unitario", "quantidade"]
    ]
    st.dataframe(
        tabela,
        hide_index=True,
        width="stretch",
        column_config={
            "id": st.column_config.TextColumn("Código", width="small"),
            "status": st.column_config.TextColumn("Status", width="small"),
            "artigo": st.column_config.TextColumn("Artigo"),
            "categoria": st.column_config.TextColumn("Categoria", width="small"),
            "tamanho": st.column_config.TextColumn("Tam.", width="small"),
            "cor": st.column_config.TextColumn("Cor", width="small"),
            "valor_unitario": st.column_config.NumberColumn(
                "Valor", format="R$ %.2f", width="small"
            ),
            "quantidade": st.column_config.NumberColumn("Qtd", format="%d", width="small"),
        },
    )


def _tab_estoque(estoque: pd.DataFrame) -> None:
    resumo = resumo_estoque(estoque)
    ui.linha_metricas(
        [
            {"rotulo": "Linhas na grade", "valor": resumo["artigos"]},
            {"rotulo": "Peças", "valor": resumo["pecas"]},
            {"rotulo": "Valor potencial", "valor": brl(resumo["valor_potencial"])},
            {"rotulo": "Esgotados", "valor": resumo["esgotados"]},
        ]
    )

    f1, f2, f3 = st.columns([2, 1, 1])
    busca = f1.text_input("Buscar por nome ou cor", key="rel_busca")
    categorias = f2.multiselect("Categoria", CATEGORIAS, key="rel_categorias")
    tamanhos_disponiveis = sorted(
        estoque["tamanho"].map(normalizar_tamanho).unique().tolist(),
        key=lambda t: (len(t), t),
    )
    tamanhos = f3.multiselect("Tamanho / numeração", tamanhos_disponiveis, key="rel_tamanhos")

    filtrado = filtrar_estoque(estoque, busca, categorias, tamanhos)

    if filtrado.empty:
        st.warning("Nenhum item encontrado com os filtros atuais.")
        return

    grafico = (
        filtrado.groupby("categoria", as_index=False)["quantidade"]
        .sum()
        .sort_values("quantidade", ascending=False)
    )
    fig = px.bar(
        grafico,
        x="categoria",
        y="quantidade",
        text="quantidade",
        title="Peças por categoria",
        color_discrete_sequence=["#e75480"],
    )
    fig.update_layout(
        template="simple_white",
        height=320,
        margin=dict(l=10, r=10, t=50, b=10),
        xaxis_title="",
        yaxis_title="Peças",
    )
    st.plotly_chart(fig, width="stretch")

    _tabela_estoque(filtrado)
    st.caption(
        f"{len(filtrado)} linha(s) · {int(filtrado['quantidade'].sum())} peça(s) · "
        f"valor {brl((filtrado['quantidade'] * filtrado['valor_unitario']).sum())}"
    )
    ui.botao_download_csv(
        filtrado, "relatorio_estoque.csv", "⬇️ Baixar estoque filtrado", "download_rel_estoque"
    )


def _tab_esgotados(estoque: pd.DataFrame) -> None:
    esgotados = estoque[estoque["quantidade"] <= 0].reset_index(drop=True)
    if esgotados.empty:
        st.success("🎉 Nenhum artigo esgotado! Todo o catálogo possui unidades.")
        return

    st.warning(f"🔴 {len(esgotados)} linha(s) da grade estão com quantidade zero.")
    _tabela_estoque(esgotados)
    ui.botao_download_csv(
        esgotados, "artigos_esgotados.csv", "⬇️ Baixar lista de esgotados", "download_esgotados"
    )
    ui.botao_navegar(
        "Ir para o inventário e repor",
        ui.PAGINA_INVENTARIO,
        key="btn_ir_inventario",
    )


def _filtrar_periodo(vendas: pd.DataFrame, rotulo: str) -> pd.DataFrame:
    if vendas.empty or rotulo == "Todas as vendas":
        return vendas
    dias = 7 if "7" in rotulo else 30
    datas = pd.to_datetime(vendas["data_hora"], errors="coerce")
    limite = pd.Timestamp.now().normalize() - pd.Timedelta(days=dias)
    return vendas[datas >= limite]


def _tab_vendas(vendas: pd.DataFrame) -> None:
    if vendas.empty:
        st.info("Nenhuma venda registrada ainda.")
        return

    f1 = st.columns([1.2, 2])[0]
    periodo = f1.radio(
        "Período",
        ["Todas as vendas", "Últimos 7 dias", "Últimos 30 dias"],
        horizontal=False,
        key="rel_periodo",
    )
    filtradas = _filtrar_periodo(vendas, periodo)
    if filtradas.empty:
        st.warning("Nenhuma venda encontrada nesse período.")
        return

    receita = float(filtradas["total_final"].sum())
    bruto = float(filtradas["subtotal_bruto"].sum())
    descontos = float(filtradas["valor_desconto"].sum())
    pecas = int(filtradas["total_pecas"].sum())
    ticket = receita / len(filtradas)

    ui.linha_metricas(
        [
            {"rotulo": "Vendas", "valor": len(filtradas)},
            {"rotulo": "Receita bruta", "valor": brl(bruto)},
            {"rotulo": "Descontos", "valor": brl(descontos)},
            {"rotulo": "Receita líquida", "valor": brl(receita), "destaque": True},
            {"rotulo": "Ticket médio", "valor": brl(ticket), "detalhe": f"{pecas} peça(s)"},
        ]
    )

    diario = filtradas.copy()
    diario["data"] = pd.to_datetime(diario["data_hora"], errors="coerce").dt.date
    diario = diario.groupby("data", as_index=False)["total_final"].sum()
    fig = px.bar(
        diario,
        x="data",
        y="total_final",
        title="Receita líquida por dia",
        color_discrete_sequence=["#e75480"],
    )
    fig.update_layout(
        template="simple_white",
        height=300,
        margin=dict(l=10, r=10, t=50, b=10),
        xaxis_title="",
        yaxis_title="R$",
    )
    st.plotly_chart(fig, width="stretch")

    tabela = filtradas.sort_values("data_hora", ascending=False).copy()
    tabela["data_hora"] = tabela["data_hora"].map(formatar_data_hora)
    tabela = tabela[
        [
            "id_venda",
            "data_hora",
            "total_pecas",
            "subtotal_bruto",
            "percentual_desconto",
            "valor_desconto",
            "total_final",
        ]
    ]
    tabela["percentual_desconto"] = (tabela["percentual_desconto"] * 100).round(0).astype(int)
    st.dataframe(
        tabela,
        hide_index=True,
        width="stretch",
        column_config={
            "id_venda": st.column_config.TextColumn("Venda", width="small"),
            "data_hora": st.column_config.TextColumn("Data/hora"),
            "total_pecas": st.column_config.NumberColumn("Peças", width="small"),
            "subtotal_bruto": st.column_config.NumberColumn("Bruto", format="R$ %.2f"),
            "percentual_desconto": st.column_config.NumberColumn("Desc. %", format="%d%%"),
            "valor_desconto": st.column_config.NumberColumn("Desconto", format="R$ %.2f"),
            "total_final": st.column_config.NumberColumn("Total", format="R$ %.2f"),
        },
    )

    ui.botao_download_csv(
        filtradas, "relatorio_vendas.csv", "⬇️ Baixar vendas filtradas", "download_rel_vendas"
    )

    with st.expander("🔍 Detalhes de cada venda"):
        for _, venda in filtradas.sort_values("data_hora", ascending=False).iterrows():
            itens = itens_da_venda(venda)
            st.markdown(
                f"**{venda['id_venda']}** · {formatar_data_hora(venda['data_hora'])} · "
                f"{int(venda['total_pecas'])} peça(s) · desconto "
                f"{venda['percentual_desconto'] * 100:.0f}% "
                f"({brl(venda['valor_desconto'])}) · total {brl(venda['total_final'])}"
            )
            if itens:
                tabela_itens = pd.DataFrame(itens)[
                    ["artigo", "tamanho", "cor", "quantidade", "valor_unitario"]
                ]
                tabela_itens.columns = ["Artigo", "Tam.", "Cor", "Qtd", "Unitário"]
                st.dataframe(
                    tabela_itens,
                    hide_index=True,
                    width="stretch",
                    column_config={
                        "Unitário": st.column_config.NumberColumn(format="R$ %.2f")
                    },
                )
            st.divider()


def _tab_trocas(trocas: pd.DataFrame) -> None:
    if trocas.empty:
        st.info("Nenhuma troca ou devolução registrada ainda.")
        return

    def _itens(texto: str) -> list[dict]:
        try:
            itens = json.loads(texto)
            return itens if isinstance(itens, list) else []
        except (TypeError, ValueError):
            return []

    total_pecas = sum(
        int(item.get("quantidade", 0))
        for _, movimento in trocas.iterrows()
        for item in _itens(movimento["itens_devolvidos"])
    )
    saldo = float(trocas["diferenca_valor"].sum())

    ui.linha_metricas(
        [
            {"rotulo": "Movimentos", "valor": len(trocas)},
            {"rotulo": "Peças devolvidas", "valor": total_pecas},
            {
                "rotulo": "Saldo de diferenças",
                "valor": brl(saldo),
                "detalhe": "positivo = cliente paga",
            },
        ]
    )

    linhas = []
    for _, movimento in trocas.sort_values("data_hora", ascending=False).iterrows():
        devolvidos = _itens(movimento["itens_devolvidos"])
        novos = _itens(movimento["itens_novos"])
        linhas.append(
            {
                "Movimento": movimento["id_movimento"],
                "Data/hora": formatar_data_hora(movimento["data_hora"]),
                "Venda": movimento["id_venda"],
                "Tipo": movimento["tipo"],
                "Peças": sum(int(item.get("quantidade", 0)) for item in devolvidos),
                "Item novo": novos[0]["artigo"] if novos else "—",
                "Diferença": float(movimento["diferenca_valor"]),
            }
        )

    st.dataframe(
        pd.DataFrame(linhas),
        hide_index=True,
        width="stretch",
        column_config={
            "Diferença": st.column_config.NumberColumn(format="R$ %.2f"),
        },
    )
    ui.botao_download_csv(
        trocas, "relatorio_trocas.csv", "⬇️ Baixar movimentos", "download_rel_trocas"
    )


def render_relatorios() -> None:
    estoque = st.session_state["estoque"]
    vendas = st.session_state["vendas"]
    trocas = st.session_state["trocas"]

    ui.cabecalho(
        "Relatórios e filtros",
        "Consulte o estoque por categoria e tamanho, veja os artigos esgotados e "
        "acompanhe o histórico completo de vendas, trocas e devoluções.",
        emoji="📊",
    )

    aba_estoque, aba_esgotados, aba_vendas, aba_trocas = st.tabs(
        ["👕 Estoque", "🔴 Esgotados", "🧾 Vendas", "🔁 Trocas"]
    )

    with aba_estoque:
        _tab_estoque(estoque)
    with aba_esgotados:
        _tab_esgotados(estoque)
    with aba_vendas:
        _tab_vendas(vendas)
    with aba_trocas:
        _tab_trocas(trocas)

    ui.rodape()


# ==== app principal ====

PAGINA_INICIO = "Inicio"
PAGINA_INVENTARIO = "Inventario"
PAGINA_VENDAS = "Vendas"
PAGINA_TROCAS = "Trocas e Devolucoes"
PAGINA_RELATORIOS = "Relatorios"

PAGINAS = [PAGINA_INICIO, PAGINA_INVENTARIO, PAGINA_VENDAS, PAGINA_TROCAS, PAGINA_RELATORIOS]
DESCRICOES_PAGINAS = [
    "Visao geral da loja",
    "Cadastrar e consultar a grade",
    "Comanda com desconto automatico",
    "Devolucoes e trocas",
    "Filtros, esgotados e historicos",
]

# UI labels/icons as used in nav
_NAV_LABELS = {
    PAGINA_INICIO: "🏠 Início",
    PAGINA_INVENTARIO: "👕 Inventário",
    PAGINA_VENDAS: "🛒 Terminal de Vendas",
    PAGINA_TROCAS: "🔁 Trocas e Devoluções",
    PAGINA_RELATORIOS: "📊 Relatórios",
}
_NAV_DESC = {
    "🏠 Início": "Visão geral da loja",
    "👕 Inventário": "Cadastrar e consultar a grade",
    "🛒 Terminal de Vendas": "Comanda com desconto automático",
    "🔁 Trocas e Devoluções": "Devoluções e trocas",
    "📊 Relatórios": "Filtros, esgotados e históricos",
}
_LABEL_TO_PAGE = {v: k for k, v in _NAV_LABELS.items()}


def _definir_pagina(destino_label: str) -> None:
    st.session_state["pagina"] = destino_label


def botao_navegar(rotulo: str, destino: str, **kwargs):
    # destino is a page constant; map to label
    label = _NAV_LABELS.get(destino, destino)
    return st.button(rotulo, on_click=_definir_pagina, args=(label,), **kwargs)


def avisar(tipo: str, mensagem: str) -> None:
    st.session_state.setdefault("_avisos", []).append((tipo, mensagem))


def mostrar_avisos() -> None:
    for tipo, mensagem in st.session_state.pop("_avisos", []):
        getattr(st, tipo)(mensagem)


def atualizar_dados(estoque=None, vendas=None, trocas=None, salvar: bool = True) -> None:
    if estoque is not None:
        st.session_state["estoque"] = estoque
    if vendas is not None:
        st.session_state["vendas"] = vendas
    if trocas is not None:
        st.session_state["trocas"] = trocas
    if salvar:
        salvar_tudo(
            st.session_state["estoque"],
            st.session_state["vendas"],
            st.session_state["trocas"],
        )


def cabecalho(titulo: str, subtitulo: str, emoji: str = "🌸") -> None:
    st.title(f"{emoji} {titulo}")
    st.caption(subtitulo)


def secao(texto: str) -> None:
    st.subheader(texto)


def linha_metricas(itens: list[dict]) -> None:
    colunas = st.columns(len(itens), gap="medium")
    for coluna, item in zip(colunas, itens):
        with coluna:
            with st.container(border=True):
                st.caption(item["rotulo"])
                if item.get("destaque"):
                    st.markdown(f"## {item['valor']}")
                else:
                    st.markdown(f"### {item['valor']}")
                if item.get("detalhe"):
                    st.caption(str(item["detalhe"]))


def cartoes_categorias(estoque) -> None:
    colunas = st.columns(len(EMOJI_CATEGORIA), gap="medium")
    for coluna, (categoria, emoji) in zip(colunas, EMOJI_CATEGORIA.items()):
        sub = estoque[estoque["categoria"] == categoria]
        pecas = int(sub["quantidade"].sum()) if not sub.empty else 0
        linhas = len(sub)
        with coluna:
            with st.container(border=True):
                st.markdown(f"### {emoji} {categoria}")
                st.write(f"**{linhas}** item(ns) na grade")
                st.caption(f"{pecas} peça(s) no estoque")


def botao_download_csv(df, nome_arquivo: str, rotulo: str, chave: str) -> None:
    conteudo = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        rotulo,
        data=conteudo,
        file_name=nome_arquivo,
        mime="text/csv",
        key=chave,
    )


def rodape() -> None:
    st.divider()
    st.caption("Equipe 12 • Sistema de Loja de Roupas e Calçados • Python + Streamlit")


def bola_regras() -> None:
    with st.popover("⚡ Regras de desconto"):
        st.markdown("#### Regras rápidas")
        st.markdown(
            "- **1 a 2 peças:** sem desconto\n"
            "- **3 a 4 peças:** 5% de desconto\n"
            "- **5 peças ou mais:** 15% de desconto"
        )
        st.caption(
            "O desconto considera todas as peças da comanda e incide sobre o subtotal bruto. "
            "Ao finalizar, o estoque é baixado automaticamente."
        )
        st.divider()
        st.markdown(
            "**Atalhos úteis**\n"
            "- 👕 Repetir **artigo + cor + tamanho** soma na grade, sem duplicar.\n"
            "- 🔁 Devolução volta ao estoque; troca valida o item novo.\n"
            "- 📊 Relatórios permitem baixar os dados em CSV."
        )


def resumo_valores_venda(venda) -> str:
    return (
        f"{venda['id_venda']} • {formatar_data_hora(venda['data_hora'])} • "
        f"{int(venda['total_pecas'])} peça(s) • {brl(float(venda['total_final']))}"
    )


# make `ui` name point to this module so tela functions calling ui.xxx work
ui = sys.modules[__name__]


def _iniciar_dados() -> None:
    try:
        estoque, vendas_df, trocas_df = carregar_tudo()
    except Exception as exc:
        st.error(f"Não foi possível ler os CSVs ({exc}). Restaurando os dados de exemplo.")
        estoque, vendas_df, trocas_df = restaurar_exemplo()

    st.session_state["estoque"] = estoque
    st.session_state["vendas"] = vendas_df
    st.session_state["trocas"] = trocas_df
    st.session_state["carrinho"] = []
    st.session_state["dados_iniciados"] = True


def main() -> None:
    st.set_page_config(
        page_title="Equipe 12 | Loja de Roupas e Calçados",
        page_icon="🌸",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    if not st.session_state.get("dados_iniciados"):
        _iniciar_dados()

    with st.sidebar:
        st.markdown("## PINK FASHION")
        st.caption("Equipe 12 · Loja de Roupas e Calçados")
        st.divider()

        st.caption("NAVEGAÇÃO")
        pagina = st.radio(
            "Navegação",
            list(_NAV_LABELS.values()),
            captions=[_NAV_DESC[l] for l in _NAV_LABELS.values()],
            key="pagina",
            label_visibility="collapsed",
            width="stretch",
        )

        estoque_atual = st.session_state["estoque"]
        vendas_atuais = st.session_state["vendas"]
        carrinho_atual = st.session_state.get("carrinho", [])
        pecas_carrinho = sum(int(linha["quantidade"]) for linha in carrinho_atual)

        st.divider()
        c1, c2 = st.columns(2)
        c1.metric("Peças", int(estoque_atual["quantidade"].sum()))
        c2.metric("Vendas", len(vendas_atuais))
        c3, c4 = st.columns(2)
        c3.metric("Esgotados", int((estoque_atual["quantidade"] <= 0).sum()))
        c4.metric("Na comanda", pecas_carrinho)

        st.divider()
        st.caption("DADOS")

        if st.button("💾 Salvar agora", width="stretch", key="btn_salvar_agora"):
            salvar_tudo(
                st.session_state["estoque"],
                st.session_state["vendas"],
                st.session_state["trocas"],
            )
            avisar("success", "Dados gravados em estoque.csv, vendas.csv e trocas.csv.")
            st.rerun()

        if st.button("🔄 Recarregar dos CSVs", width="stretch", key="btn_recarregar"):
            try:
                est, ven, tro = carregar_tudo()
            except Exception as exc:
                avisar("error", f"Falha ao recarregar os CSVs: {exc}")
            else:
                st.session_state["estoque"] = est
                st.session_state["vendas"] = ven
                st.session_state["trocas"] = tro
                st.session_state["carrinho"] = []
                avisar("info", "Dados recarregados dos arquivos CSV. Comanda limpa.")
            st.rerun()

        with st.expander("♻️ Restaurar dados de exemplo"):
            confirmar = st.checkbox(
                "Substituir estoque, vendas e trocas pelos dados de exemplo",
                key="reset_confirmar",
            )
            if st.button(
                "Restaurar agora",
                disabled=not confirmar,
                width="stretch",
                key="btn_reset",
            ):
                est, ven, tro = restaurar_exemplo()
                st.session_state["estoque"] = est
                st.session_state["vendas"] = ven
                st.session_state["trocas"] = tro
                st.session_state["carrinho"] = []
                avisar("warning", "Dados de exemplo restaurados. Comanda limpa.")
                st.rerun()

        st.caption("Equipe 12 · Trabalho escolar · Python + Streamlit")

    mostrar_avisos()
    bola_regras()

    telas = {
        _NAV_LABELS[PAGINA_INICIO]: render_inicio,
        _NAV_LABELS[PAGINA_INVENTARIO]: render_inventario,
        _NAV_LABELS[PAGINA_VENDAS]: render_vendas,
        _NAV_LABELS[PAGINA_TROCAS]: render_trocas,
        _NAV_LABELS[PAGINA_RELATORIOS]: render_relatorios,
    }
    telas.get(pagina, render_inicio)()


def _running_in_streamlit() -> bool:
    """Detecta se o script já está sendo executado pelo Streamlit."""
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        if get_script_run_ctx() is not None:
            return True
    except Exception:
        pass
    # Fallback: runtime existente (ex.: execução via `streamlit run`).
    try:
        from streamlit.runtime import exists as _st_exists
        if _st_exists():
            return True
    except Exception:
        pass
    return os.environ.get("STREAMLIT_RUNTIME_RUNNING") == "1"


def _run() -> None:
    # Permite rodar com: python app.py (além de: streamlit run app.py / python run.py)
    if _running_in_streamlit():
        main()
        return

    # Execução direta (`python app.py`): delega para o Streamlit em um subprocesso.
    try:
        import streamlit  # noqa: F401
    except Exception:
        print(
            "Streamlit não encontrado. Instale as dependências com:\n"
            "  pip install -r requirements.txt\n"
            "Depois rode: python run.py",
            file=sys.stderr,
        )
        raise SystemExit(1)

    cmd = [sys.executable, "-m", "streamlit", "run", str(Path(__file__).resolve()), *sys.argv[1:]]
    raise SystemExit(subprocess.call(cmd, cwd=str(RAIZ)))


if __name__ == "__main__":
    _run()
