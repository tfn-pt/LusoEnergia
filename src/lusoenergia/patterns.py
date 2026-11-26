"""Diagnósticos exploratórios com drill-down de padrões medidos."""
import pandas as pd
from lusoenergia.agg import diario, energia

NOMES_DIAS = ("segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo")
ESTACOES = {12: "inverno", 1: "inverno", 2: "inverno", 3: "primavera", 4: "primavera",
            5: "primavera", 6: "verão", 7: "verão", 8: "verão", 9: "outono",
            10: "outono", 11: "outono"}
CORES_ESTACAO = {"inverno": "#3b6ea5", "primavera": "#5b9a4b",
                 "verão": "#d9a21b", "outono": "#b5622e"}
NOTA_SAZONAL = ("Estações meteorológicas pelo calendário (dez–fev = inverno). A janela tem "
                "18 meses (cerca de 1,5 voltas ao ano): cada estação aparece 1 ou 2 vezes, o que "
                "não permite concluir um padrão anual que se repita.")


def estacao(datas) -> pd.Series:
    """Devolve a estação meteorológica (hemisfério norte) de cada data, só pelo calendário."""
    indice = pd.DatetimeIndex(pd.to_datetime(datas))
    return pd.Series([ESTACOES[m] for m in indice.month], index=indice, name="estacao")


def faixas_estacoes(inicio: str, fim_exclusivo: str) -> list[dict]:
    """Divide a janela em faixas contínuas da mesma estação, com fim exclusivo.

    Serve para sombrear gráficos temporais (contexto pelo calendário, não pelo consumo).
    """
    dias = pd.date_range(inicio, pd.Timestamp(fim_exclusivo) - pd.Timedelta(days=1), freq="D")
    rotulos = estacao(dias)
    grupos = rotulos.ne(rotulos.shift()).cumsum()
    faixas = []
    for _, bloco in rotulos.groupby(grupos):
        ini, fim = bloco.index[0], bloco.index[-1] + pd.Timedelta(days=1)
        nome = bloco.iloc[0]
        a1 = ini.year if ini.month == 12 else ini.year - 1
        rotulo = f"{nome} {a1}/{str(a1 + 1)[-2:]}" if nome == "inverno" else f"{nome} {ini.year}"
        faixas.append({"estacao": nome, "inicio": ini.date().isoformat(),
                       "fim": fim.date().isoformat(), "rotulo": rotulo,
                       "n_dias": int((fim - ini).days),
                       "cor": CORES_ESTACAO[nome]})
    return faixas


def diagnosticar_pico_diario(df: pd.DataFrame, cfg: dict) -> dict:
    """Resume o dia válido de maior consumo e o seu perfil horário."""
    dias = diario(df, cfg["qualidade"]["cobertura_diaria_min"],
                  cfg["qualidade"]["falha_medicao_min"])
    dias_validos = dias.dropna(subset=["kwh"])
    data = dias_validos["kwh"].idxmax()
    semana = dias_validos.loc[dias_validos.index.dayofweek == data.dayofweek, "kwh"]
    inicio = data
    fim = inicio + pd.Timedelta(days=1) - pd.Timedelta(minutes=1)
    minuto = df.loc[inicio:fim]
    horas = energia(minuto, "h")["kwh"]
    sub = {f"sub_metering_{i}_kwh": float(minuto[f"Sub_metering_{i}"].sum() / 1000)
           for i in (1, 2, 3)}
    resumo = {"data": data, "kwh": float(dias_validos.loc[data, "kwh"]),
              "cobertura": float(dias.loc[data, "cobertura"]),
              "mediana_mesmo_dia_semana": float(semana.median()),
              "n_mesmo_dia_semana": int(semana.count())}
    return {"resumo": resumo, "horas": horas, "submedidas": sub}


def perfil_horario_tipo_dia(df: pd.DataFrame, min_cobertura: float = 0.8,
                            falha_medicao_min: int | None = None) -> pd.DataFrame:
    """Compara o perfil horário médio (00h–23h) entre dia útil e fim de semana."""
    dias_validos = diario(df, min_cobertura, falha_medicao_min).dropna(subset=["kwh"]).index
    horas = energia(df, "h")
    horas = horas.loc[horas.index.normalize().isin(dias_validos)].copy()
    horas["hora"] = horas.index.hour
    horas["tipo"] = horas.index.dayofweek.map(lambda d: "fim_de_semana" if d >= 5 else "dia_util")
    piv = horas.groupby(["hora", "tipo"])["kwh"].mean().unstack().reindex(
        index=range(24), columns=["dia_util", "fim_de_semana"])
    piv["diferenca_pct"] = (piv["fim_de_semana"] - piv["dia_util"]).div(
        piv["dia_util"].replace(0, float("nan"))) * 100
    piv["hora_label"] = [f"{h:02d}h" for h in piv.index]
    return piv.reset_index()


def reparticao_submedicoes(diario_df: pd.DataFrame) -> dict:
    """Calcula a repartição da energia pelas 3 submedições e parcela não submedida."""
    validos = diario_df.dropna(subset=["kwh"]).copy()
    s1 = validos["cozinha_kwh"].fillna(0)
    s2 = validos["lavandaria_kwh"].fillna(0)
    s3 = validos["aquecimento_kwh"].fillna(0)
    resto = (validos["kwh"] - (s1 + s2 + s3)).clip(lower=0)
    total = float(validos["kwh"].sum()) or 1.0
    global_itens = [
        {"id": "resto", "nome": "Resto da casa (não submedido)", "kwh_total": float(resto.sum()),
         "kwh_dia": float(resto.mean()), "pct": float(resto.sum() / total * 100)},
        {"id": "aquecimento", "nome": "Termoacumulador e ar condicionado", "kwh_total": float(s3.sum()),
         "kwh_dia": float(s3.mean()), "pct": float(s3.sum() / total * 100)},
        {"id": "lavandaria", "nome": "Lavandaria e frigorífico", "kwh_total": float(s2.sum()),
         "kwh_dia": float(s2.mean()), "pct": float(s2.sum() / total * 100)},
        {"id": "cozinha", "nome": "Cozinha", "kwh_total": float(s1.sum()),
         "kwh_dia": float(s1.mean()), "pct": float(s1.sum() / total * 100)},
    ]
    mensal = pd.DataFrame({
        "cozinha_kwh": s1, "lavandaria_kwh": s2, "aquecimento_kwh": s3, "resto_kwh": resto,
    }, index=validos.index).groupby(validos.index.to_period("M")).mean()
    mensal.index = mensal.index.astype(str)
    return {"global": global_itens, "mensal": mensal.reset_index(names="mes").to_dict("records")}


def resumo_mensal_homologo(diario_df: pd.DataFrame) -> dict:
    """Resume consumo mensal e compara meses homólogos entre anos observados."""
    validos = diario_df.dropna(subset=["kwh"])
    por_mes = validos.groupby(validos.index.to_period("M"))["kwh"].agg(
        media="mean", mediana="median", minimo="min", maximo="max", n_dias="count")
    por_mes.index = por_mes.index.astype(str)
    mensal = por_mes.reset_index(names="mes").to_dict("records")
    homologo = []
    anos = sorted(validos.index.year.unique())
    if len(anos) >= 2:
        a1, a2 = anos[0], anos[1]
        for m in range(1, 13):
            v1 = validos.loc[(validos.index.year == a1) & (validos.index.month == m), "kwh"]
            v2 = validos.loc[(validos.index.year == a2) & (validos.index.month == m), "kwh"]
            if len(v1) and len(v2):
                m1, m2 = float(v1.mean()), float(v2.mean())
                homologo.append({"mes_num": m, "ano_1": int(a1), "kwh_ano_1": m1,
                                 "ano_2": int(a2), "kwh_ano_2": m2,
                                 "variacao_pct": (m2 - m1) / m1 * 100 if m1 else None})
    return {"mensal": mensal, "homologo": homologo}


def blocos_baixo_consumo(diario_df: pd.DataFrame, ferias: pd.DataFrame,
                         limiar_kwh: float = 12.0, min_dias: int = 2) -> list[dict]:
    """Agrupa sequências de consumo muito baixo com proxy de férias e cozinha."""
    validos = diario_df.dropna(subset=["kwh"]).copy()
    baixos = validos["kwh"].lt(limiar_kwh)
    grupos = baixos.ne(baixos.shift(fill_value=False)).cumsum()
    dias_ferias = _expandir_ferias_set(ferias)
    blocos = []
    for _, bloco in validos[baixos].groupby(grupos[baixos]):
        if len(bloco) < min_dias:
            continue
        datas = pd.date_range(bloco.index[0], bloco.index[-1], freq="D")
        em_ferias = bool(any(d in dias_ferias for d in datas))
        cozinha_zero = bool("cozinha_kwh" in bloco and bloco["cozinha_kwh"].fillna(0).eq(0).all())
        blocos.append({
            "inicio": bloco.index[0], "fim": bloco.index[-1], "n_dias": int(len(bloco)),
            "media_kwh": float(bloco["kwh"].mean()), "min_kwh": float(bloco["kwh"].min()),
            "cozinha_zero": cozinha_zero, "em_ferias": em_ferias,
            "nota": _nota_baixo_consumo(cozinha_zero, em_ferias),
        })
    return blocos


def _expandir_ferias_set(ferias: pd.DataFrame) -> set:
    """Converte tabela de intervalos de férias (fim exclusivo) num conjunto de datas."""
    if ferias is None or ferias.empty:
        return set()
    datas = set()
    for linha in ferias.itertuples(index=False):
        fim = pd.Timestamp(linha.fim) - pd.Timedelta(days=1)
        datas.update(pd.date_range(linha.inicio, fim, freq="D"))
    return datas


def _nota_baixo_consumo(cozinha_zero: bool, em_ferias: bool) -> str:
    """Redige leitura exploratória prudente para um bloco de consumo muito baixo."""
    pistas = []
    if cozinha_zero:
        pistas.append("cozinha a 0 kWh")
    if em_ferias:
        pistas.append("coincide com férias escolares (proxy pelo calendário)")
    if not pistas:
        return "Consumo reduzido sem pista adicional no calendário; não permite concluir o motivo."
    return "Compatível com menor ocupação (" + " e ".join(pistas) + "); não permite concluir ausência real."
