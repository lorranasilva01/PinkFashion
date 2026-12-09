"""Componentes de interface reutilizáveis (Streamlit) e navegação."""

from __future__ import annotations

import streamlit as st

from core import storage
from core.schema import EMOJI_CATEGORIA
from core.utils import brl

PAGINA_INICIO = "🏠 Início"
PAGINA_INVENTARIO = "👕 Inventário"
PAGINA_VENDAS = "🛒 Terminal de Vendas"
PAGINA_TROCAS = "🔁 Trocas e Devoluções"
PAGINA_RELATORIOS = "📊 Relatórios"

PAGINAS = [
    PAGINA_INICIO,
    PAGINA_INVENTARIO,
    PAGINA_VENDAS,
    PAGINA_TROCAS,
    PAGINA_RELATORIOS,
]

# Descrição curta exibida abaixo de cada item do menu (deixa a navegação óbvia)
DESCRICOES_PAGINAS = [
    "Visão geral da loja",
    "Cadastrar e consultar a grade",
    "Comanda com desconto automático",
    "Devoluções e trocas",
    "Filtros, esgotados e históricos",
]


def _definir_pagina(destino: str) -> None:
    """Callback executado ANTES do rerun (pode alterar o radio com segurança)."""
    st.session_state["pagina"] = destino


def botao_navegar(rotulo: str, destino: str, **kwargs):
    """Botão que troca a página atual da barra lateral."""
    return st.button(rotulo, on_click=_definir_pagina, args=(destino,), **kwargs)


def avisar(tipo: str, mensagem: str) -> None:
    """Guarda uma mensagem para ser exibida após o próximo rerun."""
    st.session_state.setdefault("_avisos", []).append((tipo, mensagem))


def mostrar_avisos() -> None:
    """Exibe e limpa as mensagens pendentes (success/warning/error/info)."""
    for tipo, mensagem in st.session_state.pop("_avisos", []):
        getattr(st, tipo)(mensagem)


def atualizar_dados(estoque=None, vendas=None, trocas=None, salvar: bool = True) -> None:
    """Atualiza o session_state e persiste os CSVs automaticamente."""
    if estoque is not None:
        st.session_state["estoque"] = estoque
    if vendas is not None:
        st.session_state["vendas"] = vendas
    if trocas is not None:
        st.session_state["trocas"] = trocas

    if salvar:
        storage.salvar_tudo(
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
    """Desenha indicadores com componentes nativos do Streamlit.

    Cada item aceita: rotulo, valor, detalhe (opcional) e destaque (opcional).
    """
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
    """Cartões por categoria com quantidade de linhas e de peças."""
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
    """Botão de download padronizado (UTF-8 com BOM para abrir no Excel)."""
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
    st.caption("Equipe 12 · Sistema de Loja de Roupas e Calçados · Python + Streamlit")


def bola_regras() -> None:
    """Regras de desconto em popover nativo (visível em todas as páginas)."""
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
    """Texto curto usado em seletores de venda."""
    from core.utils import formatar_data_hora

    return (
        f"{venda['id_venda']} · {formatar_data_hora(venda['data_hora'])} · "
        f"{int(venda['total_pecas'])} peça(s) · {brl(float(venda['total_final']))}"
    )
