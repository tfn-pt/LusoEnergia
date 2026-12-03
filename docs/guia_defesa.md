# Guia Rápido para Defesa Oral — LusoEnergia

Este resumo traduz os resultados técnicos para linguagem natural, pronta a explicar em voz alta (para gestor de energia, operador e júri).

## 1. Âmbito e regras que nunca foram quebradas
- **Uma única habitação** do dataset UCI (*Individual Household Electric Power Consumption*), leituras ao minuto, janela fixa `[2007-02-01, 2008-08-01)` (18 meses, **787.680 minutos**, **544 dias válidos** de 547), seed fixa **107742**.
- **Sem fuga temporal nem dados inventados:** o carregador (`io.py`) valida 7 contratos e não imputa valores. As lacunas seguem 3 escalões: `<= 5 min` usa `ffill(limit=5)` (nunca interpolação do futuro); `5 min a 6 h` fica `NaN` e o dia só conta com cobertura `>= 80%`; `> 6 h` é marcado como **falha de medição** e nunca como consumo zero.
- **Linguagem rigorosa:** falamos sempre em *"associa-se a"*, *"é compatível com"*, *"não permite concluir"*, *"estimado com ausências sintéticas"* e *"proxy pelo calendário"*. Nunca afirmamos *"causa"*, *"prova"* ou *"ciclo anual estável"*.

## 2. Os 5 padrões escondidos mais fáceis de contar na defesa
1. **A casa muda de horário ao fim de semana:** consome **+22,5%** (30,2 vs. 24,6 kWh/dia). Nos dias úteis há um pico matinal claro às **07h** (1,66 kWh/h); ao fim de semana o consumo às 07h cai para menos de metade (**−53%**), mas dispara à tarde (**+82% às 14h**) e na madrugada de domingo (4,67 kWh entre 00h e 06h). Além disso, a cozinha quase duplica ao fim de semana e a lavandaria concentra-se à **terça-feira e ao domingo**.
2. **Mais de metade da fatura (52,2%) está fora das 3 submedições:** `Sub_metering_3` (termoacumulador/ar condicionado) pesa **32,6%** e acompanha o frio do inverno; `Sub_metering_2` (lavandaria/frigorífico) pesa **8,5%**; `Sub_metering_1` (cozinha) pesa **6,8%**; os restantes **52,2%** correspondem a iluminação, tomadas e equipamentos não submedidos.
3. **10 dias extremos — todos no inverno, 8 ao fim de semana, e nenhum foi apagado:** todos os dias acima do limiar IQR/MAD ocorreram em meses frios (6 em fev/2007, 3 em mar/2007, 1 em 29/12/2007). O máximo foi **03/02/2007 (67,16 kWh)**, mais do dobro da mediana dos sábados, com **17,58 kWh só na madrugada (00h–06h)** e 17,83 kWh em termoacumulador/AC. Mantêm-se na série com hipóteses contextuais.
4. **Por que 18 meses não permitem concluir padrão anual estável:** nos 6 meses que se repetem nos dois anos (fev–jul), o consumo variou **−15,7% em fevereiro** (33,6 vs. 28,4 kWh/dia), mas **+24,9% em abril**, **+20,3% em junho** e **+19,4% em julho** em 2008 face a 2007.
5. **A grande falha de abril de 2007 explica o maior falso alarme:** 0,50% das leituras faltam no total, mas quase tudo vem de **uma única interrupção de 3.723 minutos (~62 horas)** entre 28 e 30/04/2007 (deixando 29/04 vazio e abril com 8,62% em falta). No dia seguinte (**01/05/2007**), o detetor de desvios dispara o maior alarme da série (`z = 12,15`), classificado como **falso alarme associado à falha de medição**.

## 3. O que dizer sobre cada Parte (I a IV + Pergunta Livre)
- **Parte I (Qualidade):** 99,5% de cobertura global, mas abril/2007 tem 8,62% em falta. A máscara ajuda a localizar falhas, mas **não permite concluir MCAR nem descartar MNAR**.
- **Parte II (Compreensão):** perfis dia útil vs. fim de semana, submedições, 10 outliers investigados, PCA (sobreposição parcial) e t-SNE com 3 seeds e *trustworthiness* (**ler apenas vizinhanças locais, nunca distâncias/tamanhos**).
- **Parte III (Previsão a 1 dia):** 16 features apenas de `shift(>= 1)` ou calendário, escala e seleção (`filter`, `rfe`, `lasso`) dentro de `Pipeline` com `TimeSeriesSplit(n_splits=5, gap=0)`. O melhor modelo atinge **6,02 kWh/dia** de erro médio face a **6,62 kWh/dia** do baseline `lag-7` (**melhoria de 9,2%**, vencendo em 4 de 5 dobras).
- **Parte IV (Fluxo e alarmes):** sinais A (bruto), B (resíduo semanal) e C (diferença a 7 dias), ADWIN e grelha de 330 combinações sobre 70 anomalias injetadas (14 por fator, separadas `>= 7 dias`). Combinação selecionada: janela 7 dias, `ewma_alpha=0,5`, limiar `z=1,25` (deteção sintética **84,3%**, ~**6,17 falsos alarmes/mês**). **Ressalva obrigatória:** o recall de 84,3% é otimista por seleção nas mesmas 70 injeções e 6,2 falsos alarmes/mês têm custo operacional.
- **Pergunta Livre (Deteção de Ausências):** sinaliza **24/02/2007 a 03/03/2007** (8 dias a 35% do consumo normal, **cozinha a 0,0 kWh**, coincidindo com férias escolares da Zona C). Curiosidade rica para a defesa: um ano depois (**25–28/02/2008**, também férias escolares e cozinha a 0 kWh), um bloco idêntico de 4 dias fica de fora porque os dias de partida/regresso ponteados pela `tolerancia_dias=1` fazem o `p95` ultrapassar `0,60`. Falhas de medição injetadas geram **0 falsos alarmes** de ausência (compatível com H2). `run_final` mantém-se **`false`** e H1–H3 aguardam congelamento humano antes de qualquer execução final única.

## 4. Como ler o PCA (explicação de 1 minuto)
- **O que entra:** cada dia = 24 frações horárias (somam 1). Compara-se a *forma* do dia, não o total.
- **PC1 (22,4%)** é uma balança entre *manhã cedo + noite* (07h, 20h–21h) e *meio do dia* (12h–14h). **PC1 alto** = dia que gasta sobretudo de manhã cedo e à noite e pouco ao meio do dia (compatível com casa vazia durante o dia). **PC1 baixo** = o contrário.
- **PC2 (15,4%)** opõe *manhã* (07h–09h) a *fim da tarde* (18h–20h).
- **Juntos 37,8%:** o mapa é um resumo incompleto; o sinal (+/−) de um componente é arbitrário.
- **Dia útil vs. fim de semana:** fim de semana associa-se a PC1 e PC2 mais baixos (r ≈ −0,35 e −0,40) — **separação parcial**. As estações (pelo calendário) misturam-se no mapa.
- **t-SNE:** só se lê que dias ficam vizinhos; **não** se leem distâncias entre grupos, tamanhos, densidade nem eixos.
- Figuras: `results/figures/pca_loadings.png` e `results/figures/pca_perfis.png`; números em `results/resultados.json` (`pca_leitura`, `pca_correlacoes`).
