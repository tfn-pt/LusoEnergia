"""Contratos e geração dos JSON pré-calculados do dashboard."""
import re
import hashlib
import json
import math
from numbers import Real
from pathlib import Path
import numpy as np
import pandas as pd

CONTRATOS = {
    "p1_qualidade": {"missing_por_dia", "lacunas", "kpis"},
    "p2_perfis": {"perfil_diario", "perfil_semanal", "pca", "variancia_explicada"},
    "p3_previsao": {"mae_por_dobra", "variaveis", "delta_mae_submedicoes",
                    "previsto_vs_real", "erro_por_periodo"},
    "p4_fluxo": {"serie", "adwin", "grelha_alarmes", "n_alarmes"},
    "ausencias": {"episodios", "recall_por_fracao"},
}


def validar_artefacto(nome: str, artefacto: dict) -> None:
    """Valida envelope, chaves e tipos básicos de um artefacto A.8."""
    nome = nome.removesuffix(".json")
    if nome not in CONTRATOS:
        raise ValueError(f"Artefacto desconhecido: {nome}.")
    if type(artefacto.get("versao")) is not int or artefacto["versao"] != 1:
        raise ValueError("versao tem de ser o inteiro 1.")
    if not re.fullmatch(r"[0-9a-f]{64}", artefacto.get("config_hash", "")):
        raise ValueError("config_hash tem de ser SHA-256 hexadecimal.")
    dados = artefacto.get("dados")
    if not isinstance(dados, dict) or not CONTRATOS[nome].issubset(dados):
        raise ValueError(f"dados não cumprem o contrato de {nome}.")
    if any(not isinstance(dados[chave], list) for chave in CONTRATOS[nome]
           if chave != "kpis"):
        raise ValueError("Campos de registos devem ser listas.")
    if nome == "p1_qualidade":
        _validar_kpis(dados["kpis"])
        dia = dados["kpis"].get("dia_sem_leituras")
        if dia is not None and not isinstance(dia, str):
            raise ValueError("dia_sem_leituras tem de ser texto ou nulo.")
    if nome == "p2_perfis" and "resumo_fim_semana" in dados:
        if not {"fim_de_semana_kwh", "dia_util_kwh", "diferenca_pct"}.issubset(dados["resumo_fim_semana"]):
            raise ValueError("resumo_fim_semana incompleto.")
        if "pca_eixos" in dados and not {"x", "y"}.issubset(dados["pca_eixos"]):
            raise ValueError("pca_eixos incompleto.")
    if nome == "p2_perfis":
        for linha in dados.get("pca_leitura", []):
            if not {"pc", "variancia_pct", "loadings", "alto", "baixo"}.issubset(linha):
                raise ValueError("pca_leitura incompleta.")
    if nome == "p1_qualidade":
        for linha in dados.get("missing_calendario", []):
            if not {"data", "min_em_falta", "pct", "estado", "classe"}.issubset(linha):
                raise ValueError("missing_calendario incompleto.")
    if nome == "p3_previsao":
        _validar_previsoes(dados)
    if nome == "p4_fluxo":
        _validar_contagens(dados["n_alarmes"])
        for linha in dados.get("alarmes_observados", []):
            if not {"data", "distancia_esperado", "limiar", "classificacao", "explicacao"}.issubset(linha):
                raise ValueError("alarmes_observados incompleto.")
        for linha in dados.get("sensibilidades", []):
            if not {"id", "janela", "limiar", "fa", "recall", "n_alarmes", "frase", "alarmes"}.issubset(linha):
                raise ValueError("sensibilidades incompleto.")


def _validar_kpis(kpis):
    """Valida nomes e tipos dos indicadores novos da página 1."""
    chaves = ("consumo_medio_diario", "missing_pct", "dias_sem_leituras")
    if not set(chaves).issubset(kpis):
        raise ValueError("kpis de P1 incompletos.")
    if not all(isinstance(kpis[k], Real) for k in chaves):
        raise ValueError("kpis de P1 têm de ser numéricos.")


def _validar_previsoes(dados):
    """Valida campos previstos/observados e erros agregados por período."""
    for linha in dados["previsto_vs_real"]:
        if not {"data", "real", "previsto", "baseline"}.issubset(linha):
            raise ValueError("previsto_vs_real deve ter data, real, previsto e baseline.")
    for linha in dados["erro_por_periodo"]:
        if not {"periodo", "modelo", "mae", "rmse", "mase"}.issubset(linha):
            raise ValueError("erro_por_periodo incompleto.")
    for linha in dados.get("comparacao_referencia", []):
        if not {"modelo", "melhor_em_periodos", "n_periodos", "melhor"}.issubset(linha):
            raise ValueError("comparacao_referencia incompleta.")


def _validar_contagens(linhas):
    """Valida contagens de alarmes para cada janela e limiar."""
    for linha in linhas:
        if not {"janela", "limiar", "n"}.issubset(linha):
            raise ValueError("n_alarmes deve identificar janela, limiar e contagem.")
        if not all(isinstance(linha[k], Real) for k in ("janela", "limiar", "n")):
            raise ValueError("janela, limiar e n têm de ser numéricos.")


def _jsonavel(valor):
    """Converte valores pandas/NumPy para tipos nativos do JSON."""
    if isinstance(valor, dict):
        return {str(k): _jsonavel(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [_jsonavel(v) for v in valor]
    if pd.isna(valor):
        return None
    if isinstance(valor, Real) and not math.isfinite(float(valor)):
        return None
    if hasattr(valor, "isoformat"):
        return valor.isoformat()
    if hasattr(valor, "item"):
        return valor.item()
    return valor


def _hash_config(cfg):
    """Calcula hash estável do YAML já carregado como dicionário."""
    texto = json.dumps(cfg, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _envelope(nome, dados, config_hash):
    """Monta e valida o envelope versionado de um artefacto."""
    artefacto = {"versao": 1, "config_hash": config_hash,
                 "dados": _jsonavel(dados)}
    validar_artefacto(nome, artefacto)
    return artefacto


def _gravar_artefacto(pasta, nome, dados, config_hash):
    """Grava JSON validado e recusa artefactos acima de dois MB."""
    artefacto = _envelope(nome, dados, config_hash)
    caminho = Path(pasta) / f"{nome}.json"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    conteudo = json.dumps(artefacto, ensure_ascii=False, separators=(",", ":"))
    if len(conteudo.encode("utf-8")) >= 2_000_000:
        raise ValueError(f"{nome}.json excede o limite de 2 MB.")
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


def _dados_p1(df, diario, cfg):
    """Produz missing, lacunas e indicadores de qualidade da página 1."""
    from lusoenergia.quality import gap_runs, classificar_lacunas
    from lusoenergia.plots import classe_falha
    missing = df.isna().resample("D").mean().mul(100)
    missing.index.name = "data"
    missing = missing.reset_index().melt(id_vars="data", var_name="variavel",
                                         value_name="pct")
    minutos = df.isna().resample("D").sum().stack().to_numpy()
    missing["min_em_falta"] = minutos.reshape(-1, df.shape[1]).T.ravel().astype(int)
    missing["classe"] = missing["min_em_falta"].map(classe_falha)
    gaps = classificar_lacunas(gap_runs(df["Global_active_power"]), cfg)
    gaps = gaps.rename(columns={"duracao_min": "min"})
    contagens = df["Global_active_power"].resample("D").count()
    dias_sem_leituras = contagens.index[contagens.eq(0)]
    kpis = {"consumo_medio_diario": diario.kwh.mean(),
            "missing_pct": df.isna().to_numpy().mean() * 100,
            "dias_sem_leituras": int(len(dias_sem_leituras)),
            "dia_sem_leituras": dias_sem_leituras[0].date().isoformat() if len(dias_sem_leituras) else None,
            "maior_lacuna_min": int(gaps["min"].max()) if not gaps.empty else 0}
    pior = dias_sem_leituras[0].date().strftime("%d/%m/%Y") if len(dias_sem_leituras) else "nenhum dia"
    pct_pt = f"{kpis['missing_pct']:.1f}".replace('.', ',')
    kpis["conclusao"] = (f"Só {pct_pt}% das leituras faltam; o pior dia foi {pior} "
                         f"({'sem leituras o dia todo' if len(dias_sem_leituras) else 'sem um dia totalmente vazio'}).")
    from lusoenergia.patterns import estacao
    mensal = (df["Global_active_power"].isna().resample("ME").mean() * 100)
    missing_mes = [{"mes": str(k)[:7], "pct": float(v), "estacao": estacao([k]).iloc[0]}
                   for k, v in mensal.items()]
    return {"missing_por_dia": missing.to_dict("records"),
            "missing_por_mes": missing_mes,
            "lacunas": gaps[["inicio", "fim", "min", "escalao"]].to_dict("records"),
            "kpis": kpis, **_calendario_p1(df, cfg)}


def _calendario_p1(df, cfg):
    """Prepara o calendário diário de falhas e o contexto sazonal (campos aditivos de P1)."""
    from lusoenergia.patterns import NOTA_SAZONAL, estacao, faixas_estacoes
    from lusoenergia.plots import classe_falha
    from lusoenergia.quality import missing_calendario, variaveis_falham_juntas
    cal = missing_calendario(df)
    cal["classe"] = cal["min_em_falta"].map(classe_falha)
    cal["estacao"] = estacao(cal.index).to_numpy()
    cal.index = cal.index.strftime("%Y-%m-%d")
    janela = cfg.get("janela", {})
    inicio = janela.get("inicio", df.index.min().strftime("%Y-%m-%d"))
    fim = janela.get("fim_exclusivo", (df.index.max() + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    return {"missing_calendario": cal.reset_index(names="data").to_dict("records"),
            "variaveis_falham_juntas": variaveis_falham_juntas(df),
            "missing_por_variavel": [{"variavel": c, "pct": float(v)}
                                     for c, v in df.isna().mean().mul(100).items()],
            "contexto_temporal": {"faixas_estacoes": faixas_estacoes(inicio, fim),
                                  "nota": NOTA_SAZONAL}}


def _dados_p2(df, cfg):
    """Produz perfis diários/semanais, padrões ocultos e coordenadas PCA da página 2."""
    from lusoenergia.agg import diario as agregar_diario, perfil_diario, perfil_semanal
    from lusoenergia.features import carregar_calendario
    from lusoenergia.outliers import diagnosticar_outliers
    from lusoenergia.patterns import (diagnosticar_pico_diario, perfil_horario_tipo_dia,
                                      reparticao_submedicoes, resumo_mensal_homologo)
    min_cov = cfg["qualidade"]["cobertura_diaria_min"]
    falha = cfg["qualidade"]["falha_medicao_min"]
    dias = agregar_diario(df, min_cov, falha)
    diario = perfil_diario(df, min_cov, falha).reset_index()
    semanal = perfil_semanal(df, min_cov, falha).reset_index()
    fim = semanal[semanal.dia_semana.isin([5, 6])].kwh.mean()
    util = semanal[~semanal.dia_semana.isin([5, 6])].kwh.mean()
    diferenca = (fim - util) / util * 100 if util else None
    diario["hora_label"] = diario["hora"].map(lambda h: f"{int(h):02d}h")
    nomes_dias = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
    semanal["dia_nome"] = semanal["dia_semana"].map(lambda d: nomes_dias[int(d)])
    conclusao = f"Ao fim de semana consome-se {abs(diferenca):.1f}% {'mais' if diferenca >= 0 else 'menos'} do que nos dias úteis."
    horario_tipo = perfil_horario_tipo_dia(df, min_cov, falha).to_dict("records")
    submedicoes = reparticao_submedicoes(dias) if "cozinha_kwh" in dias else {"global": [], "mensal": []}
    mensal = resumo_mensal_homologo(dias)
    from lusoenergia.patterns import estacao
    for linha in mensal["mensal"]:
        linha["estacao"] = estacao([f"{linha['mes']}-01"]).iloc[0]
    outliers_lista = _outliers_p2(dias, cfg)
    pico = _pico_p2(df, cfg)
    return {"perfil_diario": diario.to_dict("records"),
            "perfil_semanal": semanal.to_dict("records"),
            "perfil_horario_tipo_dia": horario_tipo,
            "submedicoes": submedicoes,
            "resumo_mensal": mensal,
            "outliers_investigados": outliers_lista,
            "pico_diario": pico,
            "resumo_fim_semana": {"fim_de_semana_kwh": fim,
                                   "dia_util_kwh": util,
                                   "diferenca_pct": diferenca,
                                   "conclusao": conclusao},
            **_pca_p2(df, cfg)}


def _pca_p2(df, cfg):
    """Serializa o PCA: pontos por dia, leitura de PC1/PC2, médias por grupo e notas."""
    from lusoenergia.patterns import estacao
    from lusoenergia.pca_tsne import leitura_componentes, matriz_perfis, pca, resumo_grupos_pca
    from lusoenergia.plots import rotulo_eixo_pca
    modelo = pca(matriz_perfis(df, cfg["qualidade"]["cobertura_diaria_min"]))
    leituras = leitura_componentes(modelo["loadings"], modelo["variancia_explicada"])
    sc = modelo["scores"]
    tipo = pd.Series(np.where(sc.index.dayofweek >= 5, "fim_de_semana", "dia_util"), index=sc.index)
    est = estacao(sc.index)
    pontos = sc.reset_index(names="data").assign(grupo=tipo.to_numpy(), estacao=est.to_numpy())
    corr = {"pc1_fim_semana": modelo["correlacao_pc1_fim_semana"],
            "pc2_fim_semana": modelo["correlacao_pc2_fim_semana"]}
    return {"pca": pontos.to_dict("records"),
            "variancia_explicada": modelo["variancia_explicada"],
            "pca_leitura": leituras, "pca_correlacoes": corr,
            "pca_grupos": {"tipo_dia": resumo_grupos_pca(sc, tipo), "estacao": resumo_grupos_pca(sc, est)},
            "pca_eixos": {"x": rotulo_eixo_pca(leituras[0], "PC1"), "y": rotulo_eixo_pca(leituras[1], "PC2")},
            "pca_conclusao": _conclusao_pca(pontos, corr),
            "tsne_nota": ("No mapa t-SNE só se lê que dias ficam vizinhos. Não se leem distâncias entre "
                          "grupos, tamanhos de grupos, densidade nem o significado dos eixos.")}


def _outliers_p2(dias, cfg):
    """Formata dias extremos investigados quando a janela tem contexto configurado."""
    from lusoenergia.outliers import diagnosticar_outliers
    if "janela" in cfg:
        from lusoenergia.features import carregar_calendario
        feriados, ferias = carregar_calendario(cfg)
    else:
        feriados, ferias = set(), pd.DataFrame()
    return diagnosticar_outliers(dias, feriados, ferias).to_dict("records")


def _pico_p2(df, cfg):
    """Serializa o drill-down horário do dia válido de maior consumo."""
    from lusoenergia.patterns import diagnosticar_pico_diario
    if not {"Sub_metering_1", "Sub_metering_2", "Sub_metering_3"}.issubset(df.columns):
        return None
    diag = diagnosticar_pico_diario(df, cfg)
    horas = [{"hora": int(ts.hour), "hora_label": f"{int(ts.hour):02d}h", "kwh": float(val)}
             for ts, val in diag["horas"].items()]
    return {"resumo": diag["resumo"], "horas": horas, "submedidas": diag["submedidas"]}


def _conclusao_pca(scores, corr=None):
    """Resume, em linguagem simples, quanto os fins de semana se separam no mapa PCA."""
    medias = scores.groupby("grupo")["pc1"].mean() if "pc1" in scores else pd.Series()
    separados = len(medias) == 2 and abs(medias.iloc[0] - medias.iloc[1]) > scores.pc1.std()
    base = ("Os fins de semana aparecem mais juntos do que misturados com os dias úteis." if separados else
            "Os fins de semana separam-se só em parte: muitos ficam misturados com dias úteis.")
    if not corr:
        return base
    r1, r2 = (f"{corr[k]:.2f}".replace(".", ",") for k in ("pc1_fim_semana", "pc2_fim_semana"))
    return (f"{base} Ser fim de semana associa-se a PC1 e PC2 mais baixos (correlação {r1} e {r2}), "
            "ou seja, a gastar mais ao meio do dia e ao fim da tarde. Correlações destas são moderadas: "
            "não permitem concluir que o tipo de dia explica a forma do consumo.")


def _dados_p3(diario, cfg):
    """Produz métricas por dobra, previsões OOS e variáveis estáveis."""
    from lusoenergia.features import build_features, carregar_calendario
    from lusoenergia.cv import (avaliar_tss, prever_tss, selecoes_tss, estabilidade,
                                delta_mae_submedicoes)
    feriados, ferias = carregar_calendario(cfg)
    X, y = build_features(diario, feriados, ferias), diario.kwh
    metodos = ("filter", "rfe", "lasso")
    metricas = pd.concat([avaliar_tss(X, y, cfg, m, X.shape[1]) for m in metodos])
    pred = prever_tss(X, y, cfg, "filter", X.shape[1])
    previsoes = _previsoes_modelos(X, y, cfg, metodos)
    selecoes = estabilidade(selecoes_tss(X, y, cfg, metodos, X.shape[1]), cfg)
    delta = delta_mae_submedicoes(X, y, cfg, "filter", X.shape[1])
    return {"mae_por_dobra": metricas.to_dict("records"),
            "resumo_modelos": _resumo_modelos_p3(metricas),
            "variaveis": _variaveis_estaveis(selecoes),
            "delta_mae_submedicoes": delta.to_dict("records"),
            "previsto_vs_real": previsoes.to_dict("records"),
            "erro_por_periodo": _erro_por_periodo(pred),
            "comparacao_referencia": _comparacao_referencia(metricas),
            "resumo_veredicto": _resumo_veredicto(previsoes)}


def _resumo_modelos_p3(metricas):
    """Resume erro médio por modelo em Python para evitar médias no cliente."""
    rotulos = {
        "ridge_filter": "Modelo estatístico (seleção por correlação)",
        "ridge_rfe": "Modelo estatístico (seleção passo a passo)",
        "ridge_lasso": "Modelo estatístico (seleção penalizada)",
        "baseline_lag": "Referência: mesmo dia da semana passada",
    }
    agrupado = metricas.groupby("modelo")[["mae", "rmse", "mase"]].mean().reset_index()
    return [{"modelo": r.modelo, "rotulo": rotulos.get(r.modelo, r.modelo),
             "mae_medio": float(r.mae), "rmse_medio": float(r.rmse),
             "mase_medio": float(r.mase)} for r in agrupado.itertuples(index=False)]


def _resumo_veredicto(previsoes):
    """Escolhe o melhor modelo e traduz o erro para uma frase operacional."""
    modelos = [m for m in previsoes.modelo.unique() if m != "baseline_lag"]
    medias = {m: previsoes.loc[previsoes.modelo == m, "real"].sub(
        previsoes.loc[previsoes.modelo == m, "previsto"]).abs().mean() for m in modelos}
    melhor = min(medias, key=medias.get)
    ref = previsoes.loc[previsoes.modelo == "baseline_lag", "real"].sub(
        previsoes.loc[previsoes.modelo == "baseline_lag", "baseline"]).abs().mean()
    melhoria = (ref - medias[melhor]) / ref * 100 if ref else 0
    return {"modelo": melhor, "erro_kwh": medias[melhor], "referencia_kwh": ref,
            "melhoria_pct": melhoria,
            "frase": (f"Prevemos o consumo de amanhã com um erro médio de {medias[melhor]:.1f} kWh por dia. "
                      f"Repetir o mesmo dia da semana passada erra {ref:.1f} kWh. Melhoramos {melhoria:.1f}%.")}


def _comparacao_referencia(metricas):
    """Compara cada modelo com a referência lag-7 por período de teste."""
    base = metricas[metricas.modelo == "baseline_lag"].groupby("dobra").mae.mean()
    linhas = []
    for modelo, grupo in metricas[metricas.modelo != "baseline_lag"].groupby("modelo"):
        por_dobra = grupo.groupby("dobra").mae.mean()
        comuns = por_dobra.index.intersection(base.index)
        melhores = int((por_dobra.loc[comuns] < base.loc[comuns]).sum())
        linhas.append({"modelo": modelo, "melhor_em_periodos": melhores,
                       "n_periodos": int(len(comuns)), "melhor": melhores >= 4})
    return linhas


def _variaveis_estaveis(selecoes):
    """Agrupa frequência e métodos das variáveis selecionadas de forma estável."""
    estaveis = selecoes[selecoes["escolhida"]]
    saida = []
    for nome, grupo in estaveis.groupby("variavel"):
        saida.append({"nome": nome, "freq_dobras": int(grupo.freq_dobras.max()),
                      "metodos": sorted(grupo.metodo.unique().tolist())})
    return saida


def _erro_por_periodo(pred):
    """Resume MAE, RMSE e MASE mensais para modelo e baseline OOS."""
    linhas = []
    for periodo, grupo in pred.assign(periodo=pred.data.dt.to_period("M")).groupby("periodo"):
        for nome, coluna in (("filter", "previsto"), ("baseline_lag", "baseline")):
            erro = grupo.real - grupo[coluna]
            linhas.append({"periodo": str(periodo), "modelo": nome,
                           "mae": erro.abs().mean(),
                           "rmse": np.sqrt(erro.pow(2).mean()),
                           "mase": erro.abs().mean() / grupo.real.diff().abs().mean()})
    return linhas


def _previsoes_modelos(X, y, cfg, metodos):
    """Gera previsões OOS por modelo e uma série baseline alinhada por dobra."""
    from lusoenergia.cv import prever_tss
    partes = []
    for metodo in metodos:
        previsoes = prever_tss(X, y, cfg, metodo, X.shape[1])
        previsoes["modelo"] = f"ridge_{metodo}"
        partes.append(previsoes)
    primeiro = partes[0]
    baseline = primeiro.assign(modelo="baseline_lag", previsto=primeiro.baseline)
    return pd.concat([*partes, baseline], ignore_index=True)


def _dados_p4(df, diario, cfg, grelha):
    """Combina série diária, ADWIN, grelha e contagens para a página 4."""
    from lusoenergia.drift import sinais_abc, correr_adwin, zscore_janela
    sinais = sinais_abc(diario.kwh)
    cambios = [correr_adwin(sinais[s], s) for s in "ABC"]
    presentes = [parte for parte in cambios if not parte.empty]
    adwin = pd.concat(presentes, ignore_index=True) if presentes else pd.DataFrame(
        columns=["sinal", "t"])
    alpha, janela = cfg["stream"]["ewma_alpha"], cfg["stream"]["janela_dias"]
    series = []
    for sinal in "ABC":
        valores = sinais[sinal]
        series.append(pd.DataFrame({"t": valores.index, "sinal": sinal,
            "valor": valores, "z": zscore_janela(valores, janela),
            "ewma": valores.ewm(alpha=alpha, adjust=False).mean()}).dropna(subset=["valor"]))
    serie = pd.concat(series, ignore_index=True)
    grelha = _marcar_selecao(grelha)
    contagens = [{"janela": r["janela"], "limiar": r["limiar"],
                  "ewma_alpha": r["ewma_alpha"], "n": r["n_alarmes"],
                  "selecionado": r["selecionado"]} for r in grelha]
    selecionada = next(r for r in grelha if r.get("selecionado"))
    from lusoenergia.features import carregar_calendario
    from lusoenergia.drift import classificar_alarmes_zscore
    feriados, ferias = carregar_calendario(cfg)
    alarmes = classificar_alarmes_zscore(diario, cfg, feriados, ferias,
                                         float(selecionada["limiar"]), n=5)
    observados = [{"data": r.data, "distancia_esperado": abs(r.z),
                   "limiar": selecionada["limiar"],
                   "classificacao": r.classificacao,
                   "explicacao": r.explicacao, "explicacao_simples": _explicacao_simples(r.explicacao),
                   "acao": "investigar" if r.classificacao == "real" else "ignorar"} for r in alarmes.itertuples()]
    recomendacao = (f"Recomendamos janela {selecionada['janela']} dias e limiar "
                    f"{selecionada['limiar']:.2f}: cerca de {selecionada['fa']:.2f} "
                    f"falsos alarmes por mês e {selecionada['recall'] * 100:.1f}% "
                    "das injeções encontradas, com ressalva do viés de seleção.")
    sensibilidades = []
    for i, r in enumerate(sorted([r for r in grelha if r["ewma_alpha"] == selecionada["ewma_alpha"]], key=lambda x: x["limiar"], reverse=True)):
        linhas_alarm = classificar_alarmes_zscore(diario, cfg, feriados, ferias, float(r["limiar"]), n=5)
        alarmes_sens = [{"data": a.data, "distancia_esperado": abs(a.z), "limiar": r["limiar"],
                         "classificacao": a.classificacao, "explicacao": a.explicacao,
                         "explicacao_simples": _explicacao_simples(a.explicacao),
                         "acao": "investigar" if a.classificacao == "real" else "ignorar"}
                        for a in linhas_alarm.itertuples()]
        meses = diario.index.to_period("M").nunique()
        alarmes_mes = r["n_alarmes"] / meses if meses else r["n_alarmes"]
        falsos_pct = r["fa"] / alarmes_mes if alarmes_mes else 0
        prefixo = "A maioria dos alarmes é falsa; " if falsos_pct > 0.5 else "Os alarmes estão mais equilibrados; "
        sensibilidades.append({"id": i, "janela": r["janela"], "limiar": r["limiar"], "fa": r["fa"],
                               "recall": r["recall"], "n_alarmes": r["n_alarmes"], "alarmes_mes": alarmes_mes,
                               "alarmes": alarmes_sens,
                               "frase": (prefixo + f"há cerca de {r['fa']:.1f} falsos alarmes por mês "
                                         f"e são encontradas {r['recall'] * 100:.1f}% das anomalias de teste.")})
    resumo_sinais = [
        {"sinal": "A", "nome": "Consumo diário bruto", "descricao": "Energia total medida em cada dia (kWh/dia).",
         "n_mudancas": int(adwin["sinal"].eq("A").sum())},
        {"sinal": "B", "nome": "Desvio face ao dia típico da semana", "descricao": "Diferença entre o consumo do dia e a mediana desse dia da semana.",
         "n_mudancas": int(adwin["sinal"].eq("B").sum())},
        {"sinal": "C", "nome": "Variação face à semana anterior", "descricao": "Diferença direta entre hoje e o mesmo dia há 7 dias.",
         "n_mudancas": int(adwin["sinal"].eq("C").sum())},
    ]
    return {"serie": serie.to_dict("records"), "adwin": adwin.to_dict("records"),
            "resumo_sinais": resumo_sinais,
            "grelha_alarmes": grelha, "n_alarmes": contagens,
            "alarmes_observados": observados, "recomendacao": recomendacao,
            "sensibilidades": sensibilidades}


def _explicacao_simples(valor):
    """Traduz o contexto do alarme para uma ação compreensível."""
    return {"falha": "falha do contador", "feriado": "era feriado",
            "pico real": "pico de consumo", "ausência": "possível ausência",
            "não identificável": "sem explicação clara"}.get(valor, valor)


def _marcar_selecao(grelha):
    """Marca a combinação elegível com menos FA e maior janela em empate."""
    elegiveis = [r for r in grelha if r["recall"] >= 0.8]
    if not elegiveis:
        raise ValueError("A grelha não tem combinação com recall >= 0,8.")
    minimo = min(r["fa"] for r in elegiveis)
    empatadas = [r for r in elegiveis if r["fa"] == minimo]
    maior = max(r["janela"] for r in empatadas)
    escolhidas = [r for r in empatadas if r["janela"] == maior]
    if len(escolhidas) != 1:
        raise ValueError("Empate residual na grelha; seleção requer decisão.")
    chave = escolhidas[0]
    return [{**r, "selecionado": r is chave} for r in grelha]


def _dados_ausencias(diario, cfg):
    """Serializa episódios reais detetados e pistas exploratórias; não executa avaliação final."""
    from lusoenergia.ausencias import detetar_episodios
    from lusoenergia.features import carregar_calendario
    from lusoenergia.patterns import blocos_baixo_consumo
    _, ferias = carregar_calendario(cfg)
    episodios = detetar_episodios(diario, cfg).copy()
    dias_ferias = _datas_ferias(ferias)
    linhas = []
    for ep in episodios.itertuples(index=False):
        periodo = pd.date_range(ep.inicio, ep.fim, freq="D")
        linhas.append({"inicio": ep.inicio, "fim": ep.fim, "n_dias": int(ep.n_dias),
                       "kwh_dia": diario.loc[ep.inicio:ep.fim, "kwh"].tolist(),
                       "fracao_normal": ep.fracao_media_episodio,
                       "em_ferias": bool(periodo.isin(dias_ferias).any())})
    pistas = blocos_baixo_consumo(diario, ferias, limiar_kwh=12.0, min_dias=2)
    return {"episodios": linhas, "recall_por_fracao": [],
            "pistas_baixo_consumo": pistas,
            "estado_avaliacao": "Avaliação final pendente de aprovação humana (run_final = false)."}


def _datas_ferias(ferias):
    """Expande intervalos verificados de férias em datas locais."""
    if ferias.empty:
        return pd.DatetimeIndex([])
    datas = []
    for linha in ferias.itertuples(index=False):
        datas.extend(pd.date_range(linha.inicio, pd.Timestamp(linha.fim) -
                                   pd.Timedelta(days=1), freq="D"))
    return pd.DatetimeIndex(datas)


def _ler_grelha(caminho):
    """Lê a grelha previamente medida, recusando ausência do ensaio."""
    if not Path(caminho).exists():
        raise FileNotFoundError("results/alarms_grid.json ainda não foi gerado.")
    grelha = json.loads(Path(caminho).read_text(encoding="utf-8"))
    return grelha["grelha_alarmes"] if isinstance(grelha, dict) else grelha


def gerar_artefactos(cfg):
    """Gera números únicos e cinco JSON reais para o dashboard."""
    from lusoenergia.agg import diario
    from lusoenergia.config import raiz_do_repo
    from lusoenergia.io import carregar_dados
    from lusoenergia.resultados import escrever_resultado
    raiz, df = raiz_do_repo(), carregar_dados(cfg)
    dias = diario(df, cfg["qualidade"]["cobertura_diaria_min"],
                  cfg["qualidade"]["falha_medicao_min"])
    grelha = _ler_grelha(raiz / "results/alarms_grid.json")
    dados = {"p1_qualidade": _dados_p1(df, dias, cfg),
             "p2_perfis": _dados_p2(df, cfg), "p3_previsao": _dados_p3(dias, cfg),
             "p4_fluxo": _dados_p4(df, dias, cfg, grelha),
             "ausencias": _dados_ausencias(dias, cfg)}
    dados = _jsonavel(dados)
    escrever_resultado(dados, cfg)
    _escrever_artefactos(dados, raiz / "dashboard/public/artifacts", _hash_config(cfg))
    return dados


def _escrever_artefactos(dados, pasta, config_hash):
    """Grava os cinco JSON por contrato no diretório público do dashboard."""
    return [_gravar_artefacto(pasta, nome, conteudo, config_hash)
            for nome, conteudo in dados.items()]


if __name__ == "__main__":
    from lusoenergia.config import carregar_config
    gerar_artefactos(carregar_config())
