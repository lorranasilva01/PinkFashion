"""Terminal de vendas: comanda com múltiplos itens e desconto progressivo."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import ui
from core.sales import (
    adicionar_item_ao_carrinho,
    calcular_resumo,
    descricao_regra_desconto,
    finalizar_venda,
    montar_itens_carrinho,
    remover_item_do_carrinho,
)
from core.utils import (
    ErroDeNegocio,
    agora_iso,
    brl,
    formatar_data_hora,
    normalizar_texto,
)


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


def render() -> None:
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
