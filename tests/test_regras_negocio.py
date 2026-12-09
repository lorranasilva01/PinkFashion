"""Testes das regras de negócio (desconto, estoque, venda e troca).

Execute com:
    .\\.venv\\Scripts\\python.exe -m pytest -q
"""

from __future__ import annotations

import pandas as pd
import pytest

from core.exchanges import devolucoes_por_item, processar_movimento
from core.inventory import adicionar_ou_somar, filtrar_estoque
from core.sales import calcular_resumo, finalizar_venda, percentual_desconto
from core.schema import COLUNAS_ESTOQUE, COLUNAS_TROCAS, COLUNAS_VENDAS, df_vazio
from core.utils import ErroDeNegocio


@pytest.fixture
def estoque() -> pd.DataFrame:
    linhas = [
        {
            "id": "E0001",
            "artigo": "Camiseta Oversized",
            "categoria": "Roupas",
            "tamanho": "P",
            "cor": "Rosa",
            "valor_unitario": 100.0,
            "quantidade": 10,
            "atualizado_em": "2026-01-01 10:00:00",
        },
        {
            "id": "E0002",
            "artigo": "Camiseta Oversized",
            "categoria": "Roupas",
            "tamanho": "M",
            "cor": "Rosa",
            "valor_unitario": 120.0,
            "quantidade": 5,
            "atualizado_em": "2026-01-01 10:00:00",
        },
        {
            "id": "E0003",
            "artigo": "Tênis Chunky",
            "categoria": "Calçados",
            "tamanho": "38",
            "cor": "Branco",
            "valor_unitario": 300.0,
            "quantidade": 0,
            "atualizado_em": "2026-01-01 10:00:00",
        },
    ]
    return pd.DataFrame(linhas, columns=COLUNAS_ESTOQUE)


@pytest.fixture
def vendas_vazias() -> pd.DataFrame:
    return df_vazio(COLUNAS_VENDAS)


@pytest.fixture
def trocas_vazias() -> pd.DataFrame:
    return df_vazio(COLUNAS_TROCAS)


# ---------------------------------------------------------------------------
# Desconto progressivo
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("pecas", "esperado"),
    [(0, 0.0), (1, 0.0), (2, 0.0), (3, 0.05), (4, 0.05), (5, 0.15), (8, 0.15)],
)
def test_percentual_desconto_por_faixa(pecas: int, esperado: float) -> None:
    assert percentual_desconto(pecas) == esperado


def test_calcular_resumo_aplica_15_por_cento() -> None:
    itens = [
        {"valor_unitario": 100.0, "quantidade": 2},
        {"valor_unitario": 50.0, "quantidade": 3},
    ]
    resumo = calcular_resumo(itens)
    assert resumo["total_pecas"] == 5
    assert resumo["subtotal_bruto"] == 350.0
    assert resumo["percentual_desconto"] == 0.15
    assert resumo["valor_desconto"] == 52.5
    assert resumo["total_final"] == 297.5


def test_calcular_resumo_tres_pecas_aplica_5_por_cento() -> None:
    itens = [{"valor_unitario": 99.9, "quantidade": 3}]
    resumo = calcular_resumo(itens)
    assert resumo["subtotal_bruto"] == 299.7
    assert resumo["valor_desconto"] == 14.99
    assert resumo["total_final"] == 284.71


# ---------------------------------------------------------------------------
# Inventário
# ---------------------------------------------------------------------------
def test_adicionar_novo_item_cria_linha(estoque: pd.DataFrame) -> None:
    novo, resultado = adicionar_ou_somar(
        estoque, "Boné Aba Reta", "Acessórios", "Único", "Preto", 59.9, 4, "agora"
    )
    assert resultado["status"] == "criado"
    assert len(novo) == len(estoque) + 1
    assert novo.iloc[-1]["id"] == "E0004"


def test_adicionar_mesmo_item_soma_sem_duplicar(estoque: pd.DataFrame) -> None:
    before = len(estoque)
    novo, resultado = adicionar_ou_somar(
        estoque, "camiseta oversized", "Roupas", "p", "ROSA", 999.0, 3, "agora"
    )
    assert resultado["status"] == "somado"
    assert resultado["id"] == "E0001"
    assert len(novo) == before
    linha = novo[novo["id"] == "E0001"].iloc[0]
    assert linha["quantidade"] == 13
    # Preço existente é mantido, evitando alteração acidental.
    assert linha["valor_unitario"] == 100.0


def test_adicionar_item_com_nome_vazio_falha(estoque: pd.DataFrame) -> None:
    with pytest.raises(ErroDeNegocio):
        adicionar_ou_somar(estoque, "   ", "Roupas", "P", "Rosa", 10.0, 1, "agora")


def test_filtrar_estoque_por_busca_categoria_e_esgotados(estoque: pd.DataFrame) -> None:
    assert len(filtrar_estoque(estoque)) == 3
    assert len(filtrar_estoque(estoque, busca="camiseta")) == 2
    assert len(filtrar_estoque(estoque, categorias=["Calçados"])) == 1
    assert len(filtrar_estoque(estoque, apenas_esgotados=True)) == 1
    assert len(filtrar_estoque(estoque, busca="rosa", apenas_baixo=True)) == 0


# ---------------------------------------------------------------------------
# Venda
# ---------------------------------------------------------------------------
def test_finalizar_venda_da_baixa_e_registra(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame
) -> None:
    carrinho = [
        {"id_item": "E0001", "quantidade": 2},
        {"id_item": "E0002", "quantidade": 3},
    ]
    novo_estoque, novas_vendas, venda = finalizar_venda(
        estoque, vendas_vazias, carrinho, "2026-01-02 10:00:00"
    )

    assert novo_estoque.loc[novo_estoque["id"] == "E0001", "quantidade"].iloc[0] == 8
    assert novo_estoque.loc[novo_estoque["id"] == "E0002", "quantidade"].iloc[0] == 2
    assert len(novas_vendas) == 1
    assert venda["id_venda"] == "V0001"
    assert venda["total_pecas"] == 5
    assert venda["percentual_desconto"] == 0.15
    # 2 x 100 + 3 x 120 = 560 bruto; 15% = 84; total = 476
    assert venda["total_final"] == pytest.approx(476.0)


def test_finalizar_venda_bloqueia_estoque_insuficiente(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame
) -> None:
    carrinho = [{"id_item": "E0001", "quantidade": 11}]
    with pytest.raises(ErroDeNegocio):
        finalizar_venda(estoque, vendas_vazias, carrinho, "agora")
    # Nada é alterado quando há erro
    assert estoque.loc[estoque["id"] == "E0001", "quantidade"].iloc[0] == 10


def test_finalizar_venda_bloqueia_item_esgotado(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame
) -> None:
    carrinho = [{"id_item": "E0003", "quantidade": 1}]
    with pytest.raises(ErroDeNegocio):
        finalizar_venda(estoque, vendas_vazias, carrinho, "agora")


# ---------------------------------------------------------------------------
# Trocas e devoluções
# ---------------------------------------------------------------------------
def _venda_de_duas_pecas(estoque, vendas_vazias):
    carrinho = [{"id_item": "E0001", "quantidade": 2}]
    _, vendas, venda = finalizar_venda(
        estoque, vendas_vazias, carrinho, "2026-01-02 10:00:00"
    )
    return venda, vendas


def test_devolucao_volta_ao_estoque(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame, trocas_vazias: pd.DataFrame
) -> None:
    venda, _ = _venda_de_duas_pecas(estoque, vendas_vazias)
    estoque_pos_venda = estoque.copy()
    estoque_pos_venda.loc[estoque_pos_venda["id"] == "E0001", "quantidade"] = 8

    novo_estoque, novas_trocas, movimento = processar_movimento(
        estoque_pos_venda,
        trocas_vazias,
        venda,
        "E0001",
        1,
        "Devolução",
        None,
        "2026-01-03 10:00:00",
    )

    assert movimento["tipo"] == "Devolução"
    assert movimento["diferenca_valor"] == pytest.approx(-100.0)
    assert novo_estoque.loc[novo_estoque["id"] == "E0001", "quantidade"].iloc[0] == 9
    assert len(novas_trocas) == 1
    assert devolucoes_por_item(novas_trocas, "V0001") == {"E0001": 1}


def test_nao_permite_devolver_mais_do_que_vendeu(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame, trocas_vazias: pd.DataFrame
) -> None:
    venda, _ = _venda_de_duas_pecas(estoque, vendas_vazias)
    with pytest.raises(ErroDeNegocio):
        processar_movimento(
            estoque, trocas_vazias, venda, "E0001", 3, "Devolução", None, "agora"
        )


def test_troca_atualiza_estoque_dos_dois_itens_e_diferenca(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame, trocas_vazias: pd.DataFrame
) -> None:
    venda, _ = _venda_de_duas_pecas(estoque, vendas_vazias)
    estoque_pos_venda = estoque.copy()
    estoque_pos_venda.loc[estoque_pos_venda["id"] == "E0001", "quantidade"] = 8

    novo_estoque, novas_trocas, movimento = processar_movimento(
        estoque_pos_venda,
        trocas_vazias,
        venda,
        "E0001",
        1,
        "Troca",
        "E0002",
        "2026-01-03 10:00:00",
    )

    assert novo_estoque.loc[novo_estoque["id"] == "E0001", "quantidade"].iloc[0] == 9
    assert novo_estoque.loc[novo_estoque["id"] == "E0002", "quantidade"].iloc[0] == 4
    assert movimento["diferenca_valor"] == pytest.approx(20.0)
    assert len(novas_trocas) == 1


def test_troca_bloqueia_item_novo_sem_estoque(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame, trocas_vazias: pd.DataFrame
) -> None:
    venda, _ = _venda_de_duas_pecas(estoque, vendas_vazias)
    with pytest.raises(ErroDeNegocio):
        processar_movimento(
            estoque, trocas_vazias, venda, "E0001", 2, "Troca", "E0003", "agora"
        )


def test_troca_exige_item_diferente(
    estoque: pd.DataFrame, vendas_vazias: pd.DataFrame, trocas_vazias: pd.DataFrame
) -> None:
    venda, _ = _venda_de_duas_pecas(estoque, vendas_vazias)
    with pytest.raises(ErroDeNegocio):
        processar_movimento(
            estoque, trocas_vazias, venda, "E0001", 1, "Troca", "E0001", "agora"
        )
