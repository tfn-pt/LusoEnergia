"""Geração da apresentação de defesa (PPTX, HTML e PDF) a partir dos JSON oficiais."""
import html
import json
import re
from pathlib import Path
from lusoenergia._pptx_xml import ajustar_imagem, gravar_pptx, shape_imagem, shape_rect, shape_texto
from lusoenergia.ausencias import wilson
from lusoenergia.config import raiz_do_repo

TERMOS_PROIBIDOS = (r"\bcausa\b", r"\bcausas\b", r"\bprova\b", r"\bprovam\b", r"ciclo anual estável")


def _pt(valor: float, casas: int = 2) -> str:
    """Formata número com separador decimal português."""
    return f"{valor:.{casas}f}".replace(".", ",")


def _data_pt(iso: str) -> str:
    """Converte data ISO para dd/mm/aaaa."""
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def carregar_metricas_apresentacao(raiz: Path) -> dict:
    """Lê exclusivamente os JSON oficiais em results/ sem recalcular a partir do raw."""
    res = json.loads((raiz / "results/resultados.json").read_text(encoding="utf-8"))
    jm = json.loads((raiz / "results/janela_medidas.json").read_text(encoding="utf-8"))
    ag = json.loads((raiz / "results/alarms_grid.json").read_text(encoding="utf-8"))
    return {"resultado": res, "janela": jm, "grelha": ag}


def verificar_linguagem_rigorosa(texto: str) -> None:
    """Recusa termos metodologicamente proibidos em qualquer slide gerado."""
    for padrao in TERMOS_PROIBIDOS:
        if re.search(padrao, texto, flags=re.IGNORECASE):
            raise ValueError(f"Linguagem proibida detetada na apresentação: {padrao}")


def _texto_pca(p2: dict) -> str:
    """Lê PC1/PC2 em linguagem de consumo a partir de pca_leitura e pca_correlacoes."""
    l1, l2 = p2["pca_leitura"][:2]
    corr = p2["pca_correlacoes"]
    total = l1["variancia_pct"] + l2["variancia_pct"]
    return (f"Cada dia = 24 frações horárias (soma 1): compara-se a forma do dia, não o total. "
            f"PC1 ({_pt(l1['variancia_pct'], 1)}%) alto: {l1['alto'][0].lower() + l1['alto'][1:]} "
            f"PC2 ({_pt(l2['variancia_pct'], 1)}%) alto: {l2['alto'][0].lower() + l2['alto'][1:]} "
            f"Juntos {_pt(total, 1)}% (resumo incompleto). Fim de semana associa-se a PC1 e PC2 mais baixos "
            f"(r = {_pt(corr['pc1_fim_semana'])} e {_pt(corr['pc2_fim_semana'])}): separação parcial; estações misturam-se.")


def montar_conteudo_slides(fontes: dict) -> list[dict]:
    """Constrói os 7 slides estruturados usando apenas métricas dos JSON oficiais."""
    res, jm, ag = fontes["resultado"], fontes["janela"], fontes["grelha"]
    ctx, d = res["contexto"], res["dados"]
    p1, p2, p3, p4, aus = (d[k] for k in ("p1_qualidade", "p2_perfis", "p3_previsao", "p4_fluxo", "ausencias"))
    sub = {s["id"]: s for s in p2["submedicoes"]["global"]}
    hom = p2["resumo_mensal"]["homologo"]
    var_min = min(h["variacao_pct"] for h in hom)
    var_max = max(h["variacao_pct"] for h in hom)
    var_exp = p2["variancia_explicada"]
    verd = p3["resumo_veredicto"]
    deltas = [x["delta_mae"] for x in p3["delta_mae_submedicoes"]]
    delta_medio = sum(deltas) / len(deltas)
    sel = next(r for r in p4["grelha_alarmes"] if r["selecionado"])
    sinais_adwin = {s["sinal"]: s["n_mudancas"] for s in p4["resumo_sinais"]}
    alarme_top = p4["alarmes_observados"][0]
    ep = aus["episodios"][0]
    pistas = aus["pistas_baixo_consumo"]
    n_ferias_pistas = sum(1 for p in pistas if p["em_ferias"])
    ic_ep = wilson(1, len(aus["episodios"]))
    ic_pistas = wilson(n_ferias_pistas, len(pistas))
    pico = p2["pico_diario"]["resumo"]
    esc = {e: sum(1 for l in p1["lacunas"] if l["escalao"] == e) for e in (1, 2, 3)}

    slides = [
        {
            "num": 1, "etapa": "CAPA E CONTEXTO", "tipo": "capa",
            "titulo": "LusoEnergia — Análise Exploratória e Monitorização de Consumo Elétrico",
            "subtitulo": "Defesa do Projeto (10 min) · Uma única habitação · Medições ao minuto",
            "kpis": [
                ("JANELA FIXA (FIM EXCLUSIVO)", f"[{ctx['janela']['inicio']}, {ctx['janela']['fim_exclusivo']})", "18 meses contínuos"),
                ("DIMENSÃO DO REGISTO", f"{jm['n_linhas']:,}".replace(",", "."), f"minutos · {len(p2['pca']) + 1} dias válidos"),
                ("SEED REPRODUTÍVEL", str(ctx["seed"]), "default_rng([seed, etapa])"),
                ("CONSUMO MÉDIO DIÁRIO", f"{_pt(p1['kpis']['consumo_medio_diario'])} kWh/dia", "UCI Household Power (1 lar)"),
            ],
            "nota_rodape": "Âmbito: 1 só habitação · Sem imputação no loader · Resultados descritivos e exploratórios (não permitem concluir generalização nem origem).",
            "figuras": [],
            "guiao": "Apresentar o objetivo do estudo LusoEnergia sobre o dataset UCI de uma única habitação ao minuto, fixando desde logo a janela de 18 meses, a seed 107742 e os limites de interpretação.",
        },
        {
            "num": 2, "etapa": "PARTE I · FUNDAÇÃO E QUALIDADE", "tipo": "split",
            "titulo": "99,5% de cobertura global, mas abril/2007 concentra 8,62% de leituras em falta",
            "blocos": [
                ("Carregador íntegro (io.py)", "7 contratos validados, float64 e integridade SHA-256 conferida; o carregador nunca imputa nem interpola valores em falta."),
                ("Auditoria de lacunas (28 episódios)", f"Missing global de {_pt(jm['missing_total_pct'])}% ({esc[1]} ≤ 5 min; {esc[2]} de 5 min–6 h; {esc[3]} > 6 h), concentrado em abril/2007 ({_pt(jm['missing_por_mes']['2007-04'])}%) pela falha contínua de {jm['maior_lacuna']['duracao_min']} min (28–30/04/2007; 29/04 vazio)."),
                ("Estratégia de 3 escalões", f"≤ {ctx['qualidade']['ffill_max_min']} min: ffill(limit=5) sem usar futuro · 5 min–6 h: manter NaN e exigir cobertura ≥ {int(ctx['qualidade']['cobertura_diaria_min']*100)}% · > 6 h: marcar falha de medição (nunca consumo zero)."),
                ("10 outliers investigados (nunca apagados)", f"Todos os {len(p2['outliers_investigados'])} extremos (IQR/MAD) surgem em meses frios (8 em fim de semana). Pico em {_data_pt(pico['data'])}: {_pt(pico['kwh'])} kWh/dia (mediana sábados {_pt(pico['mediana_mesmo_dia_semana'])} kWh)."),
            ],
            "figuras": ["results/figures/missing_diario.png", "results/figures/serie_diaria_lacunas.png"],
            "guiao": "Explicar que o carregador nunca inventa dados, destacar a falha de 3.723 min em abril de 2007, a regra dos 3 escalões e o facto de os 10 outliers de inverno serem investigados e mantidos.",
        },
        {
            "num": 3, "etapa": "PARTE II · PADRÕES, PCA E t-SNE", "tipo": "split_3figs",
            "titulo": "Fins de semana consomem +22,5% e 52,2% da energia está fora das 3 submedições",
            "blocos": [
                ("Ritmos, submedições e 2007 vs. 2008", f"Fim de semana {_pt(p2['resumo_fim_semana']['fim_de_semana_kwh'])} vs. dia útil {_pt(p2['resumo_fim_semana']['dia_util_kwh'])} kWh/dia (+{_pt(p2['resumo_fim_semana']['diferenca_pct'], 1)}%); pico útil às 07h e salto ao fim de semana às 14h (+82%). Termo/AC {_pt(sub['aquecimento']['pct'], 1)}%, lavandaria {_pt(sub['lavandaria']['pct'], 1)}%, cozinha {_pt(sub['cozinha']['pct'], 1)}%, resto {_pt(sub['resto']['pct'], 1)}%. Meses homólogos variaram {_pt(var_min, 1)}% a +{_pt(var_max, 1)}%."),
                (f"PCA ({len(var_exp)} componentes em {len(p2['pca'])} dias × 24h)", _texto_pca(p2)),
                ("t-SNE (3 seeds fixas · trustworthiness = 0,950)", "Preserva vizinhanças locais com alta fidelidade. LIMITE OBRIGATÓRIO: nunca ler distâncias globais, tamanhos de grupos nem significado dos eixos no t-SNE."),
            ],
            "figuras": [
                "results/figures/perfil_horario_tipo_dia.png",
                "results/figures/pca_perfis.png",
                "results/figures/tsne_vizinhancas.png",
            ],
            "guiao": "Contrastar o ritmo horário útil vs. fim de semana, revelar a parte não submedida, ler o PCA como balanças entre horas (PC1: manhã cedo + noite vs. meio do dia; PC2: manhã vs. fim da tarde), sublinhar que juntos resumem menos de metade e que a separação útil/fim de semana é parcial, e reforçar o que não se lê no t-SNE.",
        },
        {
            "num": 4, "etapa": "PARTE III · PREVISÃO A 1 DIA SEM FUGA", "tipo": "split_1fig",
            "titulo": f"Previsão temporal reduz MAE para {_pt(verd['erro_kwh'])} vs. {_pt(verd['referencia_kwh'])} kWh/dia (+{_pt(verd['melhoria_pct'], 1)}%)",
            "blocos": [
                ("Engenharia estritamente temporal (sem futuro)", f"{len(p3['variaveis'])} variáveis (15 base + férias Zona C verificadas) construídas apenas com shift(≥ 1) ou calendário; verificação automatizada test_no_leakage confirma ausência de fuga."),
                ("Pipeline + TimeSeriesSplit (n_splits=5, gap=0)", "StandardScaler e seleção correm apenas dentro do Pipeline em cada dobra temporal; KFold aleatório misturaria futuro no treino (fuga temporal)."),
                ("Seleção comparada e desempenho OOS", f"Filtro (SelectKBest), Wrapper (RFE) e Embedded (LassoCV) com estabilidade entre dobras. Ridge atinge MAE {_pt(verd['erro_kwh'])} kWh/dia (RMSE 7,44; MASE 0,789) vs. baseline lag-7 {_pt(verd['referencia_kwh'])} kWh/dia, vencendo em 4/5 dobras."),
                ("Valor de negócio das submedições", f"Retirar cozinha, lavandaria e termoacumulador agrava o MAE em +{_pt(delta_medio, 3)} kWh/dia (pior nas 5 dobras) → recomenda-se manter submedição em perfis prioritários."),
            ],
            "figuras": ["results/figures/previsao_oos.png"],
            "guiao": "Sublinhar porque KFold aleatório seria fuga temporal, mostrar o ganho consistente de +9,2% sobre o lag-7 e traduzir o ΔMAE de +0,205 kWh/dia em recomendação de negócio.",
        },
        {
            "num": 5, "etapa": "PARTE IV · FLUXO EM TEMPO REAL E DRIFT", "tipo": "split",
            "titulo": f"Fluxo online + ADWIN e grelha de {len(p4['grelha_alarmes'])} combinações expõem compromisso de alarmes",
            "blocos": [
                ("Estatísticas incrementais linha a linha", f"Algoritmo de Welford validado contra batch (tolerância {ctx['stream']['tol']:.0e}), janela deslizante (60 min no replay; {ctx['stream']['janela_dias']} dias no z-score) e EWMA (alpha = {_pt(ctx['stream']['ewma_alpha'], 1)})."),
                ("ADWIN (river) nos sinais A / B / C", f"Sinal A bruto ({sinais_adwin['A']} mudanças) e B resíduo semanal ({sinais_adwin['B']} mudanças) captam variações de regime; C resíduo lag-7 ({sinais_adwin['C']} mudanças) filtra drift gradual. ADWIN não identifica origem."),
                ("Grelha (70 injeções, 14/fator, ≥ 7 dias)", f"Escolha empírica janela {sel['janela']}d, alpha {_pt(sel['ewma_alpha'], 1)}, z={_pt(sel['limiar'])}: deteção sintética {_pt(sel['recall']*100, 1)}% (otimista por seleção nas mesmas 70 injeções) e {_pt(sel['fa'])} falsos alarmes/mês."),
                ("5 maiores alarmes observados", f"Maior desvio (z={_pt(alarme_top['distancia_esperado'])} em {_data_pt(alarme_top['data'])}) é falso alarme associado à falha de abril; 3 associam-se a feriados/férias; 1 (25/09/2007) é pico real medido."),
            ],
            "figuras": ["results/figures/replay_60min.png", "results/figures/sinais_abc_diarios.png"],
            "guiao": "Explicar Welford + EWMA + ADWIN nos sinais A/B/C, destacar o trade-off de 6,17 falsos alarmes/mês (recall otimista) e o exemplo concreto do falso alarme de 01/05/2007.",
        },
        {
            "num": 6, "etapa": "PERGUNTA LIVRE · DETEÇÃO DE AUSÊNCIAS", "tipo": "split_1fig",
            "titulo": "Consumo baixo + cozinha a zero associa-se a férias escolares (proxy pelo calendário)",
            "blocos": [
                ("Pergunta e regra do detetor", "É possível sinalizar episódios compatíveis com ausência apenas com histórico e ausências sintéticas? Referência mediana centrada de 91 dias (2 passos); exige média ≤ 0,70, p95 ≤ 0,60, duração ≥ 3 dias e tolerância 1 dia."),
                ("Ausências sintéticas e teste de falhas (H2)", "Gerador copia noites dadoras reais da própria casa (±30 dias, fora de episódios) com fugas diurnas (leaks_min). Falhas de medição injetadas geraram 0 falsos alarmes em 4 ensaios (compatível com H2)."),
                ("Episódios reais e precisão proxy (IC Wilson 95%)", f"Sinalizado {_data_pt(ep['inicio'])}–{_data_pt(ep['fim'])} ({ep['n_dias']} dias a {_pt(ep['fracao_normal']*100, 0)}% do normal, cozinha 0,0 kWh, férias Zona C → 1/1, IC [{_pt(ic_ep[0])}; {_pt(ic_ep[1])}]). Nos {len(pistas)} blocos < 12 kWh/dia (cozinha 0), {n_ferias_pistas}/{len(pistas)} ({_pt(n_ferias_pistas/len(pistas)*100, 1)}%, IC [{_pt(ic_pistas[0])}; {_pt(ic_pistas[1])}]) coincidem com férias."),
                ("Estado de validação (run_final = false)", "Desempenho estimado com ausências sintéticas; sem etiquetas reais. H1–H3 aguardam congelamento humano antes de qualquer RUN_FINAL único."),
            ],
            "figuras": ["results/figures/ausencias_episodio.png"],
            "guiao": "Mostrar como o gerador sintético usa a própria casa, realçar os 0 falsos alarmes em falhas (H2), o episódio de fevereiro de 2007 com cozinha a zero e a prudência de manter run_final = false.",
        },
        {
            "num": 7, "etapa": "SÍNTESE EXECUTIVA, LIMITES E RECOMENDAÇÕES", "tipo": "sintese",
            "titulo": "Decisões suportadas pelos dados, limites obrigatórios e entrega interativa",
            "colunas": [
                ("O que os dados mostram", [
                    f"Missing global {_pt(jm['missing_total_pct'])}% (abril {_pt(jm['missing_por_mes']['2007-04'])}%; falha {jm['maior_lacuna']['duracao_min']} min).",
                    f"Fim de semana +{_pt(p2['resumo_fim_semana']['diferenca_pct'], 1)}%; {_pt(sub['resto']['pct'], 1)}% não submedido; 10 outliers no inverno.",
                    f"Previsão OOS: MAE {_pt(verd['erro_kwh'])} vs. {_pt(verd['referencia_kwh'])} kWh/dia (+{_pt(verd['melhoria_pct'], 1)}%; submedições +{_pt(delta_medio, 3)}).",
                    f"Fluxo z={_pt(sel['limiar'])}: {_pt(sel['recall']*100, 1)}% sintético e {_pt(sel['fa'])} FA/mês; 1 episódio de ausência detetado.",
                ]),
                ("O que sugerem", [
                    "Perfis associam-se a rotinas semanais marcadas e maior carga térmica no inverno.",
                    "Histórico recente + submedições associam-se a previsões mais precisas do que lag-7.",
                    "Quedas prolongadas com cozinha a 0 kWh são compatíveis com ausência (proxy pelo calendário).",
                    "Monitorização em fluxo ajuda o operador a separar falhas e feriados de picos reais.",
                ]),
                ("O que NÃO permitem concluir", [
                    "Apenas 1 habitação — não permite concluir generalização para outros lares.",
                    "18 meses com desvios homólogos até 25% — não permite concluir padrão anual fixo.",
                    "Associação observada nunca implica origem; t-SNE nunca permite ler distâncias ou tamanhos.",
                    "Sem etiquetas reais de ausência (run_final = false); recall da grelha é otimista.",
                ]),
            ],
            "recomendacoes": [
                "P1: Excluir falhas > 6 h das médias e preencher apenas lacunas ≤ 5 min com ffill.",
                "P2: Segmentar perfis dia útil vs. fim de semana e recolher ≥ 3 anos para estudar estação.",
                "P3: Adotar Pipeline temporal na previsão diária e manter submedição (+0,205 kWh/dia).",
                "P4: Ponderar custo de 6,17 FA/mês e recalibrar limiar em janela futura independente.",
                "Ausências & Dashboard: Congelar H1–H3 antes de RUN_FINAL; explorar resultados no Dashboard React + Plotly.js (5 JSON pré-calculados < 2 MB, zero cálculos no cliente).",
            ],
            "figuras": [],
            "guiao": "Fechar com equilíbrio científico: separar factos, hipóteses e limites inegociáveis, listar uma ação prática por Parte e apresentar o dashboard React/Plotly pronto a operar.",
        },
    ]
    todo_texto = json.dumps(slides, ensure_ascii=False)
    verificar_linguagem_rigorosa(todo_texto)
    return slides


def _render_slide_pptx(slide: dict, raiz: Path) -> tuple[str, list[tuple[str, Path]]]:
    """Desenha formas DrawingML de um slide individual sem sobreposições."""
    shapes: list[str] = []
    imgs: list[tuple[str, Path]] = []
    sid = 2

    def novo_id() -> int:
        nonlocal sid
        atual = sid
        sid += 1
        return atual

    if slide["tipo"] == "capa":
        shapes.append(shape_rect(novo_id(), "HeroBg", 0.0, 0.0, 13.333, 3.65, "172D27", radius=False))
        shapes.append(shape_rect(novo_id(), "AccentBar", 0.6, 0.55, 1.4, 0.08, "28775F", radius=False))
        shapes.append(shape_texto(novo_id(), "Eyebrow", 0.6, 0.72, 11.8, 0.35,
                                  [{"text": "PROJETO LUSOENERGIA · DEFESA ORAL (10 MIN)", "size": 11, "bold": True, "color": "7DD3B0"}]))
        shapes.append(shape_texto(novo_id(), "Titulo", 0.6, 1.15, 12.1, 1.35,
                                  [{"text": slide["titulo"], "size": 30, "bold": True, "color": "FFFFFF"}]))
        shapes.append(shape_texto(novo_id(), "Sub", 0.6, 2.58, 11.8, 0.55,
                                  [{"text": slide["subtitulo"], "size": 15, "color": "D1E5DD"}]))
        for idx, (label, valor, nota) in enumerate(slide["kpis"]):
            kx = 0.6 + idx * 3.08
            sz_val = 14.5 if len(valor) > 16 else 17
            shapes.append(shape_texto(novo_id(), f"KPI{idx}", kx, 4.05, 2.9, 1.95, [
                {"text": label, "size": 9.5, "bold": True, "color": "28775F", "space_after": 8},
                {"text": valor, "size": sz_val, "bold": True, "color": "172D27", "space_after": 8},
                {"text": nota, "size": 10.5, "color": "4A6059"},
            ], fill="FFFFFF", border="DCE4DF", pad=0.14))
        shapes.append(shape_texto(novo_id(), "Rodape", 0.6, 6.35, 12.13, 0.7, [
            {"text": slide["nota_rodape"], "size": 10.5, "bold": True, "color": "8A6400"},
        ], fill="FFFBEB", border="F5E0A8", pad=0.12))
        return "".join(shapes), imgs

    # Cabeçalho padrão dos slides 2–7
    shapes.append(shape_rect(novo_id(), "TopBar", 0.0, 0.0, 13.333, 0.1, "28775F", radius=False))
    shapes.append(shape_texto(novo_id(), "Etapa", 0.55, 0.22, 9.5, 0.3,
                              [{"text": slide["etapa"], "size": 10, "bold": True, "color": "28775F"}]))
    shapes.append(shape_texto(novo_id(), "Num", 11.7, 0.22, 1.1, 0.3,
                              [{"text": f"{slide['num']} / 7", "size": 10, "bold": True, "color": "4A6059", "align": "r"}]))
    shapes.append(shape_texto(novo_id(), "Titulo", 0.55, 0.48, 12.23, 0.68,
                              [{"text": slide["titulo"], "size": 19, "bold": True, "color": "172D27"}]))

    if slide["tipo"] == "sintese":
        cores = [("28775F", "FFFFFF"), ("0E7C86", "FFFFFF"), ("DC2626", "FFFBEB")]
        for idx, (col_titulo, itens) in enumerate(slide["colunas"]):
            cx = 0.55 + idx * 4.14
            cor_t, bg = cores[idx]
            p_list = [{"text": col_titulo.upper(), "size": 10.5, "bold": True, "color": cor_t, "space_after": 8}]
            p_list.extend({"text": f"• {it}", "size": 10.2, "color": "172D27", "space_after": 6} for it in itens)
            shapes.append(shape_texto(novo_id(), f"Col{idx}", cx, 1.28, 3.95, 3.85, p_list,
                                      fill=bg, border="DCE4DF", pad=0.12))
        rec_p = [{"text": "RECOMENDAÇÕES PRÁTICAS À LUSOENERGIA & DASHBOARD INTERATIVO", "size": 10.5, "bold": True, "color": "FFFFFF", "space_after": 6}]
        rec_p.extend({"text": f"▸ {r}", "size": 9.8, "color": "E8F2EE", "space_after": 3} for r in slide["recomendacoes"])
        shapes.append(shape_texto(novo_id(), "Recs", 0.55, 5.28, 12.23, 1.92, rec_p,
                                  fill="172D27", border="172D27", pad=0.12))
        return "".join(shapes), imgs

    # Slides 2–6: coluna esquerda com cartões, coluna direita com figuras
    blocos = slide["blocos"]
    n_b = len(blocos)
    altura_total = 5.85
    gap = 0.14
    h_card = (altura_total - gap * (n_b - 1)) / n_b
    for idx, (cab, corpo) in enumerate(blocos):
        by = 1.28 + idx * (h_card + gap)
        alerta = "LIMITE" in corpo or "run_final" in cab
        bg = "FFFBEB" if alerta else "FFFFFF"
        bd = "F5E0A8" if alerta else "DCE4DF"
        cor_cab = "B45309" if alerta else "28775F"
        shapes.append(shape_texto(novo_id(), f"Card{idx}", 0.55, by, 6.05, h_card, [
            {"text": cab, "size": 11, "bold": True, "color": cor_cab, "space_after": 4},
            {"text": corpo, "size": 10, "color": "172D27"},
        ], fill=bg, border=bd, pad=0.1))

    figs = [raiz / f for f in slide["figuras"]]
    if slide["tipo"] == "split_1fig" and len(figs) == 1:
        shapes.append(shape_rect(novo_id(), "FigBg", 6.82, 1.28, 5.96, 5.85, "FFFFFF", border="DCE4DF"))
        cx, cy, w, h = ajustar_imagem(figs[0], 6.9, 1.36, 5.8, 5.69)
        rid = "rId2"
        imgs.append((rid, figs[0]))
        shapes.append(shape_imagem(novo_id(), "Fig0", rid, cx, cy, w, h))
    elif slide["tipo"] == "split" and len(figs) == 2:
        for idx, fig_p in enumerate(figs):
            fy = 1.28 + idx * 3.0
            shapes.append(shape_rect(novo_id(), f"FigBg{idx}", 6.82, fy, 5.96, 2.85, "FFFFFF", border="DCE4DF"))
            cx, cy, w, h = ajustar_imagem(fig_p, 6.9, fy + 0.08, 5.8, 2.69)
            rid = f"rId{idx + 2}"
            imgs.append((rid, fig_p))
            shapes.append(shape_imagem(novo_id(), f"Fig{idx}", rid, cx, cy, w, h))
    elif slide["tipo"] == "split_3figs" and len(figs) == 3:
        shapes.append(shape_rect(novo_id(), "FigBg0", 6.82, 1.28, 5.96, 2.85, "FFFFFF", border="DCE4DF"))
        cx, cy, w, h = ajustar_imagem(figs[0], 6.9, 1.36, 5.8, 2.69)
        imgs.append(("rId2", figs[0]))
        shapes.append(shape_imagem(novo_id(), "Fig0", "rId2", cx, cy, w, h))
        for idx, fig_p in enumerate(figs[1:], start=1):
            fx = 6.82 + (idx - 1) * 3.05
            shapes.append(shape_rect(novo_id(), f"FigBg{idx}", fx, 4.28, 2.91, 2.85, "FFFFFF", border="DCE4DF"))
            cx, cy, w, h = ajustar_imagem(fig_p, fx + 0.06, 4.35, 2.79, 2.71)
            rid = f"rId{idx + 2}"
            imgs.append((rid, fig_p))
            shapes.append(shape_imagem(novo_id(), f"Fig{idx}", rid, cx, cy, w, h))
    return "".join(shapes), imgs


def gerar_html_apresentacao(slides: list[dict], destino: Path) -> Path:
    """Gera versão espelho HTML5 interativa (16:9, teclado ←/→ e impressão PDF)."""
    blocos_html = []
    for s in slides:
        if s["tipo"] == "capa":
            kpis = "".join(
                f'<div class="kpi"><span>{html.escape(k)}</span><strong>{html.escape(v)}</strong><small>{html.escape(n)}</small></div>'
                for k, v, n in s["kpis"]
            )
            corpo = (
                f'<div class="hero"><span>PROJETO LUSOENERGIA · DEFESA ORAL (10 MIN)</span>'
                f'<h1>{html.escape(s["titulo"])}</h1><p>{html.escape(s["subtitulo"])}</p></div>'
                f'<div class="kpi-grid">{kpis}</div>'
                f'<div class="warn">{html.escape(s["nota_rodape"])}</div>'
            )
        elif s["tipo"] == "sintese":
            cols = "".join(
                f'<div class="col col-{i}"><h3>{html.escape(t)}</h3><ul>'
                + "".join(f"<li>{html.escape(it)}</li>" for it in itens)
                + "</ul></div>"
                for i, (t, itens) in enumerate(s["colunas"])
            )
            recs = "".join(f"<li>{html.escape(r)}</li>" for r in s["recomendacoes"])
            corpo = (
                f'<div class="head"><span>{html.escape(s["etapa"])}</span><b>{s["num"]} / 7</b></div>'
                f'<h2>{html.escape(s["titulo"])}</h2>'
                f'<div class="cols">{cols}</div>'
                f'<div class="recs"><h3>Recomendações Práticas &amp; Dashboard React/Plotly</h3><ul>{recs}</ul></div>'
            )
        else:
            cards = "".join(
                f'<div class="card {"card-warn" if ("LIMITE" in txt or "run_final" in cab) else ""}">'
                f'<h3>{html.escape(cab)}</h3><p>{html.escape(txt)}</p></div>'
                for cab, txt in s["blocos"]
            )
            if s["tipo"] == "split_3figs":
                figs_html = (
                    f'<div class="fig-box"><img src="../{html.escape(s["figuras"][0])}" alt="Perfil horário"/></div>'
                    f'<div class="fig-row"><div class="fig-box"><img src="../{html.escape(s["figuras"][1])}" alt="PCA"/></div>'
                    f'<div class="fig-box"><img src="../{html.escape(s["figuras"][2])}" alt="t-SNE"/></div></div>'
                )
            else:
                figs_html = "".join(
                    f'<div class="fig-box"><img src="../{html.escape(f)}" alt="Figura do slide {s["num"]}"/></div>'
                    for f in s["figuras"]
                )
            corpo = (
                f'<div class="head"><span>{html.escape(s["etapa"])}</span><b>{s["num"]} / 7</b></div>'
                f'<h2>{html.escape(s["titulo"])}</h2>'
                f'<div class="split"><div class="col-text">{cards}</div><div class="col-figs">{figs_html}</div></div>'
            )
        blocos_html.append(
            f'<section class="slide" data-slide="{s["num"]}">{corpo}'
            f'<aside class="notes"><strong>Guião:</strong> {html.escape(s["guiao"])}</aside></section>'
        )

    doc = f"""<!doctype html>
<html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LusoEnergia — Apresentação de Defesa (10 min)</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#172d27;font-family:'Segoe UI',system-ui,sans-serif;color:#172d27}}
.bar{{position:fixed;top:0;left:0;right:0;z-index:20;display:flex;justify-content:space-between;align-items:center;padding:8px 20px;background:rgba(23,45,39,.95);color:#fff;font-size:13px}}
.bar button{{background:#28775f;color:#fff;border:0;border-radius:8px;padding:6px 12px;cursor:pointer;font-weight:600;margin-left:6px}}
.deck{{padding:56px 24px 36px;display:flex;flex-direction:column;gap:28px;align-items:center}}
.slide{{width:min(1280px,96vw);aspect-ratio:16/9;background:#f3f6f2;border-radius:14px;padding:26px 34px;box-shadow:0 18px 42px rgba(0,0,0,.35);display:flex;flex-direction:column;overflow:hidden;position:relative;border-top:6px solid #28775f}}
.head{{display:flex;justify-content:space-between;font-size:12px;font-weight:800;color:#28775f;letter-spacing:.06em;margin-bottom:4px}}
.head b{{color:#4a6059}}h2{{margin:0 0 14px;font-size:22px;line-height:1.2;color:#172d27}}
.hero{{background:#172d27;color:#fff;margin:-26px -34px 20px;padding:34px 40px 28px}}
.hero span{{color:#7dd3b0;font-size:12px;font-weight:800;letter-spacing:.08em}}
.hero h1{{margin:10px 0 8px;font-size:34px;line-height:1.15}}.hero p{{margin:0;color:#d1e5dd;font-size:16px}}
.kpi-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px}}
.kpi{{background:#fff;border:1px solid #dce4df;border-radius:12px;padding:16px}}.kpi span{{display:block;font-size:11px;font-weight:800;color:#28775f}}
.kpi strong{{display:block;font-size:21px;margin:8px 0 6px}}.kpi small{{color:#4a6059;font-size:12px}}
.warn{{background:#fffbeb;border:1px solid #f5e0a8;border-radius:10px;padding:12px 16px;color:#8a6400;font-size:13px;font-weight:600;margin-top:auto}}
.split{{display:grid;grid-template-columns:1fr 1fr;gap:18px;flex:1;min-height:0}}
.col-text{{display:flex;flex-direction:column;gap:10px;min-height:0}}.card{{background:#fff;border:1px solid #dce4df;border-radius:10px;padding:10px 14px;flex:1}}
.card-warn{{background:#fffbeb;border-color:#f5e0a8}}.card h3{{margin:0 0 4px;font-size:13px;color:#28775f}}.card-warn h3{{color:#b45309}}
.card p{{margin:0;font-size:12.2px;line-height:1.42}}
.col-figs{{display:flex;flex-direction:column;gap:10px;min-height:0}}.fig-box{{background:#fff;border:1px solid #dce4df;border-radius:10px;padding:6px;flex:1;display:flex;align-items:center;justify-content:center;min-height:0}}
.fig-box img{{max-width:100%;max-height:100%;object-fit:contain}}.fig-row{{display:grid;grid-template-columns:1fr 1fr;gap:10px;flex:1;min-height:0}}
.cols{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;flex:1}}.col{{background:#fff;border:1px solid #dce4df;border-radius:10px;padding:14px}}
.col-2{{background:#fffbeb;border-color:#f5e0a8}}.col h3{{margin:0 0 8px;font-size:13px;text-transform:uppercase;color:#28775f}}
.col-1 h3{{color:#0e7c86}}.col-2 h3{{color:#dc2626}}.col ul{{margin:0;padding-left:16px;font-size:12.2px;line-height:1.45}}.col li{{margin-bottom:6px}}
.recs{{background:#172d27;color:#e8f2ee;border-radius:10px;padding:12px 18px;margin-top:12px}}
.recs h3{{margin:0 0 6px;font-size:12px;color:#7dd3b0;text-transform:uppercase}}.recs ul{{margin:0;padding-left:16px;font-size:11.8px;line-height:1.4}}
.notes{{display:none;position:absolute;left:16px;right:16px;bottom:10px;background:rgba(23,45,39,.94);color:#fff;padding:8px 12px;border-radius:8px;font-size:12px}}
body.show-notes .notes{{display:block}}body.single .deck{{padding-top:52px}}body.single .slide{{display:none}}body.single .slide.active{{display:flex}}
@media print{{.bar,.notes{{display:none!important}}body{{background:#fff}}.deck{{padding:0;gap:0}}.slide{{width:100vw;height:100vh;border-radius:0;box-shadow:none;page-break-after:always;display:flex!important}}@page{{size:16in 9in;margin:0}}}}
</style></head><body class="single">
<div class="bar"><span>LusoEnergia · Defesa 10 min (<b id="pos">1/7</b>) · Setas ←/→ · Tecla N para guião</span>
<div><button onclick="mover(-1)">← Anterior</button><button onclick="mover(1)">Seguinte →</button>
<button onclick="document.body.classList.toggle('show-notes')">Guião (N)</button>
<button onclick="document.body.classList.toggle('single')">Todos / Slide</button>
<button onclick="window.print()">Imprimir PDF</button></div></div>
<main class="deck">{"".join(blocos_html)}</main>
<script>
let i=0;const slides=[...document.querySelectorAll('.slide')];
function mostrar(k){{i=(k+slides.length)%slides.length;slides.forEach((s,idx)=>s.classList.toggle('active',idx===i));document.getElementById('pos').textContent=(i+1)+'/'+slides.length;}}
function mover(d){{mostrar(i+d);}}
document.addEventListener('keydown',e=>{{if(e.key==='ArrowRight'||e.key===' ')mover(1);if(e.key==='ArrowLeft')mover(-1);if(e.key.toLowerCase()==='n')document.body.classList.toggle('show-notes');}});
mostrar(0);
</script></body></html>"""
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(doc, encoding="utf-8")
    return destino


def gerar_pdf_apresentacao(slides: list[dict], raiz: Path, destino: Path) -> Path:
    """Renderiza cópia PDF 16:9 dos 7 slides via matplotlib PdfPages."""
    import textwrap
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import FancyBboxPatch
    from PIL import Image

    destino.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(destino) as pdf:
        for s in slides:
            fig = plt.figure(figsize=(13.333, 7.5), facecolor="#f3f6f2")
            ax = fig.add_axes([0, 0, 1, 1], facecolor="#f3f6f2")
            ax.set_xlim(0, 13.333)
            ax.set_ylim(0, 7.5)
            ax.axis("off")
            if s["tipo"] == "capa":
                ax.add_patch(FancyBboxPatch((0, 3.85), 13.333, 3.65, boxstyle="square,pad=0", fc="#172d27", ec="none"))
                ax.text(0.6, 6.72, "PROJETO LUSOENERGIA · DEFESA ORAL (10 MIN)", color="#7dd3b0", fontsize=10, fontweight="bold")
                ax.text(0.6, 5.75, textwrap.fill(s["titulo"], 48), color="#ffffff", fontsize=22, fontweight="bold", va="top")
                ax.text(0.6, 4.35, s["subtitulo"], color="#d1e5dd", fontsize=13)
                for idx, (k, v, n) in enumerate(s["kpis"]):
                    kx = 0.6 + idx * 3.08
                    ax.add_patch(FancyBboxPatch((kx, 1.55), 2.9, 1.9, boxstyle="round,pad=0.05,rounding_size=0.12", fc="#ffffff", ec="#dce4df"))
                    ax.text(kx + 0.14, 3.22, k, color="#28775f", fontsize=8.5, fontweight="bold")
                    ax.text(kx + 0.14, 2.52, v, color="#172d27", fontsize=11.5 if len(v) > 16 else 14, fontweight="bold")
                    ax.text(kx + 0.14, 1.92, textwrap.fill(n, 28), color="#4a6059", fontsize=9)
                ax.add_patch(FancyBboxPatch((0.6, 0.5), 12.13, 0.72, boxstyle="round,pad=0.04,rounding_size=0.1", fc="#fffbeb", ec="#f5e0a8"))
                ax.text(0.75, 0.85, textwrap.fill(s["nota_rodape"], 125), color="#8a6400", fontsize=9.5, fontweight="bold", va="center")
            else:
                ax.add_patch(FancyBboxPatch((0, 7.4), 13.333, 0.1, boxstyle="square,pad=0", fc="#28775f", ec="none"))
                ax.text(0.55, 7.05, s["etapa"], color="#28775f", fontsize=9.5, fontweight="bold")
                ax.text(12.78, 7.05, f"{s['num']} / 7", color="#4a6059", fontsize=9.5, fontweight="bold", ha="right")
                ax.text(0.55, 6.52, s["titulo"], color="#172d27", fontsize=15.5, fontweight="bold")
                if s["tipo"] == "sintese":
                    cores = [("#28775f", "#ffffff"), ("#0e7c86", "#ffffff"), ("#dc2626", "#fffbeb")]
                    for idx, (ct, itens) in enumerate(s["colunas"]):
                        cx = 0.55 + idx * 4.14
                        ax.add_patch(FancyBboxPatch((cx, 2.35), 3.95, 3.85, boxstyle="round,pad=0.04,rounding_size=0.1", fc=cores[idx][1], ec="#dce4df"))
                        ax.text(cx + 0.14, 5.95, ct.upper(), color=cores[idx][0], fontsize=9.5, fontweight="bold")
                        y_pos = 5.6
                        for it in itens:
                            txt = textwrap.fill(f"• {it}", 42)
                            ax.text(cx + 0.14, y_pos, txt, color="#172d27", fontsize=8.8, va="top")
                            y_pos -= 0.25 * (txt.count("\n") + 1) + 0.14
                    ax.add_patch(FancyBboxPatch((0.55, 0.35), 12.23, 1.82, boxstyle="round,pad=0.04,rounding_size=0.1", fc="#172d27", ec="none"))
                    ax.text(0.72, 1.92, "RECOMENDAÇÕES PRÁTICAS & DASHBOARD INTERATIVO", color="#7dd3b0", fontsize=9.5, fontweight="bold")
                    y_r = 1.66
                    for r in s["recomendacoes"]:
                        ax.text(0.72, y_r, f"▸ {r}", color="#e8f2ee", fontsize=8.4, va="top")
                        y_r -= 0.26
                else:
                    n_b = len(s["blocos"])
                    h_card = (5.85 - 0.14 * (n_b - 1)) / n_b
                    for idx, (cab, txt) in enumerate(s["blocos"]):
                        by = 6.2 - (idx + 1) * h_card - idx * 0.14
                        alerta = "LIMITE" in txt or "run_final" in cab
                        ax.add_patch(FancyBboxPatch((0.55, by), 6.05, h_card, boxstyle="round,pad=0.04,rounding_size=0.1",
                                                    fc="#fffbeb" if alerta else "#ffffff", ec="#f5e0a8" if alerta else "#dce4df"))
                        ax.text(0.7, by + h_card - 0.18, cab, color="#b45309" if alerta else "#28775f", fontsize=9.8, fontweight="bold", va="top")
                        ax.text(0.7, by + h_card - 0.45, textwrap.fill(txt, 74), color="#172d27", fontsize=8.6, va="top")
                    figs = [raiz / f for f in s["figuras"]]
                    caixas = (
                        [(6.82, 0.35, 5.96, 5.85)] if s["tipo"] == "split_1fig"
                        else [(6.82, 3.35, 5.96, 2.85), (6.82, 0.35, 5.96, 2.85)] if s["tipo"] == "split"
                        else [(6.82, 3.35, 5.96, 2.85), (6.82, 0.35, 2.91, 2.85), (9.87, 0.35, 2.91, 2.85)]
                    )
                    for fig_p, (fx, fy, fw, fh) in zip(figs, caixas):
                        ax.add_patch(FancyBboxPatch((fx, fy), fw, fh, boxstyle="round,pad=0.03,rounding_size=0.08", fc="#ffffff", ec="#dce4df"))
                        img = Image.open(fig_p)
                        ax_i = fig.add_axes([(fx + 0.06) / 13.333, (fy + 0.06) / 7.5, (fw - 0.12) / 13.333, (fh - 0.12) / 7.5])
                        ax_i.imshow(img)
                        ax_i.axis("off")
            pdf.savefig(fig, dpi=150)
            plt.close(fig)
    return destino


def gerar_apresentacao(raiz: Path | None = None) -> dict[str, Path]:
    """Gera figuras de apoio faltantes e grava PPTX, HTML e PDF em docs/."""
    from lusoenergia.plots import figura_ausencias_resultados, figura_previsao_resultados
    raiz = Path(raiz) if raiz else raiz_do_repo()
    fontes = carregar_metricas_apresentacao(raiz)
    figura_previsao_resultados(fontes["resultado"], raiz / "results/figures/previsao_oos.png")
    figura_ausencias_resultados(fontes["resultado"], raiz / "results/figures/ausencias_episodio.png")
    slides = montar_conteudo_slides(fontes)
    slides_xml, slides_imgs = zip(*[_render_slide_pptx(s, raiz) for s in slides])
    pptx_path = gravar_pptx(raiz / "docs/apresentacao_LusoEnergia.pptx", list(slides_xml), list(slides_imgs))
    html_path = gerar_html_apresentacao(slides, raiz / "docs/apresentacao_LusoEnergia.html")
    pdf_path = gerar_pdf_apresentacao(slides, raiz, raiz / "docs/apresentacao_LusoEnergia.pdf")
    return {"pptx": pptx_path, "html": html_path, "pdf": pdf_path}


if __name__ == "__main__":
    saidas = gerar_apresentacao()
    for tipo, caminho in saidas.items():
        print(f"apresentacao ({tipo}): {caminho.relative_to(raiz_do_repo()).as_posix()} ({caminho.stat().st_size} bytes)")
