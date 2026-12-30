# -*- coding: utf-8 -*-
"""A pasta vem da Central de links: nada de escolher pasta no painel, e os nomes do armazenamento combinado não mudam."""
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _le(nome):
    return open(os.path.join(RAIZ, nome), encoding="utf-8").read()


def test_painel_usa_a_pasta_da_central():
    site, comum = _le("index.html"), _le("pasta-do-painel.js")
    for x in ("showDirectoryPicker(", "webkitdirectory", 'id="btnPasta"'):
        assert x not in site, x
    assert 'BANCO = "aguas_central_pasta", LOJA = "pasta", CHAVE = "raiz"' in comum and "open(BANCO, 1)" in comum
    assert 'const PAINEL = "previa_leste";' in site and "painel: PAINEL" in site and 'id="btnAtualizar"' in site


def test_nao_grava_na_pasta_raiz():
    site = _le("index.html")
    assert "pastaHandle = propria ? pasta : null" in site            # sem a subpasta do painel, nada é gravado
    assert "pastaLeitura.getFileHandle" not in site


def test_data_dos_arquivos_embaixo_do_titulo():
    assert 'PastaDoPainel.mostraData(PAINEL, $("titulo"), datasLidas)' in _le("index.html")
