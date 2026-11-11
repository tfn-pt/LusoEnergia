# LusoEnergia — estado do projecto

**Repositório:** `github.com/tfn-pt/LusoEnergia` · **Janela:** `[2007-02-01, 2008-08-01)` · **Seed:** 107742 · **Equipa:** EC e TN · **Actualizado:** 2026-11-11  
**Estado global:** CP1 passado na Maquina A; falta confirmacao humana e da Maquina B. W2 concluida localmente; gates finais em execucao.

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
| Confirmação humana | segunda máquina, revisão cruzada, explicação do loader e alinhamento da rubrica/páginas continuam por confirmar. | ❓ |

**Veredicto: CP1 PASSADO NA MÁQUINA A, falta confirmação humana.** Só os gates locais foram satisfeitos; as confirmações humanas não são atribuídas ao agente.

## Legenda

✅ verificado com prova · 🟡 existe mas falta prova · ❌ falhou · ⬜ não feito · ❓ por confirmar. Nada recebe ✅ sem comando e saída na coluna «Prova».

## Estado por semana

| Semana | Estado / gate |
|---|---|
| W1 | ✅ completa localmente; CP1 aguarda confirmacao humana e da Maquina B |
| W2 | ✅ concluida localmente; verify_python terminou verde |
| W3 | ✅ concluída localmente; `verify_python` verde para NB01–NB03 e NB05; `run_final` desativado; números v4 pendentes de reconfirmação |
| W4 | 🟡 parcial: seleção/RFE/LassoCV, sinais ADWIN e IO de resultados testados; falta fechar a especificação do grid/alarmes e artefactos |
| W5 | ⬜ Entrega — por iniciar |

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
| Detetor de ausências | `.venv\Scripts\python.exe -m pytest -q tests/test_ausencias.py` → `10 passed`; p95 da razão kWh/referência no episódio. Interpretação a reconfirmar contra o v4; números rotulados «(v4, a reconfirmar)». | ✅ sintético; v4 por confirmar |
| Ausência sintética, ensaio e recall | Testes de `gerar_ausencia`, `ensaiar_injecao` e `recall_por_fracao`; noite própria projetada para 24h e leak pela taxa diária média. | ✅ adaptação diária, (v4, a reconfirmar) |
| Ledger | Teste grava JSON com hash SHA-256 estável da configuração. Nenhum ledger de avaliação final foi criado. | ✅ função; final não executado |
| NB05 e gate W3 | Git Bash `scripts/verify_python.sh` → `67 passed, 1 warning`; NB01, NB02, NB03 e NB05 executados; `verify_python: verificação concluída`. Lint: `Verificação de caminhos limpa.` | ✅ local |

O notebook v4 externo foi consultado como referência. A matriz minuto a minuto do v4 não cabe no contrato diário aprovado; o leak sintético é estimado com a taxa média diária e o início aleatório conserva a janela horária do v4. Não há resultados finais reconfirmados do v4: qualquer número correspondente é «(v4, a reconfirmar)». `ausencias.run_final` continua `false`.

## Semana 4 — implementação parcial (2026-11-11)

| Item | Prova | Estado |
|---|---|---|
| Seleção em Pipeline | `.venv\Scripts\python.exe -m pytest -q tests/test_cv.py` → `6 passed`; filtro, RFE e LassoCV; validação interna e externa temporal. | ✅ |
| Estabilidade de seleção | Teste sintético garante frequência em ≥4/5 dobras e presença em ≥2 métodos. | ✅ |
| ΔMAE das submedidas | Teste compara cinco dobras temporais com e sem cozinha, lavandaria e aquecimento. | ✅ |
| Sinais ABC e ADWIN | `.venv\Scripts\python.exe -m pytest -q tests/test_drift.py` → `2 passed`; sinais diário/subdiário e mudança sintética detetada com River. API `update()`/`drift_detected` conferida na implementação oficial River. | ✅ componente; NB04 pendente |
| IO de resultados | `.venv\Scripts\python.exe -m pytest -q tests/test_resultados.py` → `1 passed`; round-trip JSON conserva os valores e hash de configuração. | ✅ |
| Gate local de testes | `.venv\Scripts\python.exe -m pytest -q` → `74 passed, 1 warning`; Git Bash `scripts/lint_paths.sh` → caminhos limpos. | ✅ |
| Cinco tipos de explicação, injeção de anomalias e grelha janela × limiar | Especificação proposta está pendente de resposta humana; não escolhidos limiares/janelas finais. | ⬜ |
| Artefactos dashboard e NB04 | Ainda não implementados. | ⬜ |
| Configuração W4 | `janela_dias=7` e `ewma_alpha=0.3` continuam valores iniciais; nenhuma alteração feita. | ❓ autorização necessária após prova |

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
| 7.1 | Revisão cruzada e explicação do loader | ? | N?o h? aprova??o cruzada observ?vel; explica??o oral fica para EC/TN. |
| 7.2 | Páginas do dashboard e alinhamento com rubrica | ? | Enunciado oficial/rubrica n?o fornecidos no reposit?rio. |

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

- [x] Ambiente fixado e funcional na M?quina A ? vers?o congelada e smoke test verde; M?quina B por confirmar.
- [x] SHA-256 conferido com o manifesto na M?quina A ? segunda m?quina por confirmar.
- [x] `carregar_dados` com contratos verdes ? pytest e carregamento real passaram.
- [x] `results/janela_medidas.json` regenerado com seis chaves.
- [x] Auditoria esboçada — este registo enumera provas e falhas observadas.
- [ ] Cada pessoa explica o loader ? confirma??o humana pendente.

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
- [ ] Números v4 de ausências recalculados no NB05 (W3).
- [x] Fontes oficiais para calendário escolar/localização; classificar o agregado em Zona C é inferência a partir de Sceaux/Versailles.
- [ ] Nomes das páginas do dashboard e rubrica da tarefa (CP1).
- [ ] Docente aceita anexo fora da janela e `data/raw` no ZIP (CP2).
- [ ] H1–H3 e limiares fixados por ambos antes de `RUN_FINAL`.
- [ ] `janela_dias` e `ewma_alpha` escolhidos em W4 e registados na config.

## Registo de IA

| Data | Trabalho | Detalhe |
|---|---|---|
| 2026-11-11 | Auditoria W1 e preparação destas instruções/memória | Este PROJECT.md; execução e limitações descritas acima. |

## Próximos passos

1. EC/TN: confirmar hash, ambiente e revisao cruzada na Maquina B; explicar oralmente o loader.
2. EC/TN: rever W1 e W2 localmente e alinhar nomes/rubrica do dashboard com o enunciado.
3. Concluir W4 após fixar, com revisão humana, os tipos de alarme e o desenho da grelha; pedir autorização antes de alterar a configuração.
4. EC e TN: obter revisão cruzada e confirmar que ambos explicam o loader.
5. Preparar W5 após W4; manter confirmação humana CP1 e alinhamento da rubrica visíveis.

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
- A rubrica confirma os nomes das quatro paginas do dashboard?
