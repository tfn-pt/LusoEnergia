"""Leitura por checkpoint: texto interpretativo e figuras a partir dos JSON oficiais.

Nada aqui recalcula a partir do raw: os números vêm de results/resultados.json,
results/janela_medidas.json e results/alarms_grid.json (regra 11).
"""
import json
from pathlib import Path
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from lusoenergia.config import raiz_do_repo
from lusoenergia.patterns import CORES_ESTACAO

PASTA_FIGURAS = "results/figures/checkpoints"
REQUISITOS = {
    "CP1": ("Fim da semana 1", "Dados carregados e tipados; auditoria de qualidade esboçada. "
            "Sem CP1 validado o grupo não pode prosseguir para avaliação."),
    "CP2": ("Fim da semana 3", "Partes I–II completas, pergunta livre aprovada e plano das Partes III–IV."),
    "CP3": ("Fim da semana 4", "Partes III–IV em rascunho avançado e ensaio da narrativa do relatório."),
    "CP4": ("Semana 5 · entrega", "Notebooks, relatório, dashboard e apresentação de 10 min com defesa; "
            "Restart & Run All limpo."),
}


def _n(valor: float, casas: int = 1) -> str:
    """Formata um número com vírgula decimal e espaço nos milhares."""
    return f"{valor:,.{casas}f}".replace(",", " ").replace(".", ",")


def _d(iso: str) -> str:
    """Converte uma data ISO para dd/mm/aaaa."""
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def _md(texto: str):
    """Embrulha texto Markdown para ser mostrado num notebook."""
    from IPython.display import Markdown
    return Markdown(texto)


def carregar_fontes(raiz: str | Path | None = None) -> dict:
    """Lê os três JSON oficiais sem os transformar."""
    pasta = (Path(raiz) if raiz else raiz_do_repo()) / "results"
    ler = lambda nome: json.loads((pasta / nome).read_text(encoding="utf-8"))
    return {"resultado": ler("resultados.json"), "janela": ler("janela_medidas.json"),
            "grelha": ler("alarms_grid.json")}


def texto_contexto(fontes: dict, cp: str):
    """Mostra janela, seed e o que o enunciado exige no checkpoint indicado."""
    ctx = fontes["resultado"]["contexto"]
    quando, exige = REQUISITOS[cp]
    return _md(
        f"**Janela fixa:** [{ctx['janela']['inicio']}, {ctx['janela']['fim_exclusivo']}) "
        f"(fim exclusivo, 18 meses) · **seed:** {ctx['seed']} · **uma só habitação** "
        f"(UCI, uma leitura por minuto).\n\n**{cp} · {quando} — o que o enunciado pede:** {exige}")


def caixa_leitura(mostra: list[str], nao_conclui: list[str], atencao: str):
    """Monta a caixa final: o que mostra, o que não permite concluir e o ponto de atenção."""
    lista = lambda itens: "\n".join(f"- {i}" for i in itens)
    return _md(f"### O que isto mostra\n{lista(mostra)}\n\n"
               f"### O que não permite concluir\n{lista(nao_conclui)}\n\n"
               f"### Ponto principal de atenção / decisão\n> {atencao}")


def _guardar(fig, nome: str, titulo: str, subtitulo: str, raiz: Path | None = None):
    """Grava via finalize_fig e devolve a imagem para mostrar no notebook."""
    from IPython.display import Image
    from lusoenergia.plots import finalize_fig
    destino = (Path(raiz) if raiz else raiz_do_repo()) / PASTA_FIGURAS / nome
    finalize_fig(fig, titulo, "results/resultados.json (números pré-calculados)", destino, subtitulo)
    return Image(filename=str(destino))


def _pasta(raiz: Path | None) -> Path:
    """Pasta onde se gravam as figuras dos checkpoints."""
    return (Path(raiz) if raiz else raiz_do_repo()) / PASTA_FIGURAS


# ---------- CP1 · Fundação ----------

def texto_cp1(fontes: dict):
    """Resume, em linguagem simples, a qualidade do registo medida na semana 1."""
    j, p1 = fontes["janela"], fontes["resultado"]["dados"]["p1_qualidade"]
    k, cal = p1["kpis"], p1["missing_calendario"]
    esc = {e: sum(l["escalao"] == e for l in p1["lacunas"]) for e in (1, 2, 3)}
    juntas = ("- As 7 medições falham sempre ao mesmo tempo: quando o registo pára, pára tudo.\n"
              if p1.get("variaveis_falham_juntas") else "")
    return _md(
        f"- O contador deu **{_n(j['n_linhas'], 0)} minutos** em **{len(cal)} dias**. Faltam "
        f"**{_n(j['missing_total_pct'], 2)}%** dos minutos — mais ou menos 1 em cada 200.\n"
        f"- Só **{sum(d['min_em_falta'] > 0 for d in cal)} dias** têm alguma falha; **{k['dias_sem_leituras']} dia** "
        f"ficou completamente vazio ({_d(k['dia_sem_leituras'])}). A maior falha seguida durou "
        f"**{_n(k['maior_lacuna_min'], 0)} min** (≈ {_n(k['maior_lacuna_min'] / 60, 0)} horas).\n"
        f"- As {len(p1['lacunas'])} falhas dividem-se em **{esc[1]}** curtas (≤ 5 min: repete-se o último valor), "
        f"**{esc[2]}** médias (5 min a 6 h: ficam vazias) e **{esc[3]}** longa (> 6 h: falha de medição, nunca "
        "conta como consumo zero).\n" + juntas +
        f"- Em média a casa gasta **{_n(k['consumo_medio_diario'], 1)} kWh por dia**. Como 1 kWh ≈ um aquecedor de "
        f"1000 W ligado 1 hora, é como ter esse aquecedor ligado cerca de **{_n(k['consumo_medio_diario'], 0)} horas** "
        "todos os dias.")


def figura_cp1(fontes: dict, raiz: Path | None = None):
    """Calendário de falhas (um quadrado por dia) e linha do tempo com estações."""
    from lusoenergia.plots import _painel_calendario, _painel_minutos
    cal = fontes["resultado"]["dados"]["p1_qualidade"]["missing_calendario"]
    minutos = pd.Series({pd.Timestamp(d["data"]): d["min_em_falta"] for d in cal})
    fig = plt.figure(figsize=(14, 10))
    grade = fig.add_gridspec(2, 1, height_ratios=[2.4, 1.0])
    _painel_calendario(fig.add_subplot(grade[0]), minutos)
    _painel_minutos(fig.add_subplot(grade[1]), minutos)
    return _guardar(fig, "cp1_calendario_falhas.png",
                    "CP1 · Quase todos os dias estão completos; as falhas juntam-se num só bloco",
                    "Como ler: cada quadrado é um dia (linhas = meses). O número diz quantos minutos faltaram. "
                    "Em baixo, os mesmos dias numa linha do tempo com as estações ao fundo.", raiz)


def leitura_cp1(fontes: dict):
    """Caixa final do CP1 com mostra / não conclui / atenção."""
    pior = max(fontes["janela"]["missing_por_mes"].items(), key=lambda kv: kv[1])
    return caixa_leitura(
        [f"O registo é quase completo; o único mês com muitas falhas ({pior[0]}) tem {_n(pior[1], 2)}% dos minutos em falta.",
         "As falhas aparecem em blocos e em todas as variáveis ao mesmo tempo, o que é compatível com "
         "uma paragem do sistema de registo."],
        ["Que as falhas foram ao acaso (MCAR); e MNAR não é testável só com estes dados.",
         "Nada sobre outras casas: é uma só habitação."],
        "Gate do CP1: o carregador (7 asserts) tem de correr nas duas máquinas com o mesmo SHA-256, "
        "e cada membro tem de o explicar em voz alta.")


# ---------- CP2 · Padrões e bases ----------

def texto_cp2(fontes: dict):
    """Resume ritmos, estações, partes da casa e o significado de PC1/PC2."""
    p2 = fontes["resultado"]["dados"]["p2_perfis"]
    fs, var = p2["resumo_fim_semana"], [h["variacao_pct"] for h in p2["resumo_mensal"]["homologo"]]
    sub = {s["id"]: s["pct"] for s in p2["submedicoes"]["global"]}
    l1, l2 = p2["pca_leitura"][:2]
    corr = p2["pca_correlacoes"]
    alto = lambda l: l["alto"][0].lower() + l["alto"][1:]
    return _md(
        f"- **Fim de semana vs. dia útil:** {_n(fs['fim_de_semana_kwh'])} vs. {_n(fs['dia_util_kwh'])} kWh/dia "
        f"(+{_n(fs['diferenca_pct'])}%).\n"
        f"- **Partes da casa:** {_n(sub['resto'])}% da energia não passa pelas 3 submedições; o termoacumulador/AC "
        f"pesa {_n(sub['aquecimento'])}%, a lavandaria {_n(sub['lavandaria'])}% e a cozinha {_n(sub['cozinha'])}%.\n"
        f"- **Estações:** os meses frios associam-se a mais consumo, mas o mesmo mês mudou entre "
        f"{_n(min(var))}% e +{_n(max(var))}% de um ano para o outro.\n"
        f"- **{len(p2['outliers_investigados'])} dias extremos** foram investigados e **nenhum foi apagado**.\n"
        "- **PCA — cada dia vira 24 números** (a fatia da energia gasta em cada hora). Cada componente é uma "
        "balança entre horas:\n"
        f"  - **{l1['pc']} ({_n(l1['variancia_pct'])}%)** alto = {alto(l1)}\n"
        f"  - **{l2['pc']} ({_n(l2['variancia_pct'])}%)** alto = {alto(l2)}\n"
        f"  - Juntos resumem {_n(l1['variancia_pct'] + l2['variancia_pct'])}% das diferenças entre dias: um resumo incompleto.\n"
        f"  - Ser fim de semana associa-se a PC1 e PC2 mais baixos (correlação {_n(corr['pc1_fim_semana'], 2)} "
        f"e {_n(corr['pc2_fim_semana'], 2)}): separação **parcial**.")


def figura_cp2_ritmos(fontes: dict, raiz: Path | None = None):
    """Ritmo horário (útil vs. fim de semana) e consumo médio por mês colorido pela estação."""
    p2 = fontes["resultado"]["dados"]["p2_perfis"]
    hora, mes = pd.DataFrame(p2["perfil_horario_tipo_dia"]), pd.DataFrame(p2["resumo_mensal"]["mensal"])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw={"width_ratios": [1, 1.3]})
    ax1.plot(hora["hora"], hora["dia_util"], color="#28775f", marker="o", ms=3, label="Dia útil")
    ax1.plot(hora["hora"], hora["fim_de_semana"], color="#d97706", marker="s", ms=3, label="Fim de semana")
    ax1.set(xlabel="Hora do dia", ylabel="kWh em cada hora", xticks=range(0, 24, 3), ylim=(0, None))
    ax1.legend(frameon=False)
    ax2.bar(mes["mes"], mes["media"], color=[CORES_ESTACAO[e] for e in mes["estacao"]])
    ax2.set(ylabel="kWh por dia (média do mês)", ylim=(0, mes["media"].max() * 1.3))
    ax2.tick_params(axis="x", labelrotation=60, labelsize=7.5)
    for nome, cor in CORES_ESTACAO.items():
        ax2.bar([mes["mes"].iloc[0]], [0], color=cor, label=nome)
    ax2.legend(ncol=4, fontsize=8, frameon=False, title="Cor = estação (calendário)", loc="upper center")
    for ax in (ax1, ax2):
        ax.grid(axis="y", linestyle=":", alpha=0.4)
    return _guardar(fig, "cp2_ritmos_estacoes.png",
                    "CP2 · Dias úteis acordam cedo; ao fim de semana gasta-se mais ao almoço e à tarde",
                    "Como ler: à esquerda, a energia de cada hora; à direita, cada barra é um mês, com a cor da estação. "
                    "18 meses não chegam para concluir um padrão anual que se repita.", raiz)


def figuras_cp2_pca(fontes: dict, raiz: Path | None = None) -> list:
    """Figura dos loadings (o que é PC1/PC2) e mapa dos dias por tipo de dia e por estação."""
    from IPython.display import Image
    from lusoenergia.plots import figura_pca, figura_pca_loadings
    p2 = fontes["resultado"]["dados"]["p2_perfis"]
    scores = pd.DataFrame(p2["pca"]).assign(data=lambda x: pd.to_datetime(x["data"])).set_index("data")
    a = figura_pca_loadings(p2["pca_leitura"], _pasta(raiz) / "cp2_pca_loadings.png")
    b = figura_pca(scores[["pc1", "pc2"]], _pasta(raiz) / "cp2_pca_mapa.png", p2["pca_leitura"])
    return [Image(filename=str(a)), Image(filename=str(b))]


def leitura_cp2(fontes: dict):
    """Caixa final do CP2, incluindo o limite do t-SNE e o estado da pergunta livre."""
    estado = fontes["resultado"]["dados"]["ausencias"]["estado_avaliacao"]
    return caixa_leitura(
        ["O consumo tem ritmo semanal e horário claro; a forma do dia separa só em parte dias úteis e fins de semana.",
         "Mais de metade da energia não está nas submedições: medir só esses circuitos deixa muito de fora."],
        ["Um padrão anual que se repita (são cerca de 1,5 voltas ao ano).",
         "Porque é que a casa gasta a essas horas: o PCA associa formas de dia ao calendário.",
         "No t-SNE não se leem distâncias entre grupos, tamanhos de grupos, densidade nem eixos — só vizinhanças."],
        f"Gate do CP2: pergunta livre aprovada e H1–H3 congeladas antes do RUN_FINAL. Estado atual: {estado} "
        "Decidir também se o PCA ganha PC3 + scree plot / padronização (enunciado §2.2).")


# ---------- CP3 · Previsão, fluxo e ausências ----------

def _limpar(ax) -> None:
    """Tira molduras e grelha pesada: só fica o eixo de baixo e linhas guia leves."""
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.grid(axis="y", color="#e5e7eb", linewidth=0.8)
    ax.tick_params(axis="y", length=0)


def _guardar_simples(fig, nome: str, titulo: str, como_ler: str | None, raiz: Path | None = None):
    """Como _guardar, mas o «Como ler» fica no topo do eixo (sem sobrepor o título)."""
    if como_ler:
        fig.axes[0].set_title(como_ler, loc="left", fontsize=9.5, color="#4a6059", pad=12)
    return _guardar(fig, nome, titulo, None, raiz)


def texto_cp3(fontes: dict):
    """Resume, em quatro frases curtas, previsão, mudanças, alarmes e ausências."""
    d = fontes["resultado"]["dados"]
    p3, p4, aus = d["p3_previsao"], d["p4_fluxo"], d["ausencias"]
    v, comp = p3["resumo_veredicto"], p3["comparacao_referencia"][0]
    sel = next(r for r in p4["grelha_alarmes"] if r["selecionado"])
    pistas = aus["pistas_baixo_consumo"]
    return _md(
        f"- **Previsão do dia seguinte:** erro médio de **{_n(v['erro_kwh'])} kWh/dia**, contra {_n(v['referencia_kwh'])} "
        f"de copiar a semana passada (melhor em {comp['melhor_em_periodos']} de {comp['n_periodos']} períodos).\n"
        "- **Mudanças de nível:** as mudanças assinaladas no consumo diário acompanham a subida e a descida do consumo ao longo das estações.\n"
        f"- **Alarmes:** a configuração escolhida dá **{_n(sel['fa'])} falsos alarmes por mês** e encontra "
        f"{_n(sel['recall'] * 100, 0)}% das anomalias de teste (valor otimista).\n"
        f"- **Ausências:** {sum(p['em_ferias'] for p in pistas)} de {len(pistas)} períodos de consumo muito baixo "
        "coincidem com férias escolares (proxy pelo calendário).")


def figura_cp3_previsao(fontes: dict, raiz: Path | None = None):
    """Uma só comparação: consumo real vs. previsão nos últimos dias avaliados."""
    p3 = fontes["resultado"]["dados"]["p3_previsao"]
    v = p3["resumo_veredicto"]
    s = pd.DataFrame([r for r in p3["previsto_vs_real"] if r["modelo"] == v["modelo"]]).tail(60)
    s["data"] = pd.to_datetime(s["data"])
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(s["data"], s["real"], color="#172d27", linewidth=1.8)
    ax.plot(s["data"], s["previsto"], color="#28775f", linewidth=1.8, alpha=0.85)
    fim = s.iloc[-1]
    ax.annotate("real", (fim["data"], fim["real"]), xytext=(6, 0), textcoords="offset points", color="#172d27")
    ax.annotate("previsão", (fim["data"], fim["previsto"]), xytext=(6, -10), textcoords="offset points", color="#28775f")
    ax.set(ylabel="kWh por dia", ylim=(0, None))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    _limpar(ax)
    return _guardar_simples(fig, "cp3_previsao.png",
                    f"A previsão segue o consumo real com um erro médio de {_n(v['erro_kwh'])} kWh/dia",
                    "Como ler: linha escura = o que a casa gastou; verde = o que se previa na véspera. Quanto mais juntas, melhor.", raiz)


def figura_cp3_alarmes(fontes: dict, raiz: Path | None = None):
    """Um só gráfico do compromisso: falsos alarmes por mês contra anomalias encontradas."""
    p4 = fontes["resultado"]["dados"]["p4_fluxo"]
    g, sel = pd.DataFrame(p4["grelha_alarmes"]), next(r for r in p4["grelha_alarmes"] if r["selecionado"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.scatter(g["fa"], g["recall"] * 100, s=10, color="#cbd5e1")
    ax.scatter([sel["fa"]], [sel["recall"] * 100], s=110, color="#dc2626", zorder=3)
    ax.annotate(f"escolhida: {_n(sel['fa'])} falsos/mês, {_n(sel['recall'] * 100, 0)}% encontradas",
                (sel["fa"], sel["recall"] * 100), xytext=(14, 12), textcoords="offset points", color="#dc2626",
                ha="left", bbox={"facecolor": "white", "edgecolor": "none", "pad": 2})
    ax.set(xlabel="Falsos alarmes por mês", ylabel="% de anomalias encontradas", ylim=(0, 105))
    _limpar(ax)
    return _guardar_simples(fig, "cp3_alarmes.png", "Mais alarmes encontram mais anomalias, mas custam mais falsos alarmes",
                    "Como ler: cada ponto cinzento é uma configuração testada; o vermelho é a escolhida.", raiz)


def figura_cp3_mudancas(fontes: dict, raiz: Path | None = None):
    """Consumo diário com as mudanças assinaladas pelo ADWIN e as estações no eixo."""
    p4 = fontes["resultado"]["dados"]["p4_fluxo"]
    s = pd.DataFrame([r for r in p4["serie"] if r["sinal"] == "A"]).assign(t=lambda x: pd.to_datetime(x["t"]))
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(s["t"], s["valor"], color="#94a3b8", linewidth=0.8)
    for r in (a for a in p4["adwin"] if a["sinal"] == "A"):
        ax.axvline(pd.Timestamp(r["t"]), color="#d97706", linewidth=2)
    inicios = pd.date_range(s["t"].min().to_period("Q-NOV").start_time, s["t"].max(), freq="QS-DEC")
    nomes = {12: "inverno", 3: "primavera", 6: "verão", 9: "outono"}
    inicios = [d for d in inicios if d >= s["t"].min()]
    rotulo = lambda d: f"{nomes[d.month]}\n{d.year}/{str(d.year + 1)[-2:]}" if d.month == 12 else f"{nomes[d.month]}\n{d.year}"
    ax.set_xticks(inicios, [rotulo(d) for d in inicios])
    ax.set(ylabel="kWh por dia", ylim=(0, None))
    _limpar(ax)
    n = sum(a["sinal"] == "A" for a in p4["adwin"])
    return _guardar_simples(fig, "cp3_mudancas.png", f"O ADWIN assinala {n} mudanças de nível; acompanham a subida e a descida sazonal do consumo",
                    "Como ler: linha cinzenta = consumo de cada dia; linhas laranja = mudanças de nível assinaladas pelo ADWIN.", raiz)


def figura_cp3_ausencias(fontes: dict, raiz: Path | None = None):
    """Períodos de consumo muito baixo, pintados conforme coincidem ou não com férias."""
    d = fontes["resultado"]["dados"]
    pistas = pd.DataFrame(d["ausencias"]["pistas_baixo_consumo"])
    normal = d["p1_qualidade"]["kpis"]["consumo_medio_diario"]
    nomes = [f"{_d(r.inicio)} ({r.n_dias} dias)" for r in pistas.itertuples()]
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.barh(nomes[::-1], pistas["media_kwh"][::-1], color=["#28775f" if f else "#cbd5e1" for f in pistas["em_ferias"][::-1]])
    ax.axvline(normal, color="#172d27", linestyle="--", linewidth=1)
    ax.annotate(f"dia médio: {_n(normal)} kWh", (normal, len(pistas) - 0.5), xytext=(-4, 0),
                textcoords="offset points", ha="right", fontsize=9)
    ax.set(xlabel="kWh por dia (média do período)", xlim=(0, normal * 1.1))
    _limpar(ax)
    ax.grid(axis="y", visible=False)
    return _guardar_simples(fig, "cp3_ausencias.png", "Os períodos de consumo muito baixo caem quase todos em férias escolares",
                    "Como ler: verde = coincide com férias (proxy pelo calendário); cinzento = não coincide. "
                    "É compatível com a casa vazia, mas não permite concluir que estava.", raiz)


def leitura_cp3(fontes: dict):
    """Caixa final do CP3."""
    return caixa_leitura(
        ["Usar só o passado e o calendário prevê melhor do que copiar a semana anterior.",
         "Dias de consumo muito baixo com a cozinha a zero são compatíveis com a casa vazia."],
        ["Que o modelo funcione noutras casas.",
         "A fiabilidade em ausências reais: está estimada com ausências sintéticas."],
        "O RUN_FINAL da pergunta livre corre uma só vez, depois de congelar H1–H3; até lá run_final = false.")


# ---------- CP4 · Síntese e entrega ----------

def texto_cp4(fontes: dict):
    """Uma linha por Parte: a descoberta principal e a recomendação."""
    d = fontes["resultado"]["dados"]
    k, fs = d["p1_qualidade"]["kpis"], d["p2_perfis"]["resumo_fim_semana"]
    v = d["p3_previsao"]["resumo_veredicto"]
    sel = next(r for r in d["p4_fluxo"]["grelha_alarmes"] if r["selecionado"])
    return _md(
        "| Parte | O que os dados mostram | Recomendação |\n|---|---|---|\n"
        f"| I · Dados | faltam {_n(k['missing_pct'], 2)}% dos minutos | não contar falhas longas como consumo zero |\n"
        f"| II · Hábitos | fim de semana +{_n(fs['diferenca_pct'])}% | planear com perfis de dia útil e de fim de semana |\n"
        f"| III · Previsão | erro {_n(v['erro_kwh'])} vs. {_n(v['referencia_kwh'])} kWh/dia | prever só com o passado e o calendário |\n"
        f"| IV · Alarmes | {_n(sel['fa'])} falsos alarmes/mês | rever o limiar com dados novos |\n"
        "| Livre · Ausências | detetor pronto, sem avaliação final | auditoria retrospetiva até haver etiquetas reais |")


def figura_cp4(fontes: dict, raiz: Path | None = None):
    """Quatro números grandes, um por Parte, sem gráficos secundários."""
    d = fontes["resultado"]["dados"]
    k, fs = d["p1_qualidade"]["kpis"], d["p2_perfis"]["resumo_fim_semana"]
    v = d["p3_previsao"]["resumo_veredicto"]
    sel = next(r for r in d["p4_fluxo"]["grelha_alarmes"] if r["selecionado"])
    cartoes = [(f"{_n(k['missing_pct'], 1)}%", "dos minutos sem leitura"),
               (f"+{_n(fs['diferenca_pct'], 0)}%", "de consumo ao fim de semana"),
               (f"{_n(v['erro_kwh'])} kWh", "de erro médio na previsão\n(cópia da semana: " + _n(v['referencia_kwh']) + ")"),
               (_n(sel["fa"]), "falsos alarmes por mês")]
    fig, eixos = plt.subplots(1, 4, figsize=(13, 2.8))
    for ax, (numero, legenda), parte in zip(eixos, cartoes, ("I · Dados", "II · Hábitos", "III · Previsão", "IV · Alarmes")):
        ax.axis("off")
        ax.text(0.5, 0.92, parte, ha="center", fontsize=10, color="#4a6059")
        ax.text(0.5, 0.5, numero, ha="center", fontsize=26, fontweight="bold", color="#172d27")
        ax.text(0.5, 0.1, legenda, ha="center", va="top", fontsize=10, color="#33473f")
    return _guardar_simples(fig, "cp4_sintese.png", "O projeto em quatro números (uma só habitação)", None, raiz)


def leitura_cp4(fontes: dict):
    """Caixa final da entrega."""
    return caixa_leitura(
        ["Uma leitura reprodutível de uma só casa: dados, hábitos, previsão, alarmes e pistas de ausência."],
        ["Os motivos do consumo, outras casas, um padrão anual que se repita ou ausências reais."],
        "Gates verdes, clone limpo e cada membro capaz de explicar qualquer célula.")
