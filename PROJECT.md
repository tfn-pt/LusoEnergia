# LusoEnergia — estado do projecto

**Repositório:** `github.com/tfn-pt/LusoEnergia` · **Janela:** `[2007-02-01, 2008-08-01)` · **Seed:** 107742 · **Equipa:** EC e TN · **Actualizado:** 2026-11-13  
**Estado global:** CP1 PASSADO NA MÁQUINA A, falta confirmação humana e da Máquina B. W1–W5 concluídas localmente; gates de clone limpo verdes, confirmação humana do CP1 pendente.

> **Histórico:** a primeira tentativa parou porque o comando global não apontava para o venv. Por instrução posterior, a execução passou a usar `.venv\Scripts\python.exe`; o prefixo foi confirmado e a Fase 0 retomada.

## Provas da retoma e CP1 local — 2026-11-11

| Gate / tarefa | Prova observada | Estado |
|---|---|---|
| Venv e instalação | `.venv\Scripts\python.exe -c "import sys; print(sys.prefix)"` → raiz termina em `LusoEnergia\.venv`; `-m pip install -e .` → `Successfully installed ... lusoenergia-0.1.0`. | ✅ |
| Smoke test | Script de importações, `ADWIN` com 100 valores, t-SNE com 50 pontos, `holidays.France()`, `TimeSeriesSplit`, parquet de ida e volta → `SMOKE PASS 2.3.3 2.4.6 1.9.1 0.26.1`. | ✅ |
| Ambiente | `pip freeze` no venv gravado em `requirements.txt`, 130 linhas, todas com `==`; removida apenas a linha editable local `lusoenergia`. Python 3.11.9, pandas 2.3.3. | ✅ na Máquina A |
| Raw e hash | SHA-256 calculado: `4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7`; igual a `data/checksums.txt`. Ficheiro raw: 132960755 bytes. | ✅ na Máquina A |
| Loader e JSON | `.venv\Scripts\python.exe -c ... carregar_dados(..., usar_cache=False)` → `LOADER PASS 787680`, fronteiras de 2007-02-01 00:00 a 2008-07-31 23:59, sete colunas `float64`; janela recalculada e JSON conferido. | ✅ |
| Testes e lint | `.venv\Scripts\python.exe -m pytest -q` → `24 passed, 1 warning`; Git Bash `scripts/lint_paths.sh` → `Verificação de caminhos limpa.` | ✅ |
| NB01 / verify_python | `scripts/verify_python.sh` executado com Git Bash → pytest verde e `nbconvert` converteu `01_fundacao.ipynb`; resumo: `verify_python: verificação concluída`. | ✅ |
| Retoma W4 | `.venv\Scripts\python.exe -c "import sys; print(sys.prefix)"` → `LusoEnergia\.venv`; `.venv\Scripts\python.exe -m pytest -q` → `91 passed, 1 warning in 21.36s`; Git Bash `scripts/lint_paths.sh` → `Verificação de caminhos limpa.` | ✅ |
| Confirmação humana | segunda máquina, revisão cruzada, explicação do loader e alinhamento da rubrica/páginas continuam por confirmar. | ❓ |

**Veredicto: CP1 PASSADO NA MÁQUINA A, falta confirmação humana.** Só os gates locais foram satisfeitos; as confirmações humanas não são atribuídas ao agente.

## Legenda

✅ verificado com prova · 🟡 existe mas falta prova · ❌ falhou · ⬜ não feito · ❓ por confirmar. Nada recebe ✅ sem comando e saída na coluna «Prova».

## Estado por semana

| Semana | Estado / gate |
|---|---|
| W1 | ✅ completa localmente; CP1 aguarda confirmacao humana e da Maquina B |
| W2 | ✅ concluida localmente; verify_python terminou verde |
| W3 | ✅ concluída localmente; `verify_python` verde para NB01–NB03 e NB05; `run_final` desativado; limiares de ausências são propostas por validar |
| W4 | ✅ concluída localmente: grelha medida, seleção em commit isolado, cinco artefactos JSON gerados e NB04 validado; gates verdes |
| W5 | ✅ Dashboard, relatório, pacote e clone limpo validados localmente; confirmação humana do CP1 continua pendente |

## Semana 2 - provas locais (2026-11-11)

| Item | Prova | Estado |
|---|---|---|
| Agregacoes, cobertura e outliers | `pytest -q`: 46 passed; energia, cobertura, IQR, MAD e pivot dia x hora. | ✅ |
| PCA e t-SNE | nbconvert executou NB02; PCA, tres seeds, trustworthiness e nota interpretativa presentes. | ✅ |
| Figuras | Seis PNG W2 em `results/figures/`, produzidos por funcoes com `finalize_fig`. | ✅ |
| Gate Python | Git Bash `scripts/verify_python.sh`: `verify_python: verificacao concluida`, pytest 46 passed e notebooks 01-02 executados. | ✅ |

## Semana 3 — concluída localmente (2026-11-11)

| Item | Prova | Estado |
|---|---|---|
| Agregação diária alargada | `.venv\Scripts\python.exe -m pytest -q tests/test_agg.py` → `6 passed`; submedidas somadas/1000, noite 00:00–05:59 e tensão média; dias abaixo da cobertura ou intersectados por falha longa ficam NaN. | ✅ |
| Features e ausência de fuga | `.venv\Scripts\python.exe -m pytest -q tests/test_no_leakage.py` → `4 passed`; multiplicar o consumo desde d e seguintes por 10 não altera features anteriores. | ✅ |
| Calendário | Teste carrega férias verificadas do CSV e feriados franceses; a associação de Sceaux à Zona C é inferida pela pertença à Académie de Versailles. | ✅ local, inferência documentada |
| Contrato | Implementadas as 16 variáveis enumeradas em A.6 quando férias estão verificadas. A Bíblia diz 15, discrepância registada. Sem calendário verificado, `ferias_zonaC` é omitida (15 variáveis). | ✅ |
| Detetor e gerador de ausências | `.venv\Scripts\python.exe -m pytest -q tests/test_ausencias.py` → `11 passed`; média/p95 da razão no episódio; noites dadoras normais em ±30 dias, fora de episódios, com leak conforme fórmula do grupo. | ✅ sintético; limiares propostos |
| Ledger | Teste grava JSON com hash SHA-256 estável da configuração. Nenhum ledger de avaliação final foi criado. | ✅ função; final não executado |
| NB05 e gate W3 | Git Bash `scripts/verify_python.sh` → `91 passed, 1 warning`; NB01–NB05 executados; `verify_python: verificação concluída`. Lint limpo. | ✅ local |

Os valores da secção `ausencias` da configuração são propostas a validar na afinação até 2007-10-31; não são herdados de artefactos prévios. `ausencias.run_final` continua `false`.

## Semana 4 — implementação parcial (2026-11-11)

| Item | Prova | Estado |
|---|---|---|
| Seleção em Pipeline | `.venv\Scripts\python.exe -m pytest -q tests/test_cv.py` → `6 passed`; filtro, RFE e LassoCV; validação interna e externa temporal. | ✅ |
| Estabilidade de seleção | Teste sintético garante frequência em ≥4/5 dobras e presença em ≥2 métodos. | ✅ |
| ΔMAE das submedidas | Teste compara cinco dobras temporais com e sem cozinha, lavandaria e aquecimento. | ✅ |
| Sinais ABC, z-score e ADWIN | `.venv\Scripts\python.exe -m pytest -q tests/test_drift.py` → `8 passed`; sinais, injeções, recall Wilson, grelha e classes sintéticas. | ✅ componente |
| Replay e figura | `.venv\Scripts\python.exe -m pytest -q tests/test_stream.py tests/test_plots.py` → `14 passed`; dia completo de maior consumo, Welford/janela móvel de 60 minutos/EWMA. | ✅ |
| NB01 e NB02 | `scripts/verify_python.sh` executou os notebooks; NB01 apresenta sumário hora × dia da semana com `n`; NB02 compara pico diário com mediana do mesmo dia da semana e faz drill-down horário/submedidas com hipóteses. | ✅ |
| NB04 | Git Bash `scripts/verify_python.sh` executou replay de 60 min, A/B/C, ADWIN, 70 injeções e grelha de 330 combinações; cinco alarmes interpretados heurísticamente. | ✅ |
| IO de resultados | `.venv\Scripts\python.exe -m pytest -q tests/test_resultados.py` → `2 passed`; JSON de resultados e grelha incluem hash. | ✅ |
| Gate local de testes | Git Bash `scripts/verify_python.sh` → `103 passed, 1 warning`; NB01–NB05 executados; `verify_python: verificação concluída`; lint limpo. | ✅ |
| Contratos JSON | `.venv\Scripts\python.exe -m pytest -q tests/test_artifacts.py` → `15 passed`; P1–P4 e ausências com chaves/tipos validados. | ✅ |
| Capacidade da janela para a grelha | Diário real: 547 dias, 544 com kWh/noite; máximo de 79 datas observadas espaçadas ≥7 dias. Decisão posterior fixa N=70 para manter margem; ver prova da injeção abaixo. | ✅ medido e resolvido por decisão do grupo |
| Injeção revista | `.venv\Scripts\python.exe`: N=70; fatores `{0.5:14, 0.7:14, 1.3:14, 1.5:14, 2.0:14}`; espaçamento mínimo 7 dias; todas as datas dentro da janela. | ✅ decisão do grupo; desvio à Bíblia registado em `docs/decisoes.md` |
| Recall e IC de Wilson por fator | `.venv\Scripts\python.exe -m pytest -q tests/test_drift.py` → `6 passed`; execução real reportou 14 injeções por fator. Reportar n pequeno no NB04/relatório. | ✅ componente |
| Avaliador da grelha | `.venv\Scripts\python.exe -m pytest -q tests/test_drift.py` → `7 passed`; `grelha_zscore` mede falsos alarmes mensais, recall e IC por fator para candidatos explícitos. | ✅ função; a execução real aguarda fixação/derivação dos candidatos |
| Grelha de anomalias e alarmes | NB04 mediu 330 combinações; 84 atingiram recall ≥0,8; mínimo FA 6,1667/mês, recall 0,8429; único desempate: janela 7, alpha 0,5, limiar 1,25. | ✅ prova em `results/alarms_grid.json` |
| Grelha e seleção | NB04: 330 combinações, 84 com recall ≥0,8; mínimo 6,1667 FA/mês, recall 59/70=0,8429; único par janela 7/alpha 0,5 e limiar 1,25. | ✅ `results/alarms_grid.json` |
| Construtores de artefactos | Testes sintéticos: P1–P4, ausência de RUN_FINAL, JSON estrito e tamanho. P3 real: 30 métricas, 16 variáveis, 5 deltas, 440 previsões, 30 erros mensais. | ✅ |
| Artefactos finais dashboard | `.venv\Scripts\python.exe -m lusoenergia.artifacts` → gerou 5 JSON; validação estrita dos contratos passou; maior ficheiro 307739 bytes (<2 MB). `results/resultados.json` tem os cinco dados e hash de 64 hex. | ✅ |
| Alarmes observados | NB04: 1 pico real medido, 3 associados a feriados/férias escolares, 1 a falha; ausência e estação «sem ocorrência». Classificação heurística, não rótulos de referência. | ✅ |
| Gate W4 atualizado | Git Bash `scripts/verify_python.sh` → `103 passed, 1 warning`; NB01–NB05 executados; lint limpo; NB04 com grelha e classes. | ✅ local |
| Configuração W4 | `janela_dias=7`, `ewma_alpha=0.5`; limiar operacional z=1,25. Commit isolado posterior à grelha: `6a7e769`. | ✅ |
| Gate após redução da injeção | `.venv\Scripts\python.exe -m pytest -q` → `92 passed, 1 warning in 25.77s`; Git Bash `scripts/lint_paths.sh` → `Verificação de caminhos limpa.` | ✅ |

## Padrão observado para drill-down

O NB02 escolhe dinamicamente o dia de maior consumo válido. Uma auditoria local mediu 2007-02-03 com 67.162 kWh, cobertura completa e submedida 3 de 17.834 kWh; o padrão é exploratório, e as hipóteses no notebook não atribuem causas.

Contrato diário confirmado pelo utilizador: `kwh`, `cobertura`, `cozinha_kwh`, `lavandaria_kwh`, `aquecimento_kwh`, `noite_kwh`, `tensao_media`. `run_final` mantém-se `false`.

## Semana 1 — auditoria

### D1 — WP0

| ID | Item | Estado | Prova |
|---|---|---|---|
| 1.1 | Estrutura prevista e `.gitkeep` | ✅ | Estrutura da W1 observada por `rg --files`: README, modulos W1, notebooks, scripts, docs e resultados presentes. |
| 1.2 | `.gitignore` e dados fora do git | ✅ | `.gitignore` cobre `data/raw/`, `data/interim/`, `build/`, `.venv/`, `node_modules/`, `__pycache__/`, checkpoints; `git ls-files data/raw data/interim`: apenas os dois `.gitkeep`. |
| 1.3 | pyproject, pacote e instalação editável | ✅ | `.venv\Scripts\python.exe -m pip install -e .` terminou com `Successfully installed ... lusoenergia-0.1.0`; import correcto. |
| 1.4 | Configuração mínima | ✅ | `Get-Content configs/config.yaml`: seed, janela, URL UCI, caminhos, limiares e restantes valores previstos presentes; URL não é placeholder. |
| 1.5 | Raiz encontrada por `pyproject.toml` | ✅ | Teste de raiz a partir de `tmp_path` passou em `pytest -q`. |
| 1.6 | `ensure_raw()` descarrega e valida hash | ✅ | Teste de download ZIP/hash passa; hash do raw real coincide com manifesto. UCI dataset 235 confirma nome e URL oficial. |
| 1.7 | Scripts e alvos Makefile | 🟡 | Scripts e todos os alvos presentes. Git Bash corre scripts; executavel `make` nao existe neste PowerShell. |
| 1.8 | lint e caminhos proibidos | ✅ | Git Bash `scripts/lint_paths.sh` devolveu `Verificacao de caminhos limpa.`. |
| 1.9 | Revisão PR e protecção de main | ❓ | Branch local/remota observada é `feat/w1-cp1-fundacao`; nenhum registo de aprovação; `gh` indisponível. |
| 1.10 | Dicionário de dados | ✅ | Dicionario de dados cobre as nove colunas, unidades, significado e tipo. |
| 1.11 | SHA-256 igual nas duas máquinas | ❓ | Sem registo da segunda máquina. |

### D3 — carregador

| ID | Item | Estado | Prova |
|---|---|---|---|
| 3.1 | Leitura, conversão e cache do carregador | ✅ | Loader real devolveu 787680 linhas; parser, janela, float64 e cache verificados. |
| 3.2 | Sete asserts dentro de `carregar_dados` | ✅ | 26 testes cobrem contratos; `carregar_dados` chama `validar_dados`. |
| 3.3 | Um teste por assert e mini-ficheiro `?` | ✅ | `pytest -q`: 26 passed; mini-ficheiro sintetico demonstra `?` como NaN. |
| 3.4 | Duas medições de chamadas com cache | ✅ | Duas chamadas em cache: 0.303 s e 0.210 s; ambas com 787680 linhas. |
| 3.5 | Loader sem preenchimento/interpolação | ✅ | Leitura de `io.py` e `rg -n 'interpolate|fillna|ffill' src/lusoenergia/io.py`: não há preenchimento no loader. |
| 3.6 | Datas/seed hardcoded | ✅ | `rg` encontrou datas apenas nos testes sintéticos; nenhum `107742` em `src/`, notebooks ou testes. |

### D4/D5 — lacunas, auditoria e janela

| ID | Item | Estado | Prova |
|---|---|---|---|
| 4.1 | NB01 começa por carregar config e dados | ✅ | NB01 abre carregando config e dados pela API do pacote. |
| 4.2 | Missing por variável/dia e heatmap | ✅ | NBconvert gerou missing diario e heatmap guardado em `results/figures/missing_diario.png`. |
| 4.3 | Consulta efectiva às falhas de 28-04-2007 | ✅ | NBconvert imprimiu falha real: 2007-04-28 00:21 a 2007-04-30 14:23, 3723 min. |
| 5.1 | `gap_runs` e teste de lacunas conhecidas | ✅ | Testes sinteticos conhecidos de lacunas passam em `pytest -q`. |
| 5.2 | Três escalões e regras de cobertura | 🟡 | Limiar de cobertura e flags de falha/exclusao estao implementados; medias ainda nao filtram automaticamente a flag. |
| 5.3 | `janela_medidas` e JSON com seis chaves | ✅ | JSON regenerado com seis chaves; 787680 linhas e 0.500076% missing. |
| 5.4 | Decisão D1 baseada nas percentagens | ✅ | Decisao D1 registada: seguir (<2% total), reportar Abril 8.62%; lacuna 3723 min. |

### D6/D7

| ID | Item | Estado | Prova |
|---|---|---|---|
| 6.1 | Pergunta livre e falsificação | ✅ | Pergunta falsificavel, H1-H3 propostas, limites e plano estao em `docs/pergunta_livre.md`. |
| 7.1 | Revisão cruzada e explicação do loader | ? | Não há aprovação cruzada observável; explicação oral fica para EC/TN. |
| 7.2 | Páginas do dashboard e alinhamento com rubrica | ? | Enunciado oficial/rubrica não fornecidos no repositório. |

### Transversal

| ID | Item | Estado | Prova |
|---|---|---|---|
| X.1 | `make test` | ✅ | `.venv\Scripts\python.exe -m pytest -q`: 46 passed, 1 warning. |
| X.2 | `make verify_python` | 🟡 | `scripts/verify_python.sh` passou; alvo Makefile nao invocavel sem `make` neste PowerShell. |
| X.3 | Scan de estilo/regras | 🟡 | Scan sem caminhos absolutos, interpolacao, seed global ou `shift` negativo; limite de linhas/reutilizacao nao auditado. |
| X.4 | Registo de IA | ✅ | `docs/ai_log.md` tem registo Codex com coluna explicavel N. |
| X.5 | Artefactos locais fora do git | ✅ | Nenhum raw, parquet, build, venv ou node_modules versionado. |
| X.6 | Desvio ao plano | ❌ | `api.py` e `run-api` continuam desvio ao plano; destino pendente de decisao humana. |

## Gate CP1

- [x] Ambiente fixado e funcional na Máquina A — versão congelada e smoke test verde; Máquina B por confirmar.
- [x] SHA-256 conferido com o manifesto na Máquina A — segunda máquina por confirmar.
- [x] `carregar_dados` com contratos verdes — pytest e carregamento real passaram.
- [x] `results/janela_medidas.json` regenerado com seis chaves.
- [x] Auditoria esboçada — este registo enumera provas e falhas observadas.
- [ ] Cada pessoa explica o loader ? confirmação humana pendente.

**Veredicto: CP1 PASSADO NA MAQUINA A, falta confirmacao humana.**

## Resultados medidos

| Medida | Valor | Fonte |
|---|---|---|
| SHA-256 raw | `4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7` | `data/checksums.txt`, hash recalculado sobre raw |
| Linhas na janela | 787680 | `results/janela_medidas.json`, regenerado apos carregamento real |
| Missing total | 0.500076% | `results/janela_medidas.json`, regenerado |
| Maior lacuna | 3723 min, 2007-04-28 00:21 a 2007-04-30 14:23 | `results/janela_medidas.json`, regenerado |
| Dias sem leituras | 1 | `results/janela_medidas.json`, regenerado |
| Decisão D1 |  | Não documentada em `docs/decisoes.md`. |

## Decisoes tomadas

| Data | Decisao | Quem | Onde |
|---|---|---|---|
| 2026-11-11 | Fixar o ambiente no venv; pandas 2.3.3 passou o smoke test sem downgrade. | Codex, execucao local | `requirements.txt`, `.venv` |
| 2026-11-11 | Proposta D1: prosseguir; missing total <2%, com Abril 8.62% reportado. | Codex; confirmacao EC/TN pendente | `docs/decisoes.md` |

## Ambiente e versoes

Python 3.11.9 no venv `.venv`; freeze integral registado em `requirements.txt` (130 linhas fixadas, sem editable local). Instalacao editavel e `pip check` passaram. Smoke test passou; pandas 2.3.3 usado sem downgrade.

| Pacote | Versao fixada |
|---|---|
| pandas | 2.3.3 |
| pyarrow | 26.0.1 |
| numpy | 2.4.6 |
| scikit-learn | 1.9.1 |
| river | 0.26.1 |
| holidays | 0.108 |
| scipy | 1.17.1 |
| matplotlib | 3.11.2 |
| plotly | 7.1.0 |
| jupyter | 1.1.1 |
| nbconvert | 7.17.2 |
| pytest | 9.2.0 |
| PyYAML | 6.0.3 |

## Por confirmar

- [x] URL UCI oficial responde HTTP 200; nome exacto e SHA-256 do raw conferidos na Maquina A.
- [ ] Versões e hash nas duas máquinas.
- [x] Fontes oficiais para calendário escolar/localização; classificar o agregado em Zona C é inferência a partir de Sceaux/Versailles.
- [ ] Nomes das páginas do dashboard e rubrica da tarefa (CP1).
- [ ] Docente aceita anexo fora da janela e `data/raw` no ZIP (CP2).
- [ ] H1–H3 e limiares fixados por ambos antes de `RUN_FINAL`.
- [x] `janela_dias=7` e `ewma_alpha=0.5` escolhidos pela grelha; commit isolado `6a7e769`.
- [ ] Resolver a incompatibilidade medida entre 100 anomalias espaçadas ≥7 dias e a janela fixa de 547 dias.

## Registo de IA

| Data | Trabalho | Detalhe |
|---|---|---|
| 2026-11-11 | Auditoria W1 e preparação destas instruções/memória | Este PROJECT.md; execução e limitações descritas acima. |

## Próximos passos

1. EC/TN: confirmar hash, ambiente e revisao cruzada na Maquina B; explicar oralmente o loader.
2. EC/TN: rever W1 e W2 localmente e alinhar nomes/rubrica do dashboard com o enunciado.
3. Iniciar W5 na branch de entrega: dashboard React, NB06 e pacote; executar gates Python e dashboard.
4. EC e TN: obter revisão cruzada e confirmar que ambos explicam o loader.
5. Manter confirmação humana CP1 e alinhamento da rubrica visíveis; não enviar ZIP para Moodle sem decisão docente.

## Achados e perguntas para o colega

### Critico

- Humano: segunda maquina, revisao cruzada e explicacao oral ainda por confirmar.

### Importante

- `Makefile`: alvos existem, mas GNU Make nao esta disponivel neste PowerShell; scripts equivalentes passam via Git Bash.
- `src/lusoenergia/api.py`: API FastAPI e `run-api` sao desvio ao plano; destino aguarda decisao humana.
- `src/lusoenergia/quality.py`: a flag de falha/exclusao e produzida; agregacao diaria ainda nao a recebe como mascara explicita.
- W2 executada localmente; falta revisao humana antes de assumir os resultados.

### Menor

- Notebook t-SNE usa nomes de ficheiros ASCII devido a erro de caminho com caracteres acentuados no Windows.

### Perguntas para o colega

- Em que computador e versao Python foi validado o projecto?
- Qual o SHA-256 do raw e das dependencias na segunda maquina?
- Que revisor aprovou a W1 e o que EC/TN explicaram oralmente sobre o loader?
- A rubrica confirma os nomes das quatro páginas do dashboard?

## Semana 5 — entrega local (2026-11-13)

| Bloco | Prova | Estado |
|---|---|---|
| A · Campos aditivos dos artefactos | `.venv\Scripts\python.exe -m lusoenergia.artifacts`: cinco JSON válidos, máximo 451521 bytes; P1 inclui missing por variável, P3 `previsto_vs_real` inclui dobra e modelo nos cinco folds, P4 inclui séries A/B/C. `scripts/verify_python.sh`: `106 passed, 1 warning`, lint limpo, NB01–NB06 executados. Commits `3150093` e `29b6ea0`. | ✅ |
| B · Dashboard React/Vite/Plotly | `scripts/verify_dashboard.sh`: `npm ci`, build e teste de contratos passaram. `npm run dev` respondeu HTTP 200 para `/` e `/artifacts/p4_fluxo.json`. Bundle Plotly gera aviso de chunk acima de 500 kB. | ✅ local |
| C · Relatório NB06 | Gate completo `scripts/verify_python.sh`: NB06 executado por nbconvert; texto e figura-síntese usam `results/resultados.json` e tabela por Parte. Inclui recall 0,843 otimista (330 combinações nas mesmas 70 injeções), z=1,25 com cerca de 6,17 falsos alarmes/mês e avaliação de ausências pendente de `RUN_FINAL`. | ✅ local |
| D · Pacote | `.venv\Scripts\python.exe -m pytest -q tests/test_package.py` → `1 passed`; `.venv\Scripts\python.exe -m lusoenergia.package` → `dist/LusoEnergia_entrega.zip`, 106 ficheiros; verificação do ZIP: zero caminhos raw/interim/build/.venv/node_modules, build do dashboard incluído. README e ai_log atualizados. | ✅ |
| E · Clone limpo | Clone novo da branch `feat/w5-entrega`: `py -3.11 -m venv .venv`, instalação de `requirements.txt` e `pip install -e .` concluídas; `ensure_raw` descarregou o raw e confirmou SHA-256; `scripts/verify_python.sh`: 106 passed, 1 warning, lint limpo e NB01–NB06 executados; `scripts/verify_dashboard.sh`: `npm ci`, build e contrato dos cinco JSON passaram. | ✅ |

Gates locais e clone limpo concluíram com 106 passed, 1 warning, lint limpo e NB01–NB06 executados; dashboard passou build e contrato em ambos. `RUN_FINAL` continua `false`; H1–H3 não congeladas. `make` não está disponível no PowerShell; foram usados os comandos/scripts equivalentes.

## Auditoria visual do dashboard — 2026-11-14

| Verificação | Prova | Estado |
|---|---|---|
| Direção visual e acessibilidade | `DESIGN.md` criado; `AGENTS.md` obriga a leitura do design, `$taste-skill`, `$web-design-guidelines` e validação visual antes de alterações em `dashboard/`. | ✅ |
| Auditoria Web Interface Guidelines | Skip link, `aria-current`, `aria-live`, labels nativos, foco visível, `prefers-reduced-motion`, `translate="no"` na marca, `Intl` para números e sem `transition: all`. | ✅ |
| Visual responsivo | `playwright-cli`: screenshots em 1440×900, 1024×768, 768×900 e 390×844; no telemóvel `scrollWidth=390` e `innerWidth=390`, sem overflow horizontal. | ✅ |
| Build e contratos | `dashboard/npm run build` e `dashboard/npm run test:contract` verdes; cinco JSON abaixo de 2 MB. | ✅ |
| Observações | Bundle Plotly acima de 500 kB após minificação; aviso de performance não bloqueia build nem contrato. | 🟡 |

## Refactor guiado do dashboard — 2026-11-14

| Item | Prova | Estado |
|---|---|---|
| Hero e pergunta livre | Hero centrado na deteção de ausências, explicação para primeira utilização e botão direto para a etapa 4. | ✅ |
| Navegação | Quatro separadores renomeados com etapa, descrição curta e sem setas externas. Cada vista tem frase orientadora. | ✅ |
| Gráficos e filtros | Subtítulos “como ler”, nomes humanizados com identificador técnico entre parênteses e banner de limites na etapa 4. | ✅ |
| Contrato e React | Nenhum JSON alterado; React apenas filtra, seleciona e desenha. `rg` sem `causa`, `prova` ou texto mojibake em `dashboard/src`. | ✅ |
| Validação visual | `playwright-cli` em 1440×900, 1024×768, 768×900 e 390×844; `scrollWidth=390`, `innerWidth=390`, zero erros de consola após favicon inline. | ✅ |
| Build | `dashboard/npm run build` verde; `dashboard/npm run test:contract` → cinco contratos válidos e abaixo de 2 MB. | ✅ |
| Taste gate | O gate terminou com 48 achados, sobretudo regras de landing page/editoriais (fotografia, shader, CTA final e altura de ecrã) que não se aplicam a um dashboard científico; ficam como ressalva. O achado estrutural `.wrap` foi corrigido. | 🟡 |
## Simplificação e reavaliação do dashboard — 2026-11-14

| Bloco | Prova | Estado |
|---|---|---|
| Artefactos aditivos | `.venv\Scripts\python.exe -m lusoenergia.artifacts`; P1 data sem leituras, P2 resumo semanal, P3 comparação com referência, P4 cinco alarmes e recomendação; JSON abaixo de 2 MB. | ✅ |
| Gates | `bash scripts/lint_paths.sh`; `.venv\Scripts\python.exe -m pytest -q` → 106 passed; `bash scripts/verify_python.sh` → lint, testes e NB01–NB06 verdes; `bash scripts/verify_dashboard.sh` → npm ci, build e contrato verdes. | ✅ |
| Validação visual e tarefas b/c/g/h | `playwright-cli` em 1440, 1024, 768 e 390 px; capturas `docs/capturas/reavaliacao-*`; tarefas b, c, g e h passaram sem dúvida principal. | ✅ |
## Acessibilidade para 16 anos — 2026-11-14

| Bloco | Prova | Estado |
|---|---|---|
| Linguagem e unidades | Artefactos com conclusões geradas em Python; calendário e alarmes com datas PT; `verify-contract.mjs` falha perante os termos proibidos no texto visível. | ✅ |
| Gráficos e controlos | Cada visual tem título simples, como ler, significado, legenda e unidade; sensibilidade P4 usa apenas opções pré-calculadas. | ✅ |
| Gates | `bash scripts/verify_python.sh` → 106 passed, NB01–NB06; `npm run build`; `npm run test:contract`; `bash scripts/verify_dashboard.sh` verdes. | ✅ |
| Capturas | `playwright-cli` em 1440 e 390 px; sem erros da aplicação na consola; capturas em `docs/capturas/16anos-*`. | ✅ |

## Simulação em Tempo Real, Simplificação do Módulo 3 e Pitch NB06 — 2026-12-02

| Bloco | Prova | Estado |
|---|---|---|
| Top 3 variáveis e artefacto horário | `top_variaveis` em `src/lusoenergia/cv.py`, `figura_top_variaveis` em `plots.py`, `p5_stream.json` (1 005 935 bytes, < 2 MB) em `artifacts.py`; `.venv\Scripts\python.exe -m lusoenergia.artifacts` concluído. | ✅ |
| Dashboard (Etapas 2, 3 e 5) | Removido "Mapa dos dias parecidos" da Etapa 2; Etapa 3 simplificada para 14 dias com faixa de margem normal e top 3 pistas; nova Etapa 5 (`Pagina5.jsx`) com simulação hora a hora, salto por dia/hora e atalhos. `npm run test:contract` e `npm run build` verdes. | ✅ |
| Auditoria visual Playwright | `playwright-cli` em 1440×900, 1024×768, 768×1024 e 390×844: `overflow: false` em todas as resoluções, 0 erros de consola; capturas em `docs/capturas/tab2_rotinas.png`, `tab3_previsao_full.png`, `tab5_stream_falha_full.png`, `tab5_stream_ausencia_full.png`, `mobile_390.png`. | ✅ |
| Notebooks e Gates | `nbconvert` executou `03_previsao.ipynb` e `06_relatorio.ipynb` (formato pitch com top 3 e capturas); `pytest -q` → `110 passed, 1 warning`; `scripts/lint_paths.sh` → `Verificação de caminhos limpa.` | ✅ |

## Upgrade SOTA: Minuto/Hora/Dia, Zero Leakage, Dark Theme e Pitch 10 min — 2026-12-02

| Bloco | Prova | Estado |
|---|---|---|
| Causalidade e Granularidade | `_dados_p5_stream` e `_escrever_stream_minutos` em `src/lusoenergia/artifacts.py`: esperado causal (`shift(1)`), série diária/horária e 18 blocos mensais ao minuto em `stream_min/YYYY-MM.json` (< 2 MB cada). | ✅ |
| Dashboard SOTA & Dark Theme | Toggle claro/escuro em `App.jsx`/`styles.css` + `PlotlyChart.jsx` reativo; `Pagina5.jsx` com escalas Minuto/Hora/Dia, botões `−`/`+` de velocidade, scrubber temporal, medidor SVG, alertas vermelhos (`#dc2626`) para falhas e notas *dummy-proof*. | ✅ |
| Auditoria Visual Playwright | `playwright-cli` em 1440, 1024, 768 e 390 px (claro e escuro): `overflow: false`, 0 erros na consola, alerta vermelho validado em `28/04/2007 · 09:00` ao minuto (`docs/capturas/tab5_minuto_falha_dark.png`). | ✅ |
| Pitch 10 min & Gates | `06_relatorio.ipynb` reestruturado para apresentação de 10 min sem `figura_sintese.png`; `nbconvert`, `pytest -q` (`110 passed`), `lint_paths.sh`, `npm run test:contract` e `npm run build` verdes. | ✅ |

## Cockpit 2 Colunas, Confiança de Compra e Defesa NB06 — 2026-12-02

| Bloco | Prova | Estado |
|---|---|---|
| Compra causal & tabela simples | `_compra_causal`, `acum_real`/`acum_esp` e `marcadores` em `artifacts.py`; `tabela_relatorio_simples` em `relatorio.py`; `p5_stream.json` e 18 blocos `stream_min/` abaixo de 2 MB. | ✅ |
| Cockpit 2 colunas (`Pagina5.jsx`) | Controlo sticky à esquerda (sem scroll), Semáforo 3 estados, Medidor SVG, Hoje até esta hora, Compra Amanhã + Confiança e gráfico à direita; `npm run test:contract` e `npm run build` verdes. | ✅ |
| Playwright & Gates finais | `playwright-cli` em 1440, 1024, 768 e 390 px: `overflow: false`, 0 erros na consola; `nbconvert` NB06 (`build/06_relatorio.ipynb`), `pytest -q` (`111 passed`) e `lint_paths.sh` verdes. | ✅ |

## 6-KPI Cockpit, Alarmes Excesso/Mínimo, Top 5 e NB06 Completo — 2026-12-02

| Bloco | Prova | Estado |
|---|---|---|
| Top 5, z-score & gráficos limpos | `top_variaveis(..., n=5)` em `cv.py`, `figura_missing_mensal`, `figura_consumo_mensal`, `figura_serie_lacunas` anotada e `figura_top_variaveis` em `plots.py`; `z` causal e atalhos excesso/mínimo em `artifacts.py`. | ✅ |
| Cockpit 6-KPI & Paleta Light/Dark | Nova paleta Light (`#0f5c4d`/`#f4f7f6`) e Dark (`#10b981`/`#0b1110`); `Pagina5.jsx` com 6 KPIs, Semáforo 4 estados (Falha/Excesso/Mínimo-Ausência/Normal), CTA `▶ Iniciar`, controlo segmentado e nota de cálculo; `npm run test:contract` e `npm run build` verdes. | ✅ |
| Playwright, NB03/NB06 & Gates | `playwright-cli` 1440/1024/768/390 px (`overflow: false`, 0 erros); `nbconvert` NB03 e NB06 (com PCA, t-SNE, Welford, Janela 60m, EWMA, Sinais A/B/C, z-score e ADWIN), `pytest -q` (`112 passed`) e `lint_paths.sh` verdes. | ✅ |

## Eventos França 2007, Cockpit Zero-Scroll, Tema Global e NB06 In-Place — 2026-12-02

| Bloco | Prova | Estado |
|---|---|---|
| Eventos históricos França 2007 | Pesquisa web confirmou Eleições Presidenciais (22/04 e 06/05/2007) e Mundial de Rugby (07/09 e 20/10/2007); adicionados a `artifacts.py` (`p5_stream.json`) e seletor em `Pagina5.jsx`. | ✅ |
| Tema global & Cockpit zero-scroll | CSS unificado para Light/Dark em todo o site (`App.jsx`, `Pagina1`–`Pagina5`, `styles.css`); `playwright-cli` em `1440×900` confirmou `gridH=713px` (`fits900: true`) e `overflow: false` em `1440/1024/768/390 px`. | ✅ |
| NB06 simplificado e executado | `notebooks/06_relatorio.ipynb` com 1 exemplo por secção (mantendo apenas PCA na exploração) executado `--inplace` (`614 558 bytes`, 0 erros); `pytest -q` (`112 passed`), `lint_paths.sh`, `npm run test:contract` e `npm run build` verdes. | ✅ |

## Revamp Azul/Grafite, 4 Estações, Feed de Alertas e +11 Eventos França — 2026-12-02

| Bloco | Prova | Estado |
|---|---|---|
| Paleta global & Feed do Operador | Novo tema Claro (Índigo `#2563eb`/Gelo `#f8fafc`) e Escuro (Grafite `#090d16`/Ardósia `#111827`/Azul `#38bdf8`); Feed de Alertas clicável (`Registo do turno`) e 11 eventos França (2007–2008) em `artifacts.py`/`Pagina5.jsx`. | ✅ |
| Gráficos 4 Estações & Drift simples | `_pintar_estacoes` em `plots.py` aplicado a `figura_serie_lacunas`, `figura_consumo_mensal` (com etiquetas) e `figura_sinais_fluxo` (faixa ±1,25 + excessos/mínimos); `lavandaria_lag1` explicitada como Submedição 2 em `cv.py`. | ✅ |
| NB06 portável, Playwright & Gates | `notebooks/06_relatorio.ipynb` com `raiz_do_repo()` executado `--inplace` (`2 280 142 bytes`, 0 erros); `playwright-cli` 1440/1024/768/390 px (`overflow: false`, `gridH=767px`, 0 erros); `lint_paths.sh`, `test:contract`, `build` e `pytest` verdes. | ✅ |

## Estações Reforçadas e Capturas de Todos os Módulos no NB06 — 2026-12-02

| Bloco | Prova | Estado |
|---|---|---|
| Cores fortes das 4 estações | `_ESTACOES_MAP` em `plots.py` atualizado (`#93c5fd`, `#6ee7b7`, `#fde047`, `#fdba74`) com barras `#1e3a8a` e etiquetas numéricas em `consumo_mensal.png`, `serie_diaria_lacunas.png` e `sinais_abc_diarios.png`. | ✅ |
| Capturas Módulos 1–3 & NB06 | Capturas atualizadas `tab1_qualidade.png` e `tab2_rotinas.png` em `docs/capturas/` e integradas nas Secções 1 e 2 de `06_relatorio.ipynb` (`--inplace`: `3 278 326 bytes`, 0 erros); `lint_paths.sh` e `pytest` verdes. | ✅ |

## Documentação de entrega, slides, prints e deploy (entrega-final) — 2026-12-03

| Bloco | Prova | Estado |
|---|---|---|
| Slides e identidade UBI | `slides/LusoEnergia_DEF.pptx`, `slides/README.md`, `assets/ubi_logo.png` e `assets/ubi_logo_dark.png` integrados em `entrega-final`, preservando os ficheiros pré-existentes da branch. | ✅ |
| Capturas e `README.md` | 6 capturas Playwright em `assets/screenshots/` integradas no `README.md` com índice, badges reais, metodologia, resultados dos JSON oficiais e secção de transparência sobre uso de IA; 0 links quebrados. | ✅ |
| Deploy GitHub Pages | `.github/workflows/deploy-dashboard.yml` configurado para `entrega-final` (`npm ci`, `test:contract`, `vite build` e publicação via `actions/deploy-pages@v4` quando GitHub Pages estiver ativo em Settings → Pages). | ✅ |
