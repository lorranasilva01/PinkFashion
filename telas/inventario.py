"""Inventário: cadastro com grade, consulta filtrada e ajustes manuais."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import ui
from core.inventory import (
    adicionar_ou_somar,
    ajustar_item,
    filtrar_estoque,
    resumo_estoque,
)
from core.schema import CATEGORIAS, TAMANHOS_POR_CATEGORIA
from core.utils import (
    ErroDeNegocio,
    agora_iso,
    brl,
    formatar_data_hora,
    normalizar_tamanho,
    tamanho_legivel,
)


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


def render() -> None:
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
