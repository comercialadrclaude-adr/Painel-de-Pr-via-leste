# -*- coding: utf-8 -*-
"""Painel da Leste com uma fatura da Interior na pasta: os grupos de outra superintendência saem da análise (com aviso).
Antes, o mês atual e o último grupo faturado vinham desses grupos, a Leste inteira ficava de fora e o mês anterior vazio
derrubava os cards de Situação de lançamento (KeyError '__sup')."""
import pandas as pd
import pytest

from dados_sinteticos import gera_pasta
from faturamento import Sessao
from faturamento.config import REGRAS


@pytest.fixture
def leste_com_interior(tmp_path):
    antes = REGRAS.get("sup_do_painel")
    REGRAS["sup_do_painel"] = "LESTE"
    d = tmp_path / "dados"
    gera_pasta(str(d), n_ligacoes=120, n_grupos=4)
    f = pd.read_excel(d / "Fatura.xlsx", dtype=str)
    interior = f["Grupo"].astype(int) <= 2
    f["Nome da Localidade"] = interior.map({True: "Aperibe", False: "Marica"})
    set_ = f["Referencia de Leitura"].str.endswith("09/2026")
    # Interior só no mês novo (09) e Leste só no anterior (08): a fatura da Interior de 09 foi parar na pasta da Leste
    f = f[(interior & set_) | (~interior & ~set_)]
    f.to_excel(d / "Fatura.xlsx", index=False)
    s = Sessao(str(d), progresso=lambda pct, desc: None)
    s.preparar()
    s.continuar()
    yield s
    REGRAS["sup_do_painel"] = antes


def test_grupos_da_interior_saem_e_a_leste_fica(leste_com_interior):
    ctx = leste_com_interior.ctx
    assert ctx.fora_do_painel["grupos"] == ["01", "02"] and ctx.fora_do_painel["sups"] == ["INTERIOR"]
    assert set(ctx.base_final["Grupo"].astype(int)) == {3, 4}
    assert ctx.ref_atual == "08/2026"                                  # o mês da Leste, não o da fatura da Interior
    assert any("outra superintendência" in a for a in ctx.avisos_dre)


def test_mes_anterior_vazio_nao_derruba_os_cards():
    from types import SimpleNamespace
    from faturamento.dre import prepara
    from faturamento.situacao_lancamento import gera_cards_situacao_html
    cols = ["N. Ligação", "Grupo", "Rubrica", "Situacao Lancamento", "Referencia de Leitura", "Nome da Localidade", "Valor (R$)",
            "Consumo Faturado", "Economias_Totais", "Categoria", "Nome Cliente"]
    at = pd.DataFrame([["1", "3", "VALOR DE AGUA", "01-X", "09/2026", "Marica", 10.0, 15.0, 1, "RESIDENCIAL", "A"]], columns=cols)
    ctx = SimpleNamespace(base_final=at, df_atual=at, df_anterior=at.iloc[0:0], cancelamento=None, avulso=None,
                          orcado={}, ref_atual="09/2026", ref_anterior="08/2026", mes_atual="Setembro/2026",
                          mes_anterior="Agosto/2026", resultados={}, grupo_localidade={})
    try:
        prepara(ctx)
    except Exception:
        pass                                                           # só importa a marca das tabelas, feita no começo
    assert "__sup" in ctx.df_anterior.columns
    gera_cards_situacao_html(ctx)
