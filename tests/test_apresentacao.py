"""Testes de geração e validação rigorosa da apresentação de defesa."""
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import pytest
from lusoenergia.apresentacao import (gerar_apresentacao, verificar_linguagem_rigorosa)
from lusoenergia.config import raiz_do_repo


def test_verificar_linguagem_rigorosa_recusa_termos_proibidos():
    """Garante que termos proibidos disparam erro antes de gravar slides."""
    for frase in ("isto prova tudo", "a causa foi o frio", "há um ciclo anual estável"):
        with pytest.raises(ValueError, match="proibida"):
            verificar_linguagem_rigorosa(frase)
    verificar_linguagem_rigorosa("Associa-se ao calendário; não permite concluir origem.")


def test_gerar_apresentacao_cria_pptx_html_e_pdf_validos():
    """Gera os três formatos a partir dos JSON oficiais e valida XML e imagens no PPTX."""
    raiz = raiz_do_repo()
    saidas = gerar_apresentacao(raiz)
    assert saidas["pptx"].exists() and saidas["pptx"].stat().st_size > 100_000
    assert saidas["html"].exists() and "LusoEnergia" in saidas["html"].read_text(encoding="utf-8")
    assert saidas["pdf"].exists() and saidas["pdf"].read_bytes().startswith(b"%PDF")
    with ZipFile(saidas["pptx"]) as zf:
        nomes = set(zf.namelist())
        for i in range(1, 8):
            assert f"ppt/slides/slide{i}.xml" in nomes
            ET.fromstring(zf.read(f"ppt/slides/slide{i}.xml"))
        assert any(n.startswith("ppt/media/image") and n.endswith(".png") for n in nomes)


def test_texto_pca_le_componentes_do_json_sem_numeros_fixos():
    """O texto do slide do PCA vem de pca_leitura/pca_correlacoes e respeita a linguagem."""
    from lusoenergia.apresentacao import _texto_pca
    p2 = {"pca_leitura": [{"variancia_pct": 20.0, "alto": "Dia que gasta mais à noite."},
                          {"variancia_pct": 10.0, "alto": "Dia que gasta mais de manhã."}],
          "pca_correlacoes": {"pc1_fim_semana": -0.3, "pc2_fim_semana": -0.4}}
    texto = _texto_pca(p2)
    assert "PC1 (20,0%)" in texto and "PC2 (10,0%)" in texto and "30,0%" in texto
    assert "-0,30" in texto and "separação parcial" in texto
    verificar_linguagem_rigorosa(texto)
