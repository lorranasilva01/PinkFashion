"""Tela inicial: visão geral da loja e atalhos para a demonstração."""

from __future__ import annotations

import streamlit as st

from core import ui
from core.utils import brl, formatar_data_hora


def _hero() -> None:
    st.title("Pink Fashion")
    st.subheader("Seu estilo. Suas regras. Seu pink.")
    st.write(
        "Sistema completo de vendas, grade de estoque e trocas para a loja Pink Fashion. "
        "Roupas e calçados sem rótulos, com atitude — e com controle total do negócio."
    )
    st.caption("Nova coleção · Equipe 12  |  Feminino · Masculino · Unissex · Calçados · Acessórios")
    st.info("**SEM GÊNERO · COM ATITUDE · MODA SEM RÓTULOS · ESTILO PARA TODOS · PINK É ATITUDE**")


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


def render() -> None:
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
