"""Testes da leitura por checkpoint (texto e figuras a partir dos JSON oficiais)."""
import matplotlib
matplotlib.use("Agg")
import pytest
import lusoenergia.checkpoints as cp
from lusoenergia.apresentacao import verificar_linguagem_rigorosa

TEXTOS = ["texto_cp1", "leitura_cp1", "texto_cp2", "leitura_cp2",
          "texto_cp3", "resumo_cp3_previsao", "resumo_cp3_alarmes", "resumo_cp3_ausencias",
          "leitura_cp3", "texto_cp4", "leitura_cp4"]


@pytest.fixture(scope="module")
def fontes():
    """Lê uma vez os JSON oficiais versionados em results/."""
    return cp.carregar_fontes()


def test_carregar_fontes_le_os_tres_json(fontes):
    """Devolve resultados, janela e grelha sem transformar."""
    assert set(fontes) == {"resultado", "janela", "grelha"}
    assert "dados" in fontes["resultado"] and "n_linhas" in fontes["janela"]


def test_texto_contexto_vem_da_configuracao_gravada(fontes):
    """Janela e seed saem de resultados.json, não do notebook."""
    ctx = fontes["resultado"]["contexto"]
    texto = cp.texto_contexto(fontes, "CP1").data
    assert ctx["janela"]["inicio"] in texto and str(ctx["seed"]) in texto
    with pytest.raises(KeyError):
        cp.texto_contexto(fontes, "CP9")


def test_caixa_leitura_tem_as_tres_secoes():
    """A caixa final tem sempre mostra / não conclui / atenção."""
    texto = cp.caixa_leitura(["a"], ["b"], "c").data
    for secao in ("O que isto mostra", "O que não permite concluir", "Ponto principal de atenção"):
        assert secao in texto


@pytest.mark.parametrize("nome", TEXTOS)
def test_textos_respeitam_linguagem_rigorosa(fontes, nome):
    """Nenhum texto gerado usa termos proibidos."""
    verificar_linguagem_rigorosa(getattr(cp, nome)(fontes).data)


def test_textos_usam_numeros_reais_dos_json(fontes):
    """Os números citados coincidem com os ficheiros oficiais."""
    k = fontes["resultado"]["dados"]["p1_qualidade"]["kpis"]
    assert cp._n(k["maior_lacuna_min"], 0) in cp.texto_cp1(fontes).data
    l1 = fontes["resultado"]["dados"]["p2_perfis"]["pca_leitura"][0]
    assert cp._n(l1["variancia_pct"]) in cp.texto_cp2(fontes).data
    v = fontes["resultado"]["dados"]["p3_previsao"]["resumo_veredicto"]
    assert cp._n(v["erro_kwh"], 2) in cp.texto_cp3(fontes).data


def test_resumos_cp3_citam_os_numeros_dos_json(fontes):
    """Previsão, alarmes e ausências citam os valores exatos dos ficheiros oficiais."""
    d = fontes["resultado"]["dados"]
    sel = next(r for r in d["p4_fluxo"]["grelha_alarmes"] if r["selecionado"])
    delta = [x["delta_mae"] for x in d["p3_previsao"]["delta_mae_submedicoes"]]
    assert cp._n(sum(delta) / len(delta), 3) in cp.resumo_cp3_previsao(fontes).data
    alarmes = cp.resumo_cp3_alarmes(fontes).data
    assert cp._n(sel["fa"], 2) in alarmes and cp._n(sel["recall"] * 100) in alarmes
    assert cp._n(d["p4_fluxo"]["alarmes_observados"][0]["distancia_esperado"], 2) in alarmes
    assert str(len(fontes["grelha"]["grelha_alarmes"])) in alarmes
    ep = d["ausencias"]["episodios"][0]
    assert cp._d(ep["inicio"]) in cp.resumo_cp3_ausencias(fontes).data


@pytest.mark.parametrize("nome", ["texto_cp3", "resumo_cp3_previsao", "resumo_cp3_alarmes",
                                  "resumo_cp3_ausencias", "leitura_cp3", "texto_cp4", "leitura_cp4"])
def test_textos_cp3_cp4_sem_datas_relativas(fontes, nome):
    """CP3 e CP4 não usam palavras de data relativa."""
    texto = getattr(cp, nome)(fontes).data.lower()
    assert not any(p in texto for p in ("amanhã", "hoje", "ontem"))


def test_formatadores_em_portugues():
    """Vírgula decimal, espaço nos milhares e data dd/mm/aaaa."""
    assert cp._n(787680, 0) == "787 680" and cp._n(22.39) == "22,4"
    assert cp._d("2007-04-29T00:00:00") == "29/04/2007"


@pytest.mark.parametrize("funcao,n", [("figura_cp1", 1), ("figura_cp2_ritmos", 1), ("figuras_cp2_pca", 2),
                                      ("figura_cp3_previsao", 1), ("figura_cp3_alarmes", 1),
                                      ("figura_cp3_mudancas", 1), ("figura_cp3_ausencias", 1), ("figura_cp4", 1)])
def test_figuras_sao_gravadas_e_devolvidas(fontes, tmp_path, funcao, n):
    """Cada função grava PNG na pasta dos checkpoints e devolve imagens para o notebook."""
    saida = getattr(cp, funcao)(fontes, tmp_path)
    imagens = saida if isinstance(saida, list) else [saida]
    assert len(imagens) == n
    assert len(list((tmp_path / cp.PASTA_FIGURAS).glob("*.png"))) == n


def test_paineis_cp4_usam_numeros_dos_json(fontes):
    """Os cinco painéis do CP4 somam corretamente e citam os valores oficiais."""
    paineis = cp._paineis_cp4(fontes)
    d = fontes["resultado"]["dados"]
    assert len(paineis) == 5
    assert sum(paineis[0]["v"]) == len(d["p1_qualidade"]["missing_calendario"])
    assert paineis[2]["v"] == [d["p3_previsao"]["resumo_veredicto"]["referencia_kwh"],
                               d["p3_previsao"]["resumo_veredicto"]["erro_kwh"]]
    assert sum(paineis[4]["v"]) == len(d["ausencias"]["pistas_baixo_consumo"])
    for painel in paineis:
        verificar_linguagem_rigorosa(painel["titulo"] + " " + painel["nota"])

