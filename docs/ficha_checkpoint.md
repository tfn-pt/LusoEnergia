# Ficha de apoio — conversa de checkpoint (LusoEnergia)

> Para ter aberta durante a conversa. Fontes: `Enunciado/AD-ProjetoFinal-Enunciado.pdf` (§10 Calendário e checkpoints, §11 Rubrica, §12 Defesa) e `Enunciado/Biblia_do_Projeto_LusoEnergia.pdf` (gates CP1–CP3). Números lidos de `results/resultados.json` e `results/janela_medidas.json` (regra 11). Detalhe completo por CP em `docs/resumo_checkpoints_1_2_3.md`. Atualizado em 2026-11-26.

## 0. Frase de abertura (30 s)

«Analisámos **uma só habitação** (UCI, leituras ao minuto) na janela fixa **[2007-02-01, 2008-08-01)** — 18 meses, fim exclusivo, seed **107742**. Tudo corre a partir de `configs/config.yaml`, sem caminhos absolutos, com o raw verificado por SHA-256. Os dados **não permitem concluir** causas, um padrão anual que se repita, generalização a outras casas, nem fiabilidade em ausências reais.»

## 1. O que cada checkpoint exige e onde está a prova

| CP | Enunciado (§10) | Gate da Bíblia | Estado no repositório | Prova a mostrar |
|---|---|---|---|---|
| **CP1** (fim da semana 1) | Dados carregados e tipados; auditoria de qualidade esboçada. **Sem CP1 validado não há avaliação.** | Ambiente fixado nas duas máquinas · SHA-256 igual · `carregar_dados` com 7 asserts · `janela_medidas.json` · auditoria esboçada · cada um explica o carregador | ✅ código e testes · 🟡 SHA-256/ambiente na Máquina B e explicação oral (humano) | `make test`, `tests/test_loader.py`, `results/janela_medidas.json`, NB01, `results/figures/missing_diario.png` |
| **CP2** (fim da semana 3) | Partes I–II completas; **pergunta livre aprovada**; plano das Partes III–IV | NB01/NB02 limpos no gate · pergunta aprovada, calendário verificado, **H1–H3 congeladas antes do RUN_FINAL** · NB05 sem Drive · tabela de disponibilidade | ✅ NB01/NB02/NB05 no gate · 🟡 **aprovação do docente e congelamento de H1–H3 não registados** em `docs/decisoes.md` | `scripts/verify_python.sh`, `docs/pergunta_livre.md`, `data/external/ferias_zonaC.csv` |
| **CP3** (fim da semana 4) | Partes III–IV em rascunho avançado; **ensaio da narrativa do relatório** | `test_no_leakage` e `test_stream` verdes · estabilidade da seleção e ADWIN A/B/C · RUN_FINAL corrido uma vez · artefactos gerados · esqueleto do relatório e ensaio | ✅ III–IV, artefactos, NB06, apresentação · 🟡 **RUN_FINAL não corrido** (`run_final: false`, porque H1–H3 não estão congeladas) | `tests/test_no_leakage.py`, `tests/test_stream.py`, NB03/NB04/NB06, `docs/apresentacao_LusoEnergia.pdf` |

Entrega: Moodle, fim da semana 5, até às 23:59. Defesa: 10 min (problema → 3 descobertas → recomendações) + 5 min de perguntas. **Qualquer membro responde sobre qualquer célula**; a nota é individualizável até ±3 valores.

## 2. Números que convém saber de cor

| Parte | Número | De onde vem |
|---|---|---|
| I | 787 680 minutos · 547 dias (543 com perfil de 24 h para o PCA) | `janela_medidas.json`, `p2_perfis.pca` |
| I | **0,50%** dos minutos em falta (igual nas 7 variáveis: falham sempre juntas) · abril/2007 = **8,62%** | `janela_medidas.json` |
| I | **26 dias** com alguma falha; **1 dia vazio** (29/04/2007); maior falha **3 723 min** (~62 h, 28–30/04/2007) | `p1_qualidade.missing_calendario`, `kpis` |
| I | 28 lacunas: **23** ≤ 5 min · **4** de 5 min a 6 h · **1** > 6 h | `p1_qualidade.lacunas` |
| II | Fim de semana **30,20** vs. dia útil **24,65 kWh/dia** (+22,5%) | `resumo_fim_semana` |
| II | Mesmo mês 2008 vs. 2007: de **−15,7%** (fev) a **+24,9%** (abr) | `resumo_mensal.homologo` |
| II | **PC1 = 22,4%**, **PC2 = 15,4%** (juntos 37,8%) · correlação com fim de semana: **−0,345** e **−0,396** | `pca_leitura`, `pca_correlacoes` |
| III | MAE **6,02** vs. **6,62 kWh/dia** da referência lag-7 (+9,2%), melhor em **4/5** dobras · ΔMAE submedições **+0,205** | `p3_previsao` |
| IV | ADWIN: A = 4, B = 4, C = 0 mudanças · grelha de **330** combinações → janela 7 d, alpha 0,5, z = 1,25: **6,17** falsos alarmes/mês e **84,3%** de deteção sintética (otimista por seleção) | `p4_fluxo` |
| Livre | Episódio 24/02–03/03/2007 (8 dias, **35%** do normal, em férias) · **5/6** blocos de baixo consumo em férias (proxy pelo calendário) | `ausencias` |

## 3. O que mudou em 2026-11-26 (para mostrar se perguntarem)

1. **Gráfico de falhas por dia** (`results/figures/missing_diario.png` + página 1 do dashboard): passou a ser um **calendário com um quadrado por dia** (linhas = meses, colunas = dias 1–31, nenhum dia agrupado). O número em cada quadrado diz os minutos sem leitura. Tem ainda uma linha do tempo em escala log, para as falhas de 1 minuto não desaparecerem, e barras por variável, que mostram que as 7 falham juntas.
2. **Contexto sazonal**: estações meteorológicas **pelo calendário** (dez–fev inverno, …) como fundo colorido nas séries temporais (consumo diário, sinais A/B/C, previsão, falhas) e como cor dos meses. A nota acompanha sempre o gráfico: 18 meses ≈ 1,5 voltas ao ano, o que **não permite concluir** um padrão anual que se repita.
3. **PCA explicado**: figura nova `results/figures/pca_loadings.png`, mapa PC1 × PC2 colorido **por tipo de dia e por estação** (era pedido no enunciado §2.2) e cartões «PC alto / PC baixo» no dashboard. Foi também corrigido um erro antigo: o eixo y do mapa e o slide 3 diziam «PC2 … 20h», mas esse valor era a 2.ª hora mais forte do **PC1**.
4. **Textos para um público de 12 anos**: títulos-conclusão, «Como ler», exemplos concretos (1 kWh ≈ aquecedor de 1000 W durante 1 hora) e as caixas «O que isto não permite concluir».

## 4. Como explicar o PCA em voz alta (1 minuto)

1. «Cada dia vira **24 números**: a fatia da energia desse dia gasta em cada hora (somam 1). Comparamos a **forma** do dia, não o total.»
2. «Cada componente é uma **balança entre horas**. **PC1 (22,4%)** põe de um lado 07h e 20h–21h e do outro 12h–14h. Um **PC1 alto** é um dia que gasta sobretudo de manhã cedo e à noite e pouco ao meio do dia, compatível com a casa vazia durante o dia. Um **PC1 baixo** é o contrário.»
3. «**PC2 (15,4%)** opõe a manhã (07h–09h) ao fim da tarde (18h–20h).»
4. «Juntos explicam 37,8%: o mapa é um **resumo incompleto**. O sinal + / − de um componente é arbitrário.»
5. «Ser fim de semana **associa-se a** PC1 e PC2 mais baixos (r ≈ −0,35 e −0,40): mais consumo ao meio do dia e ao fim da tarde. A separação é **parcial**. Por estação, as cores misturam-se.»
6. «No **t-SNE** não se leem distâncias entre grupos, tamanhos de grupos, densidade nem eixos: só se lê que dias ficam **vizinhos** (trustworthiness ≈ 0,95 nas 3 seeds).»

## 5. Perguntas prováveis e resposta curta

| Pergunta | Resposta | Onde mostrar |
|---|---|---|
| Porque é que o KFold aleatório seria fuga? | Mistura dias futuros no treino; usamos `TimeSeriesSplit(5, gap=0)` dentro de `Pipeline`. | `src/lusoenergia/cv.py` |
| Como mostram que não há fuga? | `test_no_leakage`: multiplicar o futuro por 10 e confirmar que as variáveis passadas ficam iguais. | `tests/test_no_leakage.py` |
| Porque ffill ≤ 5 min e não interpolar? | Interpolar usa valores do futuro; acima de 5 min fica NaN e acima de 6 h é falha de medição (nunca zero). | NB01, página 1 |
| As falhas são MCAR? | A máscara é compatível com falha do registo (as 7 variáveis falham juntas, em blocos), mas **não permite concluir** MCAR e MNAR não é testável. | NB01 §2, `missing_diario.png` |
| O que é um PC1 alto? | Ver §4. | `pca_loadings.png` |
| Há sazonalidade anual? | Os meses frios associam-se a mais consumo, mas o mesmo mês variou de −15,7% a +24,9% entre anos: 18 meses não chegam. | `serie_diaria_lacunas.png`, página 2 |
| Porque ADWIN dispara em A e não em C? | O sinal A acompanha a mudança de nível sazonal; B e C retiram o padrão semanal e o lag-7. | `sinais_abc_diarios.png` |
| O recall de 84,3% é fiável? | É otimista: foi medido nas mesmas 70 injeções usadas para escolher a combinação. | página 4 |
| Como medem a deteção de ausências sem etiquetas? | Com ausências sintéticas e precisão proxy pelo calendário; `run_final` continua `false`. | NB05, `docs/pergunta_livre.md` |
| Onde declaram a IA? | `docs/ai_log.md`, uma linha por bloco. | — |

## 6. Decisões e pendências humanas (levar para a conversa)

- **Pergunta livre**: confirmar a aprovação do docente e **congelar H1–H3** em `docs/decisoes.md` antes do único `RUN_FINAL` (commit próprio `RUN_FINAL ausencias`). Até lá, `recall_por_fracao` fica vazio.
- **PCA vs. enunciado §2.2**: o enunciado pede «padronizar», «2–3 primeiros componentes» e «scree plot». Atualmente os perfis são normalizados por dia (soma = 1, com centragem pelo PCA), há **2** componentes e **não há scree plot**. Decidir se se acrescenta PC3 + scree plot e/ou `StandardScaler`, ou se se justifica a escolha atual por escrito. Qualquer das alterações muda os números do PCA.
- **Desvio de 100 → 70 anomalias injetadas**: está registado; confirmar com o docente que é aceite.
- **`src/lusoenergia/api.py` (FastAPI)**: desvio ao plano ainda sem decisão.
- **Anexo fora da janela / `data/raw` no ZIP**: aceitação do docente pendente (Bíblia, «Por confirmar»).
- **Ambiente macOS**: o `.pth` editável volta a ficar `hidden` (o Python 3.13 ignora-o). Corrigido de forma robusta no `scripts/verify_python.sh` (`PYTHONPATH` absoluto + venv no `PATH`); rever esta alteração ao gate.
- **Notebooks por checkpoint**: `notebooks/checkpoints/CP1…CP4` servem de guião de leitura para a conversa (contexto, números, figuras, limites).
- **Revisão humana** das alterações de 2026-11-26 (§3) e explicação oral por cada membro (regra 12).

## 7. Comandos de prova (colar a saída verde)

```bash
make lint-paths && make test          # 130 passed
make verify_python                    # lint + pytest + NB01–NB06
make verify_dashboard                 # npm ci + build + contrato JSON e linguagem
make determinism                      # seeds reproduzíveis
make dashboard                        # demo local (http://127.0.0.1:5173)
```
