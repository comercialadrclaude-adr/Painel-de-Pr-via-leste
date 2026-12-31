# -*- coding: utf-8 -*-
"""A leitura rápida (excel_rapido) dá o mesmo resultado da leitura pelo openpyxl."""
import datetime as dt

import openpyxl
import pandas as pd
import pytest

from faturamento import excel_rapido


@pytest.fixture
def planilha(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Dados"
    ws.append(["Título & cia"])
    ws.append([])
    ws.append(["Recurso", "Extra", "Matrícula", "Data"])
    for i in range(200):
        ws.append([f"EQ <{i}>", None if i % 3 else i / 7, 109900000 + i, dt.datetime(2026, 1 + i % 12, 1 + i % 28, i % 24)])
        ws.cell(ws.max_row, 4).number_format = "dd/mm/yyyy"
    wb.create_sheet("Outra")["A1"] = 1
    caminho = str(tmp_path / "x.xlsx")
    wb.save(caminho)
    return caminho


def iguais(a, b):
    return list(a.columns) == list(b.columns) and a.shape == b.shape and a.astype(object).where(a.notna(), None).values.tolist() == b.astype(object).where(b.notna(), None).values.tolist()


@pytest.mark.parametrize("opcoes", [dict(header=None, dtype=str, nrows=5), dict(header=2, dtype=str), dict(header=2, nrows=4, sheet_name="Dados"), dict(header=2)])
def test_mesmo_resultado_do_openpyxl(planilha, opcoes):
    rapido = excel_rapido.le(planilha, **opcoes)
    if rapido is None:                                       # sem o python-calamine neste ambiente: a leitura segue pelo openpyxl
        pytest.skip("python-calamine não instalado")
    assert iguais(rapido, pd.read_excel(planilha, engine="openpyxl", **opcoes))


def test_abas_e_colunas_em_partes(planilha):
    assert excel_rapido.nomes_das_abas(planilha) == ["Dados", "Outra"]
    acha = lambda l: [l.index(c) for c in ("Matrícula", "Recurso", "Data")] if "Matrícula" in l else None  # noqa: E731
    linhas = excel_rapido.tres_ou_mais_colunas(planilha, "Dados", acha)
    df = pd.read_excel(planilha, engine="openpyxl", header=2)
    assert linhas == [[m, r, d.to_pydatetime()] for m, r, d in zip(df["Matrícula"], df["Recurso"], df["Data"])]


def test_escape_do_excel_fica_com_o_openpyxl(tmp_path):
    wb = openpyxl.Workbook()
    wb.active["A1"] = "a_x005F_x000D_b"
    caminho = str(tmp_path / "e.xlsx")
    wb.save(caminho)
    assert excel_rapido.livro(caminho) is None
