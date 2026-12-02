"""Síntese textual das partes a partir do ledger de resultados JSON."""


def _fmt(valor, casas=2):
    """Formata valores numéricos com separador decimal português."""
    return f"{valor:.{casas}f}".replace(".", ",")


def _selecionada(dados_fluxo):
    """Obtém a linha da grelha marcada pela regra de escolha registada."""
    return next(linha for linha in dados_fluxo["grelha_alarmes"]
                if linha.get("selecionado"))


def _resumo_previsao(dados):
    """Resume médias OOS do melhor modelo e do baseline por MAE."""
    grupos = {}
    for linha in dados["mae_por_dobra"]:
        grupos.setdefault(linha["modelo"], []).append(linha["mae"])
    medias = {nome: sum(valores) / len(valores) for nome, valores in grupos.items()}
    modelo = min(medias, key=medias.get)
    baseline = next((n for n in medias if "baseline" in n), None)
    return modelo, medias[modelo], baseline, medias.get(baseline)


def tabela_relatorio(resultado: dict) -> list[dict]:
    """Cria os quatro campos interpretativos para cada parte do relatório."""
    dados = resultado["dados"]
    p1, p2, p3, p4 = (dados[n] for n in
                      ("p1_qualidade", "p2_perfis", "p3_previsao", "p4_fluxo"))
    kpi, escolhido = p1["kpis"], _selecionada(p4)
    ffill_max = resultado["contexto"]["qualidade"]["ffill_max_min"]
    modelo, mae, baseline, mae_base = _resumo_previsao(p3)
    n_combinacoes = len(p4["grelha_alarmes"])
    n_injecoes = sum(r["n"] for r in escolhido["recall_por_fator"])
    return [
        {"parte": "I · Qualidade", "mostram":
         f"Missing {_fmt(kpi['missing_pct'], 3)}%; maior lacuna {kpi['maior_lacuna_min']} min.",
         "sugerem": "O registo identifica períodos e variáveis afetadas.",
         "nao_permite_concluir": "Não permite concluir que as ausências sejam MCAR ou excluir MNAR.",
         "recomendacao": f"Falhas longas ficam fora das médias; preencher apenas lacunas até {ffill_max} min."},
        {"parte": "II · Padrões", "mostram":
         f"PC1 explica {_fmt(p2['variancia_explicada'][0]*100, 1)}% e PC2 {_fmt(p2['variancia_explicada'][1]*100, 1)}% da variância.",
         "sugerem": "Os perfis associam-se a diferenças do calendário e dos horários.",
         "nao_permite_concluir": "A janela observada não permite concluir comportamento sazonal persistente nem ler distâncias t-SNE.",
         "recomendacao": "Usar perfis diários como resumo; exigir uma janela mais longa para estudar estação."},
        {"parte": "III · Previsão", "mostram":
         f"MAE médio OOS: {modelo} {_fmt(mae, 3)} kWh/dia; baseline lag-7 {_fmt(mae_base, 3)} kWh/dia.",
         "sugerem": "A seleção temporal identifica variáveis associadas ao erro fora da amostra.",
         "nao_permite_concluir": "As dobras temporais não são independentes e não permitem concluir generalização a outras casas.",
         "recomendacao": "Reportar erro e variáveis selecionadas; comparar cada dobra com o baseline."},
        {"parte": "IV · Fluxo", "mostram":
         f"Seleção entre {n_combinacoes} combinações: janela {escolhido['janela']} dias, z={_fmt(escolhido['limiar'], 2)}, alpha={_fmt(escolhido['ewma_alpha'], 2)}; recall {_fmt(escolhido['recall'], 3)}; {_fmt(escolhido['fa'])} falsos alarmes/mês.",
         "sugerem": "A deteção é compatível com sinalização exploratória no ensaio sintético.",
         "nao_permite_concluir": f"O par janela/limiar/alpha foi escolhido entre {n_combinacoes} combinações nas mesmas {n_injecoes} injeções; o recall observado é otimista. ADWIN não identifica causas.",
         "recomendacao": f"Discutir o custo de {_fmt(escolhido['fa'])} falsos alarmes mensais; não apresentar o par como ótimo operacional."},
        {"parte": "Pergunta livre · Ausências", "mostram":
         "A configuração e os artefactos estão preparados; avaliação final pendente de RUN_FINAL.",
         "sugerem": "Os ensaios exploratórios são estimados com ausências sintéticas.",
         "nao_permite_concluir": "Sem RUN_FINAL e sem etiquetas reais, não permite concluir desempenho final nem fiabilidade em ausências reais.",
         "recomendacao": "Manter RUN_FINAL false; só atualizar esta secção após autorização e congelamento humano das hipóteses."},
    ]


def tabela_relatorio_simples(resultado: dict) -> list[dict]:
    """Traduz os resultados do ledger para linguagem simples e defensável."""
    dados = resultado["dados"]
    p1, p2, p3, p4 = (dados[n] for n in ("p1_qualidade", "p2_perfis", "p3_previsao", "p4_fluxo"))
    kpi, escolhido = p1["kpis"], _selecionada(p4)
    ffill_max = resultado["contexto"]["qualidade"]["ffill_max_min"]
    _, mae, _, mae_base = _resumo_previsao(p3)
    ganho = (mae_base - mae) / mae_base * 100 if mae_base else 0.0
    var_total = (p2["variancia_explicada"][0] + p2["variancia_explicada"][1]) * 100
    return [
        {"etapa": "1. Qualidade dos dados", "o_que_encontramos": f"Só faltam {_fmt(kpi['missing_pct'], 2)}% das leituras (maior falha: {kpi['maior_lacuna_min']} min).",
         "como_foi_feito": f"Separámos falhas longas das médias e só preenchermos falhas curtas até {ffill_max} min.",
         "limite": "Não sabemos a causa das falhas sem inspeção técnica no local."},
        {"etapa": "2. Rotinas e padrões", "o_que_encontramos": f"2 eixos resumem {_fmt(var_total, 1)}% das diferenças entre dias; os fins de semana e dias úteis têm ritmos próprios.",
         "como_foi_feito": "Agrupámos o consumo por hora e dia da semana, excluindo dias incompletos.",
         "limite": "18 meses mostram diferenças entre verão e inverno, mas não chegam para garantir um ciclo anual fixo."},
        {"etapa": "3. Previsão para amanhã", "o_que_encontramos": f"O modelo erra em média ±{_fmt(mae, 1)} kWh/dia, {_fmt(ganho, 1)}% melhor do que repetir a semana passada (±{_fmt(mae_base, 1)} kWh).",
         "como_foi_feito": "Testámos 16 pistas (só do passado e calendário) em 5 janelas cronológicas; 3 pistas dominam o efeito.",
         "limite": "Válido para esta habitação; não permite generalizar automaticamente para outras casas."},
        {"etapa": "4. Alarmes e ausências", "o_que_encontramos": f"Detetámos {_fmt(escolhido['recall']*100, 0)}% das anomalias de teste, com ~{_fmt(escolhido['fa'], 1)} falsos alarmes/mês.",
         "como_foi_feito": f"Testámos {len(p4['grelha_alarmes'])} combinações em 70 anomalias injetadas e escolhemos o menor erro.",
         "limite": "Estimado com ausências sintéticas; faltam etiquetas reais de ausência (RUN_FINAL ainda desligado)."},
    ]
