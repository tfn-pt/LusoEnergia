"""Funções comuns para desenhar e guardar as figuras do projecto.

Regra de escrita: título = a ideia principal numa frase curta; subtítulo = "Como ler"
em linguagem que uma pessoa de 12 anos entenda, sem perder os termos técnicos necessários.
"""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
from lusoenergia.patterns import CORES_ESTACAO, estacao, faixas_estacoes

NOMES_VARIAVEIS = {
    "Global_active_power": "Potência ativa (kW)",
    "Global_reactive_power": "Potência reativa (kW)",
    "Voltage": "Tensão (V)",
    "Global_intensity": "Intensidade (A)",
    "Sub_metering_1": "Cozinha (Wh)",
    "Sub_metering_2": "Lavandaria (Wh)",
    "Sub_metering_3": "Termoacumulador/AC (Wh)",
}
MESES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
CORES_FALHA = ["#e7efe9", "#f3d36b", "#f08c2e", "#c2410c", "#7f1d1d"]
ROTULOS_FALHA = ["sem falhas", "1–5 min", "6 min a 6 h", "mais de 6 h", "dia inteiro sem leituras"]


def finalize_fig(fig, titulo: str, fonte: str, saida: str | Path,
                 subtitulo: str | None = None) -> Path:
    """Aplica título, subtítulo "Como ler" opcional e fonte, e grava a figura."""
    destino = Path(saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    altura = fig.get_figheight()
    fig.suptitle(titulo, fontsize=13, fontweight="bold", y=0.995)
    topo = 0.995 - 0.45 / altura
    if subtitulo:
        y_sub = 0.995 - 0.36 / altura
        fig.text(0.5, y_sub, subtitulo, ha="center", va="top", fontsize=9.5, color="#33473f", wrap=True)
        topo = y_sub - 0.4 / altura
    fig.text(0.01, 0.005, f"Fonte: {fonte}", ha="left", fontsize=8, color="#4a6059")
    fig.tight_layout(rect=(0, 0.03, 1, topo))
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return destino


def _sombrear_estacoes(ax, inicio, fim, rotular: bool = True) -> None:
    """Pinta faixas suaves por estação (proxy pelo calendário) num eixo temporal."""
    for faixa in faixas_estacoes(str(pd.Timestamp(inicio).date()), str(pd.Timestamp(fim).date())):
        a, b = pd.Timestamp(faixa["inicio"]), pd.Timestamp(faixa["fim"])
        ax.axvspan(a, b, color=faixa["cor"], alpha=0.09, linewidth=0, zorder=0)
        if rotular:
            texto = faixa["rotulo"] if (b - a).days >= 45 else faixa["estacao"][:3] + "."
            ax.text(a + (b - a) / 2, 0.985, texto, transform=ax.get_xaxis_transform(),
                    ha="center", va="top", fontsize=7.5, color=faixa["cor"], fontweight="bold")


def _sombrear_meses(ax, meses: list[str]) -> None:
    """Pinta o fundo de cada barra mensal com a cor da estação desse mês."""
    for i, mes in enumerate(meses):
        cor = CORES_ESTACAO[estacao([f"{mes}-01"]).iloc[0]]
        ax.axvspan(i - 0.5, i + 0.5, color=cor, alpha=0.09, linewidth=0, zorder=0)


def _rotulo_mes(periodo: pd.Period, com_estacao: bool = True) -> str:
    """Escreve um mês como 'abr 2007 · primavera'."""
    texto = f"{MESES_PT[periodo.month - 1]} {periodo.year}"
    return f"{texto} · {estacao([periodo.start_time]).iloc[0]}" if com_estacao else texto


def classe_falha(minutos: float) -> int:
    """Classe de cor de um dia pelos minutos sem leitura: 0 nada, 1 ≤5, 2 ≤360, 3 <1440, 4 dia todo."""
    return 0 if minutos <= 0 else 1 if minutos <= 5 else 2 if minutos <= 360 else 3 if minutos < 1440 else 4


def _matriz_calendario(minutos: pd.Series) -> tuple[np.ndarray, list[pd.Period]]:
    """Organiza minutos sem leitura por dia numa grelha mês × dia (1–31), em classes 0–4."""
    meses = sorted(minutos.index.to_period("M").unique())
    grelha = np.full((len(meses), 31), np.nan)
    for dia, valor in minutos.items():
        grelha[meses.index(dia.to_period("M")), dia.day - 1] = classe_falha(valor)
    return grelha, meses


def _painel_calendario(ax, minutos: pd.Series) -> None:
    """Desenha o calendário de falhas: uma linha por mês, uma coluna por dia."""
    grelha, meses = _matriz_calendario(minutos)
    cmap = ListedColormap(CORES_FALHA)
    cmap.set_bad("#ffffff")
    ax.imshow(np.ma.masked_invalid(grelha), aspect="auto", cmap=cmap,
              norm=BoundaryNorm(np.arange(-0.5, 5.5), cmap.N), interpolation="nearest")
    for dia, valor in minutos[minutos.gt(0)].items():
        texto = "todo" if valor >= 1440 else str(int(valor))
        ax.text(dia.day - 1, meses.index(dia.to_period("M")), texto, ha="center", va="center",
                fontsize=6.5, color="white" if valor > 360 else "#1f2937", fontweight="bold")
    ax.set_xticks(range(31), [str(d) for d in range(1, 32)], fontsize=7)
    ax.set_yticks(range(len(meses)), [_rotulo_mes(m) for m in meses], fontsize=7.5)
    for rotulo, mes in zip(ax.get_yticklabels(), meses):
        rotulo.set_color(CORES_ESTACAO[estacao([mes.start_time]).iloc[0]])
    ax.set_xticks(np.arange(-0.5, 31), minor=True)
    ax.set_yticks(np.arange(-0.5, len(meses)), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="minor", length=0)
    ax.set(xlabel="Dia do mês (cada quadrado é um dia; o número = minutos sem leitura)")
    ax.legend(handles=[Patch(color=c, label=r) for c, r in zip(CORES_FALHA, ROTULOS_FALHA)],
              ncol=5, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.09), frameon=False)


def _painel_minutos(ax, minutos: pd.Series) -> None:
    """Barras de minutos sem leitura por dia (escala log), com estações ao fundo."""
    falhas = minutos[minutos.gt(0)]
    fim = minutos.index.max() + pd.Timedelta(days=1)
    _sombrear_estacoes(ax, minutos.index.min(), fim)
    ax.bar(falhas.index, falhas.values, width=1.6, zorder=2,
           color=[CORES_FALHA[classe_falha(v)] for v in falhas])
    ax.set_yscale("log")
    ax.set(ylim=(0.7, 4000), xlim=(minutos.index.min(), fim),
           ylabel="Minutos sem leitura\n(escala log: 1, 10, 100, 1000)")
    if len(falhas):
        pico = falhas.idxmax()
        ax.annotate(f"pior dia: {pico.strftime('%d/%m/%Y')}\n({int(falhas.max())} min)",
                    (pico, falhas.max()), xytext=(25, -8), textcoords="offset points",
                    fontsize=7.5, arrowprops={"arrowstyle": "-", "color": "#7f1d1d"})
    ax.grid(axis="y", linestyle=":", alpha=0.4)


def _painel_variaveis(ax, df: pd.DataFrame) -> None:
    """Barras horizontais com a % de minutos em falta de cada variável."""
    from lusoenergia.quality import variaveis_falham_juntas
    pct = df.isna().mean().mul(100)
    nomes = [NOMES_VARIAVEIS.get(c, c) for c in pct.index]
    ax.barh(nomes[::-1], pct.values[::-1], color="#c2410c")
    for i, valor in enumerate(pct.values[::-1]):
        ax.text(valor, i, f" {valor:.2f}%", va="center", fontsize=7.5)
    ax.set(xlabel="% de minutos em falta", xlim=(0, max(1.0, pct.max() * 1.45)))
    ax.tick_params(axis="y", labelsize=7.5)
    juntas = variaveis_falham_juntas(df) and df.shape[1] > 1
    ax.set_title("Todas as variáveis falham ao mesmo tempo" if juntas else "Falhas por variável",
                 fontsize=9)


def heatmap_missing(df, saida: str | Path) -> Path:
    """Desenha o calendário diário de leituras em falta, por variável e por dia."""
    from lusoenergia.quality import missing_calendario
    minutos = missing_calendario(df)["min_em_falta"]
    fig = plt.figure(figsize=(14, 11))
    grade = fig.add_gridspec(2, 3, height_ratios=[2.4, 1.0])
    _painel_calendario(fig.add_subplot(grade[0, :]), minutos)
    _painel_minutos(fig.add_subplot(grade[1, :2]), minutos)
    _painel_variaveis(fig.add_subplot(grade[1, 2]), df)
    vazios = int(minutos.ge(1440).sum())
    return finalize_fig(
        fig, "Quase todos os dias estão completos; as falhas juntam-se no fim de abril de 2007 "
             f"({vazios} dia{'s' if vazios != 1 else ''} sem nenhuma leitura)",
        "UCI Household Power (uma habitação, leituras ao minuto)", saida,
        subtitulo="Como ler: cada quadrado é um dia. Verde-claro = o contador registou todos os minutos; "
                  "amarelo → vermelho-escuro = cada vez mais minutos sem leitura (o número diz quantos). "
                  "Em baixo: os mesmos dias numa linha do tempo, com as estações ao fundo.")


def figura_perfil_diario(perfil, saida: str | Path) -> Path:
    """Desenha consumo horário médio com eixo de barras iniciado em zero."""
    fig, ax = plt.subplots(figsize=(10, 4.4))
    pico_h = int(perfil["kwh"].idxmax())
    cores = ["#d97706" if h == pico_h else "#28775f" for h in perfil.index]
    ax.bar(perfil.index, perfil["kwh"], color=cores)
    ax.set(xlabel="Hora do dia (00h = meia-noite)", ylabel="Energia média (kWh em cada hora)",
           ylim=(0, None))
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    return finalize_fig(
        fig, f"A casa gasta mais energia por volta das {pico_h:02d}h ({perfil['kwh'].max():.2f} kWh nessa hora)",
        "UCI Household Power (dias com cobertura ≥ 80%)", saida,
        subtitulo="Como ler: cada barra é uma hora do dia; quanto mais alta, mais energia a casa gasta, em média, "
                  "nessa hora. Laranja = a hora com mais consumo. 1 kWh ≈ um aquecedor de 1000 W ligado 1 hora.")


def figura_perfil_semanal(perfil, saida: str | Path) -> Path:
    """Desenha o perfil médio por dia da semana com eixo iniciado em zero."""
    nomes = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    cores = ["#d97706" if i >= 5 else "#28775f" for i in range(len(perfil))]
    ax.bar(range(len(perfil)), perfil["kwh"], color=cores)
    ax.set(xticks=range(len(perfil)), xticklabels=nomes[:len(perfil)],
           ylabel="Energia média por dia (kWh/dia)", ylim=(0, None))
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    return finalize_fig(
        fig, "Ao sábado e ao domingo a casa gasta mais energia do que nos dias úteis",
        "UCI Household Power (dias válidos)", saida,
        subtitulo="Como ler: cada barra é a média de um dia da semana. Laranja = fim de semana. "
                  "O eixo começa em zero, por isso o tamanho das barras pode comparar-se diretamente.")


def figura_horario_tipo_dia(perfil_tipo: pd.DataFrame, saida: str | Path) -> Path:
    """Compara o ritmo horário entre dias úteis e fins de semana."""
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.plot(perfil_tipo["hora"], perfil_tipo["dia_util"], marker="o", ms=4,
            color="#28775f", linewidth=2, label="Dia útil (seg–sex)")
    ax.plot(perfil_tipo["hora"], perfil_tipo["fim_de_semana"], marker="s", ms=4,
            color="#d97706", linewidth=2, label="Fim de semana (sáb–dom)")
    ax.set(xlabel="Hora do dia (00h = meia-noite)", ylabel="Energia média (kWh em cada hora)",
           xticks=range(0, 24, 2), ylim=(0, None))
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    ax.legend()
    return finalize_fig(
        fig, "Nos dias úteis o pico é cedo (07h); ao fim de semana gasta-se mais à hora de almoço e à tarde",
        "UCI Household Power (dias válidos)", saida,
        subtitulo="Como ler: duas linhas, uma para os dias úteis (verde) e outra para o fim de semana (laranja). "
                  "Onde a laranja está acima, gasta-se mais ao fim de semana nessa hora.")


def figura_submedicoes_mensal(reparticao: dict, saida: str | Path) -> Path:
    """Desenha evolução mensal empilhada das 3 submedições e do resto não submedido."""
    df_m = pd.DataFrame(reparticao["mensal"])
    fig, ax = plt.subplots(figsize=(12, 4.8))
    x = range(len(df_m))
    _sombrear_meses(ax, df_m["mes"].tolist())
    base = pd.Series(0.0, index=df_m.index)
    series = [("aquecimento_kwh", "Termoacumulador e AC (S3)", "#d97706"),
              ("lavandaria_kwh", "Lavandaria/frigorífico (S2)", "#0e7c86"),
              ("cozinha_kwh", "Cozinha (S1)", "#6940a5"),
              ("resto_kwh", "Resto não submedido", "#94a3b8")]
    for col, label, cor in series:
        ax.bar(x, df_m[col], bottom=base, label=label, color=cor, zorder=2)
        base = base + df_m[col]
    rotulos = [_rotulo_mes(pd.Period(m, "M")).replace(" · ", "\n") for m in df_m["mes"]]
    ax.set(xticks=list(x), ylabel="Energia média por dia (kWh/dia)", ylim=(0, base.max() * 1.3))
    ax.set_xticklabels(rotulos, fontsize=7)
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    ax.legend(ncol=4, fontsize=8, loc="upper left", frameon=False)
    return finalize_fig(
        fig, "Mais de metade da energia não passa pelas 3 submedições; o termoacumulador/AC sobe nos meses frios",
        "UCI Household Power (18 meses; uma habitação)", saida,
        subtitulo="Como ler: cada barra é um mês, dividida pelas partes da casa medidas em separado. A cor de fundo indica "
                  "a estação (pelo calendário). 18 meses não chegam para concluir um padrão anual que se repita.")


def figura_meses(df, min_cobertura: float, falha_medicao_min: int,
                 saida: str | Path) -> Path:
    """Desenha small multiples do consumo diário, um painel por mês, com a estação no título."""
    from lusoenergia.agg import diario as agregar_diario
    diario = agregar_diario(df, min_cobertura, falha_medicao_min)["kwh"]
    meses = list(diario.groupby(diario.index.to_period("M")))
    colunas = 3
    linhas = (len(meses) + colunas - 1) // colunas
    fig, eixos = plt.subplots(linhas, colunas, figsize=(14, 2.6 * linhas), squeeze=False,
                              sharey=True)
    for ax, (mes, valores) in zip(eixos.flat, meses):
        cor = CORES_ESTACAO[estacao([mes.start_time]).iloc[0]]
        ax.plot(valores.index.day, valores.values, color=cor, linewidth=1.4)
        ax.set_title(_rotulo_mes(mes), fontsize=9, color=cor, fontweight="bold")
        ax.set(xlabel="Dia do mês", ylabel="kWh/dia", xlim=(1, 31))
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", linestyle=":", alpha=0.3)
    for ax in list(eixos.flat)[len(meses):]:
        ax.set_visible(False)
    return finalize_fig(
        fig, "Consumo de cada dia, mês a mês: os meses frios ficam mais altos",
        "UCI Household Power (uma habitação; dias com cobertura < 80% ficam em branco)", saida,
        subtitulo="Como ler: um quadradinho por mês, todos com a mesma escala vertical. A cor e o título dizem a estação "
                  "(azul = inverno, verde = primavera, amarelo = verão, castanho = outono). "
                  "Só há 18 meses: não permite concluir um ciclo que se repita todos os anos.")


def figura_serie_lacunas(df, min_cobertura: float, falha_medicao_min: int,
                         saida: str | Path) -> Path:
    """Desenha energia diária com estações ao fundo e dias sem cobertura a vermelho."""
    from lusoenergia.agg import diario
    dados = diario(df, min_cobertura, falha_medicao_min)
    fim = dados.index.max() + pd.Timedelta(days=1)
    fig, ax = plt.subplots(figsize=(14, 4.6))
    _sombrear_estacoes(ax, dados.index.min(), fim)
    ax.plot(dados.index, dados["kwh"], color="#172d27", linewidth=0.9, zorder=2)
    for dia in dados.index[dados["cobertura"] < min_cobertura]:
        ax.axvspan(dia, dia + pd.Timedelta(days=1), color="#dc2626", alpha=0.45, zorder=1)
    ax.set(xlabel="Data", ylabel="Energia (kWh por dia)", xlim=(dados.index.min(), fim),
           ylim=(0, max(1.0, float(dados["kwh"].max())) * 1.15))
    ax.grid(axis="y", linestyle=":", alpha=0.3)
    return finalize_fig(
        fig, "Consumo de cada dia ao longo de 18 meses: mais alto no inverno, mais baixo no verão",
        "UCI Household Power (falhas nunca tratadas como consumo zero)", saida,
        subtitulo="Como ler: a linha é a energia gasta em cada dia. Fundo colorido = estação do ano (pelo calendário). "
                  "Faixas vermelhas = dias com menos de 80% dos minutos medidos, deixados de fora das médias.")


def rotulo_eixo_pca(leitura: dict | None, nome: str) -> str:
    """Escreve o rótulo de um eixo PCA a partir da leitura dos loadings (ou só o nome)."""
    if not leitura:
        return nome
    mais = ", ".join(f"{h:02d}h" for h in leitura["horas_mais"])
    menos = ", ".join(f"{h:02d}h" for h in leitura["horas_menos"])
    return f"{nome} ({leitura['variancia_pct']:.1f}%) → alto: mais {mais}; menos {menos}"


def figura_pca(scores, saida: str | Path, leituras: list[dict] | None = None) -> Path:
    """Desenha os dias no plano PC1 × PC2, coloridos por tipo de dia e por estação."""
    leituras = leituras or [None, None]
    fim_semana = scores.index.dayofweek >= 5
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), sharex=True, sharey=True)
    ax1.scatter(scores.loc[~fim_semana, "pc1"], scores.loc[~fim_semana, "pc2"],
                color="#28775f", alpha=0.55, label="Dia útil", s=20)
    ax1.scatter(scores.loc[fim_semana, "pc1"], scores.loc[fim_semana, "pc2"],
                color="#d97706", alpha=0.8, label="Fim de semana", s=24)
    ax1.set_title("Cor = tipo de dia", fontsize=10)
    estacoes = estacao(scores.index).to_numpy()
    for nome, cor in CORES_ESTACAO.items():
        sel = estacoes == nome
        ax2.scatter(scores.loc[sel, "pc1"], scores.loc[sel, "pc2"], color=cor, alpha=0.7,
                    label=nome, s=20)
    ax2.set_title("Cor = estação do ano (calendário)", fontsize=10)
    for ax in (ax1, ax2):
        ax.axhline(0, color="#94a3b8", linewidth=0.7)
        ax.axvline(0, color="#94a3b8", linewidth=0.7)
        ax.set(xlabel=rotulo_eixo_pca(leituras[0], "PC1"),
               ylabel=rotulo_eixo_pca(leituras[1], "PC2"))
        ax.legend(fontsize=8)
        ax.grid(linestyle=":", alpha=0.3)
    return finalize_fig(
        fig, "Mapa PCA dos dias: dias úteis e fins de semana separam-se só em parte; as estações misturam-se",
        "UCI Household Power (perfis de 24 h normalizados; PCA linear)", saida,
        subtitulo="Como ler: cada ponto é um dia. Dois dias perto um do outro tiveram uma forma de consumo ao longo das 24 h "
                  "parecida. Aqui os eixos têm significado (ver figura dos loadings). A separação é só parcial.")


def figura_pca_loadings(leituras: list[dict], saida: str | Path) -> Path:
    """Explica PC1 e PC2 com barras dos loadings por hora e frases 'alto/baixo'."""
    fig, eixos = plt.subplots(len(leituras), 1, figsize=(11, 3.6 * len(leituras)), squeeze=False)
    for ax, item in zip(eixos.flat, leituras):
        pesos = np.array(item["loadings"])
        ax.bar(range(24), pesos, color=np.where(pesos >= 0, "#28775f", "#d97706"))
        ax.axhline(0, color="#172d27", linewidth=0.8)
        ax.set(xticks=range(24), ylabel="Peso da hora (loading)")
        ax.set_xticklabels([f"{h:02d}h" for h in range(24)], fontsize=7.5)
        ax.set_title(f"{item['pc']} · explica {item['variancia_pct']:.1f}% das diferenças entre dias",
                     fontsize=10.5, fontweight="bold", loc="left")
        ax.text(0.01, -0.2, f"{item['pc']} alto (verde): {item['alto']}\n"
                f"{item['pc']} baixo (laranja): {item['baixo']}", transform=ax.transAxes,
                fontsize=8.5, va="top", color="#172d27")
        ax.grid(axis="y", linestyle=":", alpha=0.35)
    return finalize_fig(
        fig, "O que querem dizer PC1 e PC2? Cada um compara umas horas do dia com outras",
        "UCI Household Power (PCA sobre perfis de 24 h normalizados)", saida,
        subtitulo="Como ler: barras verdes = horas que puxam o componente para cima; laranja = horas que o puxam para baixo. "
                  "O sinal (+/−) é arbitrário: o que importa é que horas ficam de lados opostos.")


def figura_tsne(coordenadas, saida: str | Path) -> Path:
    """Desenha uma projeção t-SNE com a caixa do que não se pode ler."""
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    ax.scatter(coordenadas.tsne1, coordenadas.tsne2, color="#28775f", alpha=0.65, s=18)
    ax.set(xlabel="Coordenada t-SNE 1 (sem unidade nem significado)",
           ylabel="Coordenada t-SNE 2 (sem unidade nem significado)")
    ax.text(1.02, 0.98, "O QUE NÃO SE LÊ AQUI\n\n• distâncias entre grupos\n• tamanho dos grupos\n"
            "• significado dos eixos\n• densidade dos pontos\n\nSó se lê: que dias\nficam vizinhos.",
            transform=ax.transAxes, va="top", fontsize=8.5,
            bbox={"boxstyle": "round", "facecolor": "#fff7ed", "edgecolor": "#d97706"})
    return finalize_fig(
        fig, "Mapa t-SNE: serve só para ver que dias ficam vizinhos",
        "UCI Household Power (3 seeds fixas; trustworthiness no NB02)", saida,
        subtitulo="Como ler: pontos lado a lado tiveram dias parecidos. Ao contrário do PCA, aqui os eixos e as "
                  "distâncias grandes não têm significado.")


def _eixo_limpo(ax) -> None:
    """Retira molduras desnecessárias e deixa só linhas guia leves."""
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.grid(axis="y", color="#e5e7eb", linewidth=0.8)
    ax.set_axisbelow(True)


def _rotular_fim(ax, x, y, texto: str, cor: str, dy: int = 0) -> None:
    """Escreve o nome da série no fim da linha, em vez de uma legenda."""
    ax.annotate(texto, (x, y), xytext=(6, dy), textcoords="offset points", color=cor,
                fontsize=9.5, fontweight="bold", va="center")


def figura_replay(resultados: pd.DataFrame, saida: str | Path) -> Path:
    """Replay minuto a minuto: média de 60 min em destaque, Welford e EWMA como apoio."""
    import matplotlib.dates as mdates
    fig, ax = plt.subplots(figsize=(12, 4.4))
    fim = resultados.index[-1]
    ax.plot(resultados.index, resultados["ewma"], color="#f3c58a", linewidth=0.7)
    ax.plot(resultados.index, resultados["janela_mean"], color="#28775f", linewidth=2.4)
    ax.plot(resultados.index, resultados["mean"], color="#172d27", linewidth=1.6, linestyle="--")
    _rotular_fim(ax, fim, resultados["janela_mean"].iloc[-1], "média dos últimos 60 min", "#28775f", 8)
    _rotular_fim(ax, fim, resultados["mean"].iloc[-1], "média desde o início (Welford)", "#172d27", -8)
    _rotular_fim(ax, fim, resultados["ewma"].max(), "EWMA (quase o valor de cada minuto)", "#d97706")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Hh"))
    ax.set(ylabel="Potência (kW)", ylim=(0, None), xlim=(resultados.index[0], fim))
    _eixo_limpo(ax)
    return finalize_fig(
        fig, "A média dos últimos 60 min segue o dia; a média desde o início quase não mexe",
        "UCI Household Power (replay minuto a minuto do dia completo de maior consumo)", saida,
        subtitulo="Como ler: as três médias recebem os mesmos minutos, um de cada vez. Linha verde = o que o operador veria; "
                  "laranja clara ao fundo = reage a cada aparelho que liga ou desliga.")


def figura_sinais_fluxo(sinais: pd.DataFrame, saida: str | Path) -> Path:
    """Três painéis empilhados (A, B, C), um sinal por painel, com estações ao fundo."""
    nomes = [("A", "A · consumo do dia (kWh)", "#28775f"),
             ("B", "B · diferença face ao dia típico da semana (kWh)", "#d97706"),
             ("C", "C · diferença face ao mesmo dia 7 dias antes (kWh)", "#0071e3")]
    fig, eixos = plt.subplots(3, 1, figsize=(12, 7.2), sharex=True)
    fim = sinais.index.max() + pd.Timedelta(days=1)
    for i, (ax, (col, rotulo, cor)) in enumerate(zip(eixos, nomes)):
        _sombrear_estacoes(ax, sinais.index.min(), fim, rotular=(i == 0))
        ax.plot(sinais.index, sinais[col], color=cor, linewidth=0.9, zorder=2)
        if col != "A":
            ax.axhline(0, color="#64748b", linewidth=0.8)
        ax.set_title(rotulo, loc="left", fontsize=10, color=cor, fontweight="bold")
        ax.set_xlim(sinais.index.min(), fim)
        _eixo_limpo(ax)
    return finalize_fig(
        fig, "O consumo (A) sobe e desce com as estações; B e C oscilam à volta de zero",
        "UCI Household Power (fundo = estação pelo calendário)", saida,
        subtitulo="Como ler: um sinal por painel. B e C retiram o ritmo da semana; uma mudança só é candidata a mudança "
                  "de rotina se aparecer também em B e C e durar (leitura exploratória).")


def _medias_por_dobra(metricas: pd.DataFrame, modelo: str) -> pd.DataFrame:
    """Erro médio (MAE) por dobra do modelo indicado e da referência lag-7."""
    sel = metricas[metricas["modelo"].isin([modelo, "baseline_lag"])]
    return sel.pivot_table(index="dobra", columns="modelo", values="mae", aggfunc="mean")


def figura_erro_dobras(metricas: pd.DataFrame, saida: str | Path, modelo: str = "ridge_filter") -> Path:
    """Barras lado a lado: erro da previsão vs. cópia da semana passada em cada período de teste."""
    tabela = _medias_por_dobra(metricas, modelo)
    x = np.arange(len(tabela))
    fig, ax = plt.subplots(figsize=(10, 4.4))
    for desvio, col, cor, nome in ((-0.2, "baseline_lag", "#b8c2cc", "cópia da semana passada"),
                                   (0.2, modelo, "#28775f", "previsão")):
        barras = ax.bar(x + desvio, tabela[col], width=0.38, color=cor, label=nome)
        ax.bar_label(barras, labels=[f"{v:.1f}".replace(".", ",") for v in tabela[col]], fontsize=9, padding=2)
    ganhos = int((tabela[modelo] < tabela["baseline_lag"]).sum())
    ax.set(xticks=x, ylabel="Erro médio (kWh por dia)", ylim=(0, tabela.to_numpy().max() * 1.25))
    ax.set_xticklabels([f"período {d}" for d in tabela.index])
    ax.legend(frameon=False, ncol=2, loc="upper left")
    _eixo_limpo(ax)
    return finalize_fig(
        fig, f"A previsão erra menos do que copiar a semana passada em {ganhos} de {len(tabela)} períodos",
        "TimeSeriesSplit (5 períodos por ordem temporal; só dias anteriores e calendário)", saida,
        subtitulo="Como ler: em cada período de teste, a barra verde (previsão) deve ser mais baixa do que a cinzenta. "
                  "Os períodos partilham dados de treino: não são independentes.")


def figura_delta_submedicoes(delta: pd.DataFrame, saida: str | Path) -> Path:
    """Quanto o erro sobe em cada período quando se retiram as 3 submedições."""
    fig, ax = plt.subplots(figsize=(10, 4))
    cores = ["#c2410c" if v > 0 else "#28775f" for v in delta["delta_mae"]]
    barras = ax.bar([f"período {d}" for d in delta["dobra"]], delta["delta_mae"], color=cores, width=0.55)
    ax.bar_label(barras, labels=[f"{v:+.2f}".replace(".", ",") for v in delta["delta_mae"]], fontsize=9, padding=2)
    ax.axhline(0, color="#172d27", linewidth=0.8)
    ax.set(ylabel="Erro a mais (kWh por dia)")
    _eixo_limpo(ax)
    sobe = int((delta["delta_mae"] > 0).sum())
    return finalize_fig(
        fig, f"Sem as 3 submedições, o erro sobe em {sobe} de {len(delta)} períodos "
             f"(média {delta['delta_mae'].mean():+.3f} kWh/dia)".replace(".", ","),
        "Mesmo Pipeline e mesmos períodos, com e sem cozinha, lavandaria e termoacumulador/AC", saida,
        subtitulo="Como ler: barra acima de zero = a previsão piora quando se retiram as submedições.")


def figura_sintese_resultados(resultado: dict, saida: str | Path) -> Path:
    """Resume qualidade, perfil, erro temporal e grelha a partir do ledger JSON."""
    dados = resultado["dados"]
    p1, p2, p3, p4 = (dados[k] for k in ("p1_qualidade", "p2_perfis", "p3_previsao", "p4_fluxo"))
    fig, eixos = plt.subplots(2, 2, figsize=(12, 7))
    eixos[0, 0].axis("off")
    eixos[0, 0].set_title("I · Os dados têm falhas?", fontweight="bold")
    eixos[0, 0].text(0.08, 0.68, f"Leituras em falta: {p1['kpis']['missing_pct']:.3f}%", fontsize=13)
    eixos[0, 0].text(0.08, 0.45, f"Dias sem leituras: {p1['kpis']['dias_sem_leituras']}", fontsize=12)
    eixos[0, 0].text(0.08, 0.22, f"Maior falha: {p1['kpis'].get('maior_lacuna_min', '—')} min", fontsize=11, color="#4a6059")
    perfil = pd.DataFrame(p2["perfil_diario"])
    eixos[0, 1].plot(perfil["hora"], perfil["kwh"], color="#28775f", linewidth=2)
    eixos[0, 1].set(title="II · Um dia típico, hora a hora", xlabel="Hora do dia", ylabel="kWh/hora", ylim=(0, None))
    eixos[0, 1].grid(axis="y", linestyle=":", alpha=0.3)
    metricas = pd.DataFrame(p3["mae_por_dobra"]).groupby("modelo").mae.mean()
    cores = ["#d97706" if "baseline" in m else "#28775f" for m in metricas.index]
    eixos[1, 0].bar(metricas.index, metricas.values, color=cores)
    eixos[1, 0].tick_params(axis="x", labelrotation=20)
    eixos[1, 0].set(title="III · Erro médio da previsão (MAE, menor = melhor)", ylabel="kWh/dia", ylim=(0, None))
    eixos[1, 0].grid(axis="y", linestyle=":", alpha=0.3)
    escolhido = next(r for r in p4["grelha_alarmes"] if r["selecionado"])
    eixos[1, 1].axis("off")
    eixos[1, 1].set_title("IV · Alarmes escolhidos (ressalva de viés)", fontweight="bold")
    eixos[1, 1].text(0.08, 0.68, f"Falsos alarmes: {escolhido['fa']:.2f} / mês", fontsize=13)
    eixos[1, 1].text(0.08, 0.45, f"Deteção sintética: {escolhido['recall'] * 100:.1f}%", fontsize=13)
    eixos[1, 1].text(0.08, 0.22, "Ausências: avaliação final pendente de RUN_FINAL", fontsize=10, color="#4a6059")
    return finalize_fig(
        fig, "Síntese LusoEnergia — uma habitação (números lidos de results/resultados.json)",
        "Resultados pré-calculados em results/resultados.json", saida)


def figura_previsao_resultados(resultado: dict, saida: str | Path) -> Path:
    """Desenha previsão OOS vs. real/baseline e MAE por dobra a partir do JSON."""
    p3 = resultado["dados"]["p3_previsao"]
    veredicto = p3["resumo_veredicto"]
    modelo = veredicto["modelo"]
    serie = pd.DataFrame([r for r in p3["previsto_vs_real"] if r["modelo"] == modelo]).tail(75)
    serie["data"] = pd.to_datetime(serie["data"])
    dobras = pd.DataFrame(p3["mae_por_dobra"])
    dobras = dobras[dobras["modelo"].isin([modelo, "baseline_lag"])].pivot_table(
        index="dobra", columns="modelo", values="mae")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 6.4), gridspec_kw={"height_ratios": [1.35, 1.0]})
    _sombrear_estacoes(ax1, serie["data"].min(), serie["data"].max() + pd.Timedelta(days=1))
    ax1.plot(serie["data"], serie["real"], color="#172d27", linewidth=1.6, label="O que a casa gastou")
    ax1.plot(serie["data"], serie["previsto"], color="#28775f", linewidth=1.6, label="Previsão (Ridge)")
    ax1.plot(serie["data"], serie["baseline"], color="#d97706", linewidth=1.3, linestyle="--",
             label="Cópia da semana passada (lag-7)")
    ax1.set(ylabel="Energia (kWh/dia)", ylim=(0, None))
    ax1.legend(ncol=3, fontsize=7.5, loc="lower center")
    ax1.grid(axis="y", linestyle=":", alpha=0.35)
    ax1.tick_params(axis="x", labelsize=8)
    x = range(len(dobras))
    ax2.bar([i - 0.18 for i in x], dobras[modelo], width=0.36, color="#28775f", label="Ridge (Pipeline)")
    ax2.bar([i + 0.18 for i in x], dobras["baseline_lag"], width=0.36, color="#d97706", label="Baseline lag-7")
    ax2.set(xticks=list(x), xticklabels=[f"Dobra {d}" for d in dobras.index],
            ylabel="Erro médio MAE (kWh/dia)", ylim=(0, None))
    ax2.legend(ncol=2, fontsize=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.35)
    return finalize_fig(
        fig, f"A previsão de amanhã erra em média {veredicto['erro_kwh']:.2f} kWh/dia, contra "
             f"{veredicto['referencia_kwh']:.2f} da cópia da semana passada",
        "results/resultados.json (TimeSeriesSplit, 5 dobras, sem fuga temporal)", saida,
        subtitulo="Como ler: em cima, a linha escura é o que a casa gastou; quanto mais perto a verde, melhor. "
                  "Em baixo, barras mais baixas = erro menor. Fundo = estação.")


def figura_ausencias_resultados(resultado: dict, saida: str | Path) -> Path:
    """Visualiza episódio sinalizado e blocos de baixo consumo a partir do JSON."""
    aus = resultado["dados"]["ausencias"]
    pistas = pd.DataFrame(aus.get("pistas_baixo_consumo", []))
    ep = aus["episodios"][0] if aus.get("episodios") else None
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 6.0), gridspec_kw={"height_ratios": [1.1, 1.0]})
    if ep is not None:
        dias = pd.date_range(ep["inicio"], ep["fim"], freq="D")
        rotulos = [d.strftime("%d/%m") for d in dias]
        ax1.bar(rotulos, ep["kwh_dia"], color="#28775f")
        media = resultado["dados"]["p1_qualidade"]["kpis"]["consumo_medio_diario"]
        ax1.axhline(media, color="#dc2626", linestyle="--", linewidth=1.4,
                    label=f"Média diária global ({media:.1f} kWh)".replace(".", ","))
        ax1.set(title=f"Episódio sinalizado ({dias[0].strftime('%d/%m/%Y')}–{dias[-1].strftime('%d/%m/%Y')}, "
                      f"{ep['fracao_normal']*100:.0f}% do normal)",
                ylabel="Energia (kWh/dia)", ylim=(0, None))
        ax1.legend(fontsize=8)
        ax1.grid(axis="y", linestyle=":", alpha=0.35)
    if not pistas.empty:
        nomes = [f"{pd.Timestamp(r.inicio).strftime('%d/%m/%y')} ({r.n_dias}d)" for r in pistas.itertuples()]
        cores = ["#28775f" if f else "#94a3b8" for f in pistas["em_ferias"]]
        ax2.barh(nomes[::-1], pistas["media_kwh"].tolist()[::-1], color=cores[::-1])
        ax2.set(title="Blocos < 12 kWh/dia (cozinha = 0 kWh) · verde = férias escolares (proxy)",
                xlabel="Média diária do bloco (kWh/dia)", xlim=(0, 14))
        ax2.grid(axis="x", linestyle=":", alpha=0.35)
    return finalize_fig(
        fig, "Dias de consumo muito baixo coincidem com férias escolares (proxy pelo calendário)",
        "results/resultados.json (run_final = false; estimado com ausências sintéticas)", saida,
        subtitulo="Como ler: em cima, cada barra é um dia do episódio, comparado com a média (linha vermelha). "
                  "É compatível com a casa vazia, mas não permite concluir que estava mesmo vazia.")
