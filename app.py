"""Ponto de entrada da aplicação — Equipe 12.

Execute com:
    streamlit run app.py
"""

import streamlit as st

# set_page_config precisa ser o primeiro comando Streamlit da aplicação.
st.set_page_config(
    page_title="Equipe 12 | Loja de Roupas e Calçados",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)

from core import storage, ui  # noqa: E402  (import após set_page_config)
from telas import inicio, inventario, relatorios, trocas, vendas  # noqa: E402


# ---------------------------------------------------------------------------
# Inicialização do estado (session_state + CSVs)
# ---------------------------------------------------------------------------
def _iniciar_dados() -> None:
    try:
        estoque, vendas_df, trocas_df = storage.carregar_tudo()
    except Exception as exc:  # CSV corrompido/inacessível: recupera com exemplos
        st.error(f"Não foi possível ler os CSVs ({exc}). Restaurando os dados de exemplo.")
        estoque, vendas_df, trocas_df = storage.restaurar_exemplo()

    st.session_state["estoque"] = estoque
    st.session_state["vendas"] = vendas_df
    st.session_state["trocas"] = trocas_df
    st.session_state["carrinho"] = []
    st.session_state["dados_iniciados"] = True


if not st.session_state.get("dados_iniciados"):
    _iniciar_dados()


# ---------------------------------------------------------------------------
# Barra lateral: marca, navegação e ferramentas de dados
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## PINK FASHION")
    st.caption("Equipe 12 · Loja de Roupas e Calçados")
    st.divider()

    st.caption("NAVEGAÇÃO")
    pagina = st.radio(
        "Navegação",
        ui.PAGINAS,
        captions=ui.DESCRICOES_PAGINAS,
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
        storage.salvar_tudo(
            st.session_state["estoque"],
            st.session_state["vendas"],
            st.session_state["trocas"],
        )
        ui.avisar(
            "success",
            "Dados gravados em estoque.csv, vendas.csv e trocas.csv.",
        )
        st.rerun()

    if st.button("🔄 Recarregar dos CSVs", width="stretch", key="btn_recarregar"):
        try:
            est, ven, tro = storage.carregar_tudo()
        except Exception as exc:
            ui.avisar("error", f"Falha ao recarregar os CSVs: {exc}")
        else:
            st.session_state["estoque"] = est
            st.session_state["vendas"] = ven
            st.session_state["trocas"] = tro
            st.session_state["carrinho"] = []
            ui.avisar("info", "Dados recarregados dos arquivos CSV. Comanda limpa.")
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
            est, ven, tro = storage.restaurar_exemplo()
            st.session_state["estoque"] = est
            st.session_state["vendas"] = ven
            st.session_state["trocas"] = tro
            st.session_state["carrinho"] = []
            ui.avisar("warning", "Dados de exemplo restaurados. Comanda limpa.")
            st.rerun()

    st.caption("Equipe 12 · Trabalho escolar · Python + Streamlit")


# ---------------------------------------------------------------------------
# Roteamento das telas
# ---------------------------------------------------------------------------
ui.mostrar_avisos()

# Regras de desconto acessíveis em todas as páginas (popover nativo).
ui.bola_regras()

TELAS = {
    ui.PAGINA_INICIO: inicio.render,
    ui.PAGINA_INVENTARIO: inventario.render,
    ui.PAGINA_VENDAS: vendas.render,
    ui.PAGINA_TROCAS: trocas.render,
    ui.PAGINA_RELATORIOS: relatorios.render,
}

TELAS.get(pagina, inicio.render)()
