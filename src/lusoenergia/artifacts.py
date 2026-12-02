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
    "p5_stream": {"horas", "dias", "eventos", "marcadores"},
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
    missing = df.isna().resample("D").mean().mul(100)
    missing.index.name = "data"
    missing = missing.reset_index().melt(id_vars="data", var_name="variavel",
                                         value_name="pct")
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
    return {"missing_por_dia": missing.to_dict("records"),
            "lacunas": gaps[["inicio", "fim", "min", "escalao"]].to_dict("records"),
            "kpis": kpis}


def _dados_p2(df, cfg):
    """Produz perfis diários/semanais e coordenadas PCA da página 2."""
    from lusoenergia.agg import perfil_diario, perfil_semanal
    from lusoenergia.pca_tsne import matriz_perfis, pca
    perfis = matriz_perfis(df, cfg["qualidade"]["cobertura_diaria_min"])
    modelo = pca(perfis)
    scores = modelo["scores"].reset_index(names="data")
    scores["grupo"] = np.where(scores.data.dt.dayofweek >= 5, "fim_de_semana", "dia_util")
    min_cov = cfg["qualidade"]["cobertura_diaria_min"]
    falha = cfg["qualidade"]["falha_medicao_min"]
    diario = perfil_diario(df, min_cov, falha).reset_index()
    semanal = perfil_semanal(df, min_cov, falha).reset_index()
    fim = semanal[semanal.dia_semana.isin([5, 6])].kwh.mean()
    util = semanal[~semanal.dia_semana.isin([5, 6])].kwh.mean()
    diferenca = (fim - util) / util * 100 if util else None
    diario["hora_label"] = diario["hora"].map(lambda h: f"{int(h):02d}h")
    nomes_dias = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
    semanal["dia_nome"] = semanal["dia_semana"].map(lambda d: nomes_dias[int(d)])
    x_load = modelo["loadings"].iloc[:, 0] if hasattr(modelo["loadings"], "iloc") else None
    pca_eixos = {"x": "Perfil diário resumido", "y": "Perfil diário contrastante"}
    if x_load is not None:
        ordem = x_load.abs().sort_values(ascending=False).index
        pca_eixos = {"x": f"Padrão de {ordem[0]}", "y": f"Padrão de {ordem[1]}"}
    pca_conclusao = _conclusao_pca(scores)
    conclusao = f"Ao fim de semana consome-se {abs(diferenca):.1f}% {'mais' if diferenca >= 0 else 'menos'} do que nos dias úteis."
    return {"perfil_diario": diario.to_dict("records"),
            "perfil_semanal": semanal.to_dict("records"),
            "pca": scores.to_dict("records"),
            "variancia_explicada": modelo["variancia_explicada"],
            "resumo_fim_semana": {"fim_de_semana_kwh": fim,
                                   "dia_util_kwh": util,
                                   "diferenca_pct": diferenca,
                                   "conclusao": conclusao},
            "pca_eixos": pca_eixos, "pca_conclusao": pca_conclusao}


def _conclusao_pca(scores):
    """Resume a sobreposição visual dos dois grupos de dias."""
    medias = scores.groupby("grupo")["pc1"].mean() if "pc1" in scores else pd.Series()
    separados = len(medias) == 2 and abs(medias.iloc[0] - medias.iloc[1]) > scores.pc1.std()
    return ("Os fins de semana aparecem mais juntos do que misturados com os dias úteis, "
            "o que sugere um padrão de calendário." if separados else
            "Os fins de semana aparecem misturados com os dias úteis, o que sugere rotinas semelhantes.")


def _dados_p3(diario, cfg):
    """Produz métricas por dobra, previsões OOS e variáveis estáveis."""
    from lusoenergia.features import build_features, carregar_calendario
    from lusoenergia.cv import (avaliar_tss, prever_tss, selecoes_tss, estabilidade,
                                delta_mae_submedicoes, top_variaveis)
    feriados, ferias = carregar_calendario(cfg)
    X, y = build_features(diario, feriados, ferias), diario.kwh
    metodos = ("filter", "rfe", "lasso")
    metricas = pd.concat([avaliar_tss(X, y, cfg, m, X.shape[1]) for m in metodos])
    pred = prever_tss(X, y, cfg, "filter", X.shape[1])
    previsoes = _previsoes_modelos(X, y, cfg, metodos)
    selecoes = estabilidade(selecoes_tss(X, y, cfg, metodos, X.shape[1]), cfg)
    delta = delta_mae_submedicoes(X, y, cfg, "filter", X.shape[1])
    return {"mae_por_dobra": metricas.to_dict("records"),
            "variaveis": _variaveis_estaveis(selecoes),
            "top_variaveis": top_variaveis(X, y, cfg, n=5),
            "delta_mae_submedicoes": delta.to_dict("records"),
            "previsto_vs_real": previsoes.to_dict("records"),
            "erro_por_periodo": _erro_por_periodo(pred),
            "comparacao_referencia": _comparacao_referencia(metricas),
            "resumo_veredicto": _resumo_veredicto(previsoes)}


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
    return {"serie": serie.to_dict("records"), "adwin": adwin.to_dict("records"),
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
    """Serializa episódios reais detetados; não executa avaliação final."""
    from lusoenergia.ausencias import detetar_episodios
    from lusoenergia.features import carregar_calendario
    _, ferias = carregar_calendario(cfg)
    episodios = detetar_episodios(diario, cfg).copy()
    dias_ferias = _datas_ferias(ferias)
    linhas = []
    for ep in episodios.itertuples(index=False):
        periodo = pd.date_range(ep.inicio, ep.fim, freq="D")
        linhas.append({"inicio": ep.inicio, "fim": ep.fim,
                       "kwh_dia": diario.loc[ep.inicio:ep.fim, "kwh"].tolist(),
                       "fracao_normal": ep.fracao_media_episodio,
                       "em_ferias": bool(periodo.isin(dias_ferias).any())})
    return {"episodios": linhas, "recall_por_fracao": []}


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


def _eventos_stream(diario, episodios, z_serie=None, limiar=1.25):
    """Seleciona atalhos de data e hora para o simulador de streaming."""
    eventos = []
    sem_leitura = diario.index[diario["cobertura"] <= 0.05]
    if len(sem_leitura):
        eventos.append({"id": "falha", "label": "Dia sem energia / falha",
                        "t": f"{sem_leitura[0].date().isoformat()}T09:00"})
    if not episodios.empty:
        ep = episodios.iloc[0]
        eventos.append({"id": "ausencia", "label": "Início de ausência detetada",
                        "t": f"{pd.Timestamp(ep['inicio']).date().isoformat()}T10:00"})
    if z_serie is not None:
        exc = z_serie[z_serie >= limiar].dropna()
        if not exc.empty:
            eventos.append({"id": "excesso", "label": "Alarme de excesso (pico)",
                            "t": f"{exc.idxmax().date().isoformat()}T19:00"})
        mn = z_serie[z_serie <= -limiar].dropna()
        if not mn.empty:
            eventos.append({"id": "minimo", "label": "Alarme de mínimo (queda)",
                            "t": f"{mn.idxmin().date().isoformat()}T14:00"})
    validos = diario["kwh"].dropna()
    if not validos.empty:
        mediana = (validos - validos.median()).abs().idxmin()
        eventos.append({"id": "normal", "label": "Dia típico de rotina",
                        "t": f"{mediana.date().isoformat()}T12:00"})
    for eid, lbl, ts in (
        ("fr_elec1", "Eleições Presidenciais (1.ª volta)", "2007-04-22T20:00"),
        ("fr_elec2", "Eleições Presidenciais (2.ª volta)", "2007-05-06T20:00"),
        ("fr_bast07", "Dia da Bastilha 2007 (Feriado)", "2007-07-14T21:00"),
        ("fr_rugby1", "Abertura Mundial Rugby (França)", "2007-09-07T21:00"),
        ("fr_rugby2", "Final Mundial Rugby (Paris)", "2007-10-20T21:00"),
        ("fr_natal", "Dia de Natal 2007", "2007-12-25T19:00"),
        ("fr_ano", "Passagem de Ano 2007/2008", "2007-12-31T22:00"),
        ("fr_euro1", "Euro 2008: Roménia vs. França", "2008-06-09T18:00"),
        ("fr_euro2", "Euro 2008: Países Baixos vs. França", "2008-06-13T20:00"),
        ("fr_euro3", "Euro 2008: França vs. Itália", "2008-06-17T20:00"),
        ("fr_bast08", "Dia da Bastilha 2008 (Feriado)", "2008-07-14T21:00"),
    ):
        if pd.Timestamp(ts[:10]) in diario.index:
            eventos.append({"id": eid, "label": lbl, "t": ts, "grupo": "franca"})
    return eventos


def _compra_causal(kwh_dia, esp_dia, std_dia, cov_dia, aus_flag):
    """Calcula recomendação causal de compra para amanhã e nível de confiança."""
    if pd.isna(esp_dia):
        return None, None, None, "Baixa", "Sem histórico anterior suficiente"
    base = float(esp_dia)
    margem = float(std_dia) if pd.notna(std_dia) and std_dia > 0 else base * 0.25
    if cov_dia < 0.8:
        return round(base, 1), round(max(0.0, base - margem), 1), round(base + margem, 1), "Baixa", "Falha de leitura hoje — usar média da semana"
    if aus_flag == 1 and pd.notna(kwh_dia):
        rec = round(max(float(kwh_dia), base * 0.5), 1)
        return rec, round(max(0.0, rec - margem * 0.6), 1), round(rec + margem * 0.6, 1), "Baixa", "Possível ausência em curso — reduzir compra"
    cv = margem / base if base > 0 else 1.0
    if cv <= 0.20:
        conf, mot = "Alta", "Consumo estável nos últimos 7 dias"
    elif cv <= 0.35:
        conf, mot = "Média", "Alguma variação recente no consumo"
    else:
        conf, mot = "Baixa", "Consumo muito irregular esta semana"
    return round(base, 1), round(max(0.0, base - margem), 1), round(base + margem, 1), conf, mot


def _dados_p5_stream(df, diario, cfg):
    """Prepara séries diária e horária causais, z-score e compra de energia."""
    from lusoenergia.agg import energia
    from lusoenergia.ausencias import detetar_episodios
    from lusoenergia.drift import zscore_janela
    horas_df = energia(df, "h")
    valid_h = horas_df["kwh"].where(horas_df["cobertura"] >= 0.8)
    esp_h = valid_h.groupby([horas_df.index.hour, horas_df.index.dayofweek]).transform(
        lambda s: s.shift(1).rolling(4, min_periods=1).mean()
    )
    acum_real = horas_df["kwh"].fillna(0).groupby(horas_df.index.date).cumsum()
    acum_esp = esp_h.fillna(0).groupby(horas_df.index.date).cumsum()
    ref_causal = diario["kwh"].shift(1).rolling(28, min_periods=3).median()
    esp_dia = diario["kwh"].shift(1).rolling(7, min_periods=1).mean()
    std_dia = diario["kwh"].shift(1).rolling(7, min_periods=2).std()
    razao_dia = diario["kwh"].div(ref_causal)
    z_dia = zscore_janela(diario["kwh"], cfg["stream"]["janela_dias"]).replace([float("inf"), float("-inf")], float("nan"))
    episodios = detetar_episodios(diario, cfg)
    dias_aus = {d for ep in episodios.itertuples(index=False) for d in pd.date_range(ep.inicio, ep.fim, freq="D").date}
    dias_lista, compra_por_dia = [], {}
    for (d, row), ed, sd, rz, zv in zip(diario.iterrows(), esp_dia, std_dia, razao_dia, z_dia):
        aus = 1 if d.date() in dias_aus else 0
        ck, cmin, cmax, conf, mot = _compra_causal(row["kwh"], ed, sd, row["cobertura"], aus)
        compra_por_dia[d.date()] = (ck, cmin, cmax, conf, mot)
        dias_lista.append({
            "t": d.strftime("%Y-%m-%d"), "kwh": None if pd.isna(row["kwh"]) else round(float(row["kwh"]), 2),
            "esp": None if pd.isna(ed) else round(float(ed), 2), "cov": round(float(row["cobertura"]), 2),
            "rz": None if pd.isna(rz) else round(float(rz), 2), "z": None if pd.isna(zv) else round(float(zv), 2),
            "aus": aus, "ck": ck, "cmin": cmin, "cmax": cmax, "conf": conf, "mot": mot,
        })
    horas = [{
        "t": ts.strftime("%Y-%m-%dT%H:%M"), "kwh": None if pd.isna(row["kwh"]) else round(float(row["kwh"]), 3),
        "esp": None if pd.isna(e) else round(float(e), 3), "cov": round(float(row["cobertura"]), 2),
        "ar": round(float(ar), 2), "ae": round(float(ae), 2),
        "rz": None if pd.isna(rz) else round(float(rz), 2), "z": None if pd.isna(zv) else round(float(zv), 2),
        "aus": 1 if ts.date() in dias_aus else 0,
    } for (ts, row), e, ar, ae, rz, zv in zip(horas_df.iterrows(), esp_h, acum_real, acum_esp, razao_dia.reindex(horas_df.index.normalize()), z_dia.reindex(horas_df.index.normalize()))]
    marcadores = [{"idx_d": i, "tipo": "falha" if d["cov"] <= 0.05 else "ausencia"}
                  for i, d in enumerate(dias_lista) if d["cov"] <= 0.05 or d["aus"] == 1]
    return {"horas": horas, "dias": dias_lista, "eventos": _eventos_stream(diario, episodios, z_dia, 1.25), "marcadores": marcadores}


def _escrever_stream_minutos(df, pasta):
    """Grava blocos mensais ao minuto (< 2 MB) para streaming sob pedido."""
    destino = Path(pasta) / "stream_min"
    destino.mkdir(parents=True, exist_ok=True)
    serie = df["Global_active_power"]
    caminhos = []
    for mes, grupo in serie.groupby(serie.index.to_period("M")):
        inicio = mes.to_timestamp(how="start")
        fim = mes.to_timestamp(how="end").floor("min")
        idx = pd.date_range(inicio, fim, freq="min")
        vals = [None if pd.isna(v) else round(float(v), 3) for v in grupo.reindex(idx)]
        payload = {"versao": 1, "mes": str(mes), "inicio": inicio.strftime("%Y-%m-%dT%H:%M"), "kw": vals}
        arq = destino / f"{mes}.json"
        txt = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        if len(txt.encode("utf-8")) >= 2_000_000:
            raise ValueError(f"stream_min/{mes}.json excede 2 MB.")
        arq.write_text(txt, encoding="utf-8")
        caminhos.append(arq)
    return caminhos


def gerar_artefactos(cfg):
    """Gera números únicos, seis JSON e blocos mensais ao minuto para o dashboard."""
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
             "p5_stream": _dados_p5_stream(df, dias, cfg),
             "ausencias": _dados_ausencias(dias, cfg)}
    dados = _jsonavel(dados)
    escrever_resultado(dados, cfg)
    pasta = raiz / "dashboard/public/artifacts"
    _escrever_artefactos(dados, pasta, _hash_config(cfg))
    _escrever_stream_minutos(df, pasta)
    return dados


def _escrever_artefactos(dados, pasta, config_hash):
    """Grava os cinco JSON por contrato no diretório público do dashboard."""
    return [_gravar_artefacto(pasta, nome, conteudo, config_hash)
            for nome, conteudo in dados.items()]


if __name__ == "__main__":
    from lusoenergia.config import carregar_config
    gerar_artefactos(carregar_config())
