"""Funções comuns para guardar figuras do projecto."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def finalize_fig(fig, titulo: str, fonte: str, saida: str | Path) -> Path:
    """Aplica título e fonte e grava uma figura num caminho do repositório."""
    destino = Path(saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.suptitle(titulo)
    fig.text(0.01, 0.01, f"Fonte: {fonte}", ha="left", fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    return destino


def heatmap_missing(df, saida: str | Path) -> Path:
    """Cria mapa diário de missing por variável e guarda via finalize_fig."""
    diario = df.isna().resample("D").mean().T * 100
    fig, ax = plt.subplots(figsize=(14, 4))
    imagem = ax.imshow(diario, aspect="auto", interpolation="nearest", cmap="magma")
    ax.set_yticks(range(len(diario.index)), labels=diario.index)
    ax.set_xlabel("Dia da janela (ordem cronológica)")
    ax.set_ylabel("Variável")
    fig.colorbar(imagem, ax=ax, label="Missing (%)")
    return finalize_fig(fig, "Missing diário por variável", "UCI Household Power", saida)


def figura_perfil_diario(perfil, saida: str | Path) -> Path:
    """Desenha consumo horário médio com linha da mediana para comparação."""
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(perfil.index, perfil["kwh"], color="#0f5c4d", alpha=0.9, label="Média por hora")
    mediana = float(perfil["kwh"].median())
    ax.axhline(mediana, color="#d97706", linestyle="--", linewidth=1.6, label=f"Mediana ({mediana:.2f} kWh)")
    ax.set(xlabel="Hora do dia", ylabel="Energia média (kWh)", ylim=(0, None))
    ax.legend(frameon=False)
    return finalize_fig(fig, "Perfil médio diário vs. mediana", "UCI Household Power", saida)


def figura_perfil_semanal(perfil, saida: str | Path) -> Path:
    """Desenha o perfil médio por dia da semana com linha da mediana."""
    nomes = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    fig, ax = plt.subplots(figsize=(8.5, 4))
    ax.bar(range(len(perfil)), perfil["kwh"], color="#0f5c4d", alpha=0.9, label="Média por dia")
    mediana = float(perfil["kwh"].median())
    ax.axhline(mediana, color="#d97706", linestyle="--", linewidth=1.6, label=f"Mediana ({mediana:.1f} kWh)")
    ax.set(xticks=range(len(perfil)), xticklabels=nomes[:len(perfil)],
           ylabel="Energia média diária (kWh)", ylim=(0, None))
    ax.legend(frameon=False)
    return finalize_fig(fig, "Perfil médio semanal vs. mediana", "UCI Household Power", saida)


def figura_meses(df, min_cobertura: float, falha_medicao_min: int,
                 saida: str | Path) -> Path:
    """Desenha small multiples do consumo diário, um painel por mês."""
    from lusoenergia.agg import diario as agregar_diario
    diario = agregar_diario(df, min_cobertura, falha_medicao_min)["kwh"]
    meses = list(diario.groupby(diario.index.to_period("M")))
    colunas = 3
    linhas = (len(meses) + colunas - 1) // colunas
    fig, eixos = plt.subplots(linhas, colunas, figsize=(14, 3 * linhas), squeeze=False)
    for ax, (mes, valores) in zip(eixos.flat, meses):
        ax.plot(valores.index.day, valores.values, color="#2878b5")
        ax.set(title=str(mes), xlabel="Dia", ylabel="kWh/dia")
        ax.set_ylim(bottom=0)
    for ax in list(eixos.flat)[len(meses):]:
        ax.set_visible(False)
    return finalize_fig(fig, "Consumo diário por mês", "UCI Household Power", saida)


_ESTACOES_MAP = {
    12: ("Inverno", "#93c5fd"), 1: ("Inverno", "#93c5fd"), 2: ("Inverno", "#93c5fd"),
    3: ("Primavera", "#6ee7b7"), 4: ("Primavera", "#6ee7b7"), 5: ("Primavera", "#6ee7b7"),
    6: ("Verão", "#fde047"), 7: ("Verão", "#fde047"), 8: ("Verão", "#fde047"),
    9: ("Outono", "#fdba74"), 10: ("Outono", "#fdba74"), 11: ("Outono", "#fdba74"),
}


def _pintar_estacoes(ax, inicio, fim):
    """Pinta as 4 estações no fundo do gráfico com legenda única."""
    vistos = set()
    meses = pd.date_range(pd.Timestamp(inicio).to_period("M").to_timestamp(), fim, freq="MS")
    for m in meses:
        nome, cor = _ESTACOES_MAP[m.month]
        m_fim = min(pd.Timestamp(fim), m + pd.offsets.MonthEnd(1) + pd.Timedelta(days=1))
        lbl = nome if nome not in vistos else None
        vistos.add(nome)
        ax.axvspan(m, m_fim, color=cor, alpha=0.45, zorder=0, label=lbl)


def figura_serie_lacunas(df, min_cobertura: float, falha_medicao_min: int,
                         saida: str | Path) -> Path:
    """Desenha energia diária com 4 estações no fundo, falhas e etiquetas."""
    from lusoenergia.agg import diario
    dados = diario(df, min_cobertura, falha_medicao_min)
    fig, ax = plt.subplots(figsize=(13, 4.4))
    _pintar_estacoes(ax, dados.index.min(), dados.index.max())
    ax.plot(dados.index, dados["kwh"], color="#1d4ed8", linewidth=1.1, label="Consumo diário válido", zorder=2)
    falhas = dados.index[dados["cobertura"] < min_cobertura]
    for i, dia in enumerate(falhas):
        ax.axvspan(dia, dia + pd.Timedelta(days=1), color="#dc2626", alpha=0.45, zorder=3,
                   label="Falha de medição" if i == 0 else None)
    validos = dados["kwh"].dropna()
    if not validos.empty and len(falhas):
        ax.annotate("Falha longa excluída\n(Abril 2007: 3.723 min)", xy=(falhas[0], float(validos.median())),
                    xytext=(16, 18), textcoords="offset points", fontsize=8, color="#991b1b", fontweight="bold",
                    arrowprops={"arrowstyle": "->", "color": "#dc2626", "lw": 1})
    ax.set(xlabel="Data", ylabel="Energia (kWh/dia)", ylim=(0, None))
    ax.legend(loc="upper right", ncol=3, fontsize=8, frameon=True, facecolor="#ffffff")
    return finalize_fig(fig, "Consumo diário, 4 estações no fundo e falhas excluídas", "UCI Household Power", saida)


def figura_pca(scores, saida: str | Path) -> Path:
    """Desenha scores PCA coloridos por dia útil/fim de semana."""
    fim_semana = scores.index.dayofweek >= 5
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(scores.pc1, scores.pc2, c=fim_semana, cmap="coolwarm", alpha=0.65)
    ax.set(xlabel="PC1", ylabel="PC2")
    return finalize_fig(fig, "PCA dos perfis horários", "UCI Household Power", saida)


def figura_tsne(coordenadas, saida: str | Path) -> Path:
    """Desenha uma projeção t-SNE sem sugerir leitura de distâncias."""
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(coordenadas.tsne1, coordenadas.tsne2, alpha=0.65, s=18)
    ax.set(xlabel="Eixo t-SNE 1", ylabel="Eixo t-SNE 2")
    return finalize_fig(fig, "t-SNE — interpretar apenas vizinhanças locais", "UCI Household Power", saida)


def figura_replay(resultados: pd.DataFrame, saida: str | Path) -> Path:
    """Compara Welford, janela móvel e EWMA num replay minuto a minuto."""
    fig, ax = plt.subplots(figsize=(12, 4))
    for coluna in ("mean", "janela_mean", "ewma"):
        ax.plot(resultados.index, resultados[coluna], label=coluna)
    ax.set(xlabel="Minuto", ylabel="Potência (kW)")
    ax.legend()
    return finalize_fig(fig, "Replay de estatísticas incrementais", "UCI Household Power", saida)


def figura_sinais_fluxo(sinais: pd.DataFrame, saida: str | Path) -> Path:
    """Desenha série diária simples sobre as 4 estações com desvios destacados."""
    serie = sinais["A"].dropna()
    fig, ax = plt.subplots(figsize=(12.5, 4.2))
    if not serie.empty:
        _pintar_estacoes(ax, serie.index.min(), serie.index.max())
        media7 = serie.shift(1).rolling(7, min_periods=1).mean()
        std7 = serie.shift(1).rolling(7, min_periods=2).std().fillna(0)
        ax.fill_between(serie.index, (media7 - 1.25 * std7).clip(lower=0), media7 + 1.25 * std7,
                        color="#2563eb", alpha=0.14, label="Faixa normal (±1,25)", zorder=2)
        ax.plot(serie.index, serie, color="#0f172a", linewidth=1.0, label="Consumo diário", zorder=3)
        z = (serie - media7).div(std7.replace(0, float("nan")))
        excesso = serie[z >= 1.25]
        minimo = serie[z <= -1.25]
        if not excesso.empty:
            ax.scatter(excesso.index, excesso, color="#ea580c", s=22, zorder=4, label="Alarme excesso (z ≥ +1,25)")
        if not minimo.empty:
            ax.scatter(minimo.index, minimo, color="#dc2626", s=22, zorder=4, label="Alarme mínimo (z ≤ −1,25)")
    ax.set(xlabel="Data", ylabel="Energia (kWh/dia)", ylim=(0, None))
    ax.legend(loc="upper right", ncol=3, fontsize=8, frameon=True, facecolor="#ffffff")
    return finalize_fig(fig, "Monitorização diária: faixa normal, excessos, mínimos e estações", "UCI Household Power", saida)


def figura_sintese_resultados(resultado: dict, saida: str | Path) -> Path:
    """Resume qualidade, perfil, erro temporal e grelha a partir do ledger JSON."""
    dados = resultado["dados"]
    p1, p2, p3, p4 = (dados[k] for k in ("p1_qualidade", "p2_perfis", "p3_previsao", "p4_fluxo"))
    fig, eixos = plt.subplots(2, 2, figsize=(12, 7))
    eixos[0, 0].axis("off")
    eixos[0, 0].set_title("Qualidade")
    eixos[0, 0].text(0.08, 0.63, f"Missing: {p1['kpis']['missing_pct']:.3f}%", fontsize=14)
    eixos[0, 0].text(0.08, 0.38, f"Dias sem leituras: {p1['kpis']['dias_sem_leituras']}", fontsize=12)
    perfil = pd.DataFrame(p2["perfil_diario"])
    eixos[0, 1].plot(perfil["hora"], perfil["kwh"], color="#28775f")
    eixos[0, 1].set(title="Perfil horário médio", xlabel="Hora", ylabel="kWh", ylim=(0, None))
    metricas = pd.DataFrame(p3["mae_por_dobra"]).groupby("modelo").mae.mean()
    eixos[1, 0].bar(metricas.index, metricas.values, color="#d7864e")
    eixos[1, 0].tick_params(axis="x", labelrotation=20)
    eixos[1, 0].set(title="MAE médio por modelo", ylabel="kWh/dia", ylim=(0, None))
    escolhido = next(r for r in p4["grelha_alarmes"] if r["selecionado"])
    eixos[1, 1].axis("off")
    eixos[1, 1].set_title("Par selecionado na grelha")
    eixos[1, 1].text(0.08, 0.63, f"Falsos alarmes: {escolhido['fa']:.2f}/mês", fontsize=13)
    eixos[1, 1].text(0.08, 0.38, f"Recall sintético: {escolhido['recall']:.3f}", fontsize=13)
    return finalize_fig(fig, "Síntese da análise LusoEnergia", "Resultados calculados em results/resultados.json", saida)


def figura_top_variaveis(top_vars: list[dict], saida: str | Path, n: int = 5) -> Path:
    """Desenha as n variáveis com maior efeito médio e significado nas etiquetas."""
    itens = list(reversed(top_vars[:n]))
    nomes = [r["nome"] for r in itens]
    valores = [r["efeito_abs"] for r in itens]
    cores = ["#0f5c4d" if r["direcao"] == "aumenta" else "#d97706" for r in itens]
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    barras = ax.barh(nomes, valores, color=cores, height=0.56)
    for barra, item in zip(barras, itens):
        acao = "sobe previsão" if item["direcao"] == "aumenta" else "reduz previsão"
        sinal = "+" if item["direcao"] == "aumenta" else "−"
        ax.text(barra.get_width() + 0.08, barra.get_y() + barra.get_height() / 2,
                f"{sinal}{item['efeito_abs']:.2f} kWh/dp ({acao})", va="center", fontsize=8.5)
    ax.set(xlabel="Impacto absoluto médio por desvio-padrão (kWh/dia)", xlim=(0, max(valores, default=1) * 1.48))
    return finalize_fig(fig, f"Top {len(itens)} pistas com maior impacto na previsão", "Modelo Ridge com TimeSeriesSplit", saida)


def figura_missing_mensal(df, saida: str | Path) -> Path:
    """Desenha barras mensais limpas da percentagem de leituras em falta."""
    mensal = df["Global_active_power"].isna().resample("ME").mean().mul(100)
    labels = [p.strftime("%m/%y") for p in mensal.index]
    cores = ["#dc2626" if v >= 2.0 else "#d97706" if v >= 0.5 else "#0f5c4d" for v in mensal.values]
    fig, ax = plt.subplots(figsize=(11, 3.8))
    barras = ax.bar(labels, mensal.values, color=cores, width=0.65)
    for barra, val in zip(barras, mensal.values):
        if val >= 0.2:
            ax.text(barra.get_x() + barra.get_width() / 2, val + 0.15, f"{val:.1f}%", ha="center", fontsize=8)
    ax.set(xlabel="Mês", ylabel="Leituras em falta (%)", ylim=(0, max(mensal.max() * 1.2, 1.0)))
    ax.tick_params(axis="x", labelrotation=30)
    return finalize_fig(fig, "Leituras em falta por mês (%)", "UCI Household Power", saida)


def figura_consumo_mensal(diario: pd.DataFrame, saida: str | Path) -> Path:
    """Desenha barras mensais com fundo das 4 estações, etiquetas e mediana."""
    mensal = diario["kwh"].resample("ME").mean().dropna()
    labels = [p.strftime("%m/%y") for p in mensal.index]
    mediana = float(mensal.median()) if not mensal.empty else 0.0
    fig, ax = plt.subplots(figsize=(12, 4.4))
    vistos = set()
    for i, (ts, val) in enumerate(mensal.items()):
        nome, cor_bg = _ESTACOES_MAP[ts.month]
        lbl = nome if nome not in vistos else None
        vistos.add(nome)
        ax.axvspan(i - 0.5, i + 0.5, color=cor_bg, alpha=0.48, zorder=0, label=lbl)
    barras = ax.bar(range(len(mensal)), mensal.values, color="#1e3a8a", width=0.58, zorder=2, label="Média diária")
    for barra, val in zip(barras, mensal.values):
        ax.text(barra.get_x() + barra.get_width() / 2, val + 0.6, f"{val:.1f}", ha="center", fontsize=8, fontweight="bold", color="#0f172a")
    ax.axhline(mediana, color="#0f172a", linestyle="--", linewidth=1.4, zorder=3, label=f"Mediana ({mediana:.1f} kWh)")
    ax.set(xticks=range(len(mensal)), xticklabels=labels, xlabel="Mês (mês/ano)", ylabel="Energia média (kWh/dia)",
           xlim=(-0.5, max(len(mensal) - 0.5, 0.5)), ylim=(0, max(mensal.max() * 1.18, 1.0)))
    ax.tick_params(axis="x", labelrotation=25)
    ax.legend(loc="upper right", ncol=3, fontsize=8, frameon=True, facecolor="#ffffff")
    return finalize_fig(fig, "Consumo médio diário por mês e 4 estações", "UCI Household Power", saida)
