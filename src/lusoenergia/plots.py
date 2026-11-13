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
    """Desenha consumo horário médio com eixo de barras iniciado em zero."""
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(perfil.index, perfil["kwh"], color="#2878b5")
    ax.set(xlabel="Hora do dia", ylabel="Energia média (kWh)", ylim=(0, None))
    return finalize_fig(fig, "Perfil médio diário", "UCI Household Power", saida)


def figura_perfil_semanal(perfil, saida: str | Path) -> Path:
    """Desenha o perfil médio por dia da semana com eixo iniciado em zero."""
    nomes = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(range(len(perfil)), perfil["kwh"], color="#54a24b")
    ax.set(xticks=range(len(perfil)), xticklabels=nomes[:len(perfil)],
           ylabel="Energia média diária (kWh)", ylim=(0, None))
    return finalize_fig(fig, "Perfil médio semanal", "UCI Household Power", saida)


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


def figura_serie_lacunas(df, min_cobertura: float, falha_medicao_min: int,
                         saida: str | Path) -> Path:
    """Desenha energia diária e sombreia dias abaixo da cobertura mínima."""
    from lusoenergia.agg import diario
    dados = diario(df, min_cobertura, falha_medicao_min)
    fig, ax = plt.subplots(figsize=(14, 4))
    ax.plot(dados.index, dados["kwh"], color="#2878b5", linewidth=0.8)
    for dia in dados.index[dados["cobertura"] < min_cobertura]:
        ax.axvspan(dia, dia + pd.Timedelta(days=1), color="grey", alpha=0.35)
    ax.set(xlabel="Data", ylabel="Energia (kWh/dia)", ylim=(0, None))
    return finalize_fig(fig, "Série diária; dias de cobertura baixa a cinzento", "UCI Household Power", saida)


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
    """Desenha sinais A/B/C para discussão de drift, sem declarar causas."""
    fig, ax = plt.subplots(figsize=(12, 4))
    for coluna in ("A", "B", "C"):
        ax.plot(sinais.index, sinais[coluna], label=coluna, linewidth=0.8)
    ax.set(xlabel="Data", ylabel="Energia/resíduo (kWh)")
    ax.legend(title="Sinal")
    return finalize_fig(fig, "Sinais de drift A/B/C", "UCI Household Power", saida)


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
