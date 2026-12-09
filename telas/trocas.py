"""Trocas e devoluções: retorno ao estoque, troca com validação e histórico."""

from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from core import ui
from core.exchanges import (
    TIPOS_MOVIMENTO,
    devolucoes_por_item,
    itens_para_retorno,
    processar_movimento,
)
from core.sales import itens_da_venda
from core.utils import (
    ErroDeNegocio,
    agora_iso,
    brl,
    formatar_data_hora,
)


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
                    f"{int(item.get('quantidade', 0))}× {item.get('artigo', '?')} "
                    f"({item.get('cor', '?')} · {item.get('tamanho', '?')})"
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


def render() -> None:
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
