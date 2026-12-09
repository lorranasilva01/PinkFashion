"""Relatórios: consulta de estoque, esgotados, vendas e movimentos."""

from __future__ import annotations

import json

import pandas as pd
import plotly.express as px
import streamlit as st

from core import ui
from core.inventory import filtrar_estoque, resumo_estoque
from core.sales import itens_da_venda
from core.schema import CATEGORIAS
from core.utils import brl, formatar_data_hora, normalizar_tamanho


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


def render() -> None:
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
