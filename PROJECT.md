# LusoEnergia — estado do projecto

**Repositório:** `github.com/tfn-pt/LusoEnergia` · **Janela:** `[2007-02-01, 2008-08-01)` · **Seed:** 107742 · **Equipa:** EC e TN · **Actualizado:** 2026-11-11  
**Estado global:** CP1 passado na Máquina A; falta confirmação humana e da Máquina B. W2 em implementação nesta branch local.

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
| W1 | ❌ incompleta — CP1 aberto |
| W2 | 🟡 implementação local iniciada após CP1 local — agregações, outliers, figuras, PCA e t-SNE |
| W3 | ⬜ CP2 — por iniciar |
| W4 | ⬜ CP3 — por iniciar |
| W5 | ⬜ Entrega — por iniciar |

## Semana 1 — auditoria

### D1 — WP0

| ID | Item | Estado | Prova |
|---|---|---|---|
| 1.1 | Estrutura prevista e `.gitkeep` | ? | Tree D1: README, pacote config/io/quality, testes, scripts, docs, raw/interim/external, notebooks, results/figures e artefactos; `rg --files` confirmou os itens W1. |
| 1.2 | `.gitignore` e dados fora do git | ✅ | `.gitignore` cobre `data/raw/`, `data/interim/`, `build/`, `.venv/`, `node_modules/`, `__pycache__/`, checkpoints; `git ls-files data/raw data/interim`: apenas os dois `.gitkeep`. |
| 1.3 | pyproject, pacote e instalação editável | ? | `.venv\Scripts\python.exe -m pip install -e .` ? `Successfully installed ... lusoenergia-0.1.0`; import do pacote funcionou. |
| 1.4 | Configuração mínima | ✅ | `Get-Content configs/config.yaml`: seed, janela, URL UCI, caminhos, limiares e restantes valores previstos presentes; URL não é placeholder. |
| 1.5 | Raiz encontrada por `pyproject.toml` | ? | `pytest tests/test_loader.py -q` inclui mudan?a para `tmp_path`; teste de raiz independente do direct?rio passou. |
| 1.6 | `ensure_raw()` descarrega e valida hash | ? | Teste mock de ZIP/hash passa; raw real SHA-256 coincide com `data/checksums.txt`. URL/nome vistos na p?gina oficial UCI (dataset 235). |
| 1.7 | Scripts e alvos Makefile | ?? | Scripts e alvos implementados; Git Bash executa os scripts. `make` n?o dispon?vel no PowerShell para testar a interface Makefile. |
| 1.8 | lint e caminhos proibidos | ? | Git Bash `scripts/lint_paths.sh` ? `Verifica??o de caminhos limpa.`; scan em `src/`, `notebooks/`, `tests/` limpo. |
| 1.9 | Revisão PR e protecção de main | ❓ | Branch local/remota observada é `feat/w1-cp1-fundacao`; nenhum registo de aprovação; `gh` indisponível. |
| 1.10 | Dicionário de dados | ? | `docs/dicionario_dados.md` descreve as nove colunas com unidade, significado e tipo. |
| 1.11 | SHA-256 igual nas duas máquinas | ❓ | Sem registo da segunda máquina. |

### D3 — carregador

| ID | Item | Estado | Prova |
|---|---|---|---|
| 3.1 | Leitura, conversão e cache do carregador | ? | Carregamento real sem cache passou: 787680 linhas; separador `;`, `?` ? NaN, ?ndice temporal, float64, corte e parquet. |
| 3.2 | Sete asserts dentro de `carregar_dados` | ? | `.venv\Scripts\python.exe -m pytest -q` ? 26 passed; testes cobrem colunas, ?ndice, tipos, valores, frequ?ncia, janela e JSON; loader chama validador. |
| 3.3 | Um teste por assert e mini-ficheiro `?` | ? | `pytest -q` ? 26 passed; mini-ficheiro de dez linhas prova `?` como NaN sem preenchimento. |
| 3.4 | Duas medições de chamadas com cache | ? | Duas chamadas com cache, mesmo n?mero de linhas: 0.303 s e 0.210 s; 787680 linhas. |
| 3.5 | Loader sem preenchimento/interpolação | ✅ | Leitura de `io.py` e `rg -n 'interpolate|fillna|ffill' src/lusoenergia/io.py`: não há preenchimento no loader. |
| 3.6 | Datas/seed hardcoded | ✅ | `rg` encontrou datas apenas nos testes sintéticos; nenhum `107742` em `src/`, notebooks ou testes. |

### D4/D5 — lacunas, auditoria e janela

| ID | Item | Estado | Prova |
|---|---|---|---|
| 4.1 | NB01 começa por carregar config e dados | ? | NB01 primeira c?lula de c?digo importa `carregar_config`, l? config e chama `carregar_dados`. |
| 4.2 | Missing por variável/dia e heatmap | ? | NBconvert executou `missing_por_dia` e `heatmap_missing`; `results/figures/missing_diario.png` criado. |
| 4.3 | Consulta efectiva às falhas de 28-04-2007 | ? | NBconvert imprimiu lacuna efectiva em 28-04: 2007-04-28 00:21 a 2007-04-30 14:23, 3723 min. |
| 5.1 | `gap_runs` e teste de lacunas conhecidas | ? | `pytest -q` ? testes de lacunas sint?ticas passam, incluindo limites e timestamps inclusivos. |
| 5.2 | Três escalões e regras de cobertura | ?? | Classificador usa limiares config, cobertura 80%, ac??o por escal?o e flags de falha/exclus?o; m?dias di?rias ainda n?o consomem automaticamente a flag. |
| 5.3 | `janela_medidas` e JSON com seis chaves | ? | `janela_medidas` regenerou JSON com as seis chaves; 787680 linhas, 0.500076% missing, lacuna 3723 min e 1 dia sem leituras. |
| 5.4 | Decisão D1 baseada nas percentagens | ? | `docs/decisoes.md` regista ramo seguir (<2% global), missing mensal de Abril 8.62% e lacuna inferior a 7 dias. |

### D6/D7

| ID | Item | Estado | Prova |
|---|---|---|---|
| 6.1 | Pergunta livre e falsificação | ? | `docs/pergunta_livre.md` cont?m pergunta falsific?vel, H1?H3 propostas, limites e plano de falsifica??o. |
| 7.1 | Revisão cruzada e explicação do loader | ? | N?o h? aprova??o cruzada observ?vel; explica??o oral fica para EC/TN. |
| 7.2 | Páginas do dashboard e alinhamento com rubrica | ? | Enunciado oficial/rubrica n?o fornecidos no reposit?rio. |

### Transversal

| ID | Item | Estado | Prova |
|---|---|---|---|
| X.1 | `make test` | ? | `.venv\Scripts\python.exe -m pytest -q` ? `26 passed, 1 warning`. |
| X.2 | `make verify_python` | ?? | Git Bash `scripts/verify_python.sh` passou; chamada `make verify_python` n?o test?vel porque `make` n?o est? dispon?vel. |
| X.3 | Scan de estilo/regras | ?? | Scan sem caminhos absolutos, interpola??o, seed global ou `shift` negativo. Limite de linhas/reutiliza??o ainda n?o auditado por ferramenta. |
| X.4 | Registo de IA | ? | `docs/ai_log.md` regista o trabalho Codex; coluna de explicabilidade marcada N. |
| X.5 | Artefactos locais fora do git | ? | `git ls-files data/raw data/interim` cont?m apenas `.gitkeep`; nenhum venv, build, node_modules ou parquet versionado. |
| X.6 | Desvio ao plano | ? | `src/lusoenergia/api.py` e `run-api` permanecem desvio ao plano, sem decis?o humana. |

## Gate CP1

- [x] Ambiente fixado e funcional na M?quina A ? vers?o congelada e smoke test verde; M?quina B por confirmar.
- [x] SHA-256 conferido com o manifesto na M?quina A ? segunda m?quina por confirmar.
- [x] `carregar_dados` com contratos verdes ? pytest e carregamento real passaram.
- [x] `results/janela_medidas.json` regenerado com seis chaves.
- [x] Auditoria esboçada — este registo enumera provas e falhas observadas.
- [ ] Cada pessoa explica o loader ? confirma??o humana pendente.

**Veredicto actualizado: CP1 PASSADO NA MÁQUINA A, falta confirmação humana.** O registo inicial abaixo foi substituído pelas provas da retoma e CP1 local acima.

## Resultados medidos

| Medida | Valor | Fonte |
|---|---|---|
| SHA-256 raw |  | Raw ausente; `data/checksums.txt` tem hash esperado, não confirmado contra raw. |
| Linhas na janela | 787680 (valor registado, não reproduzido) | `results/janela_medidas.json` |
| Missing total | 0,5% (valor registado, não reproduzido) | `results/janela_medidas.json` |
| Maior lacuna | 3723 min, 2007-04-28 00:21–2007-04-30 14:24 (valor registado) | `results/janela_medidas.json` |
| Dias sem leituras | 1 (valor registado) | `results/janela_medidas.json` |
| Decisão D1 |  | Não documentada em `docs/decisoes.md`. |

## Decisões tomadas

| Data | Decisão | Quem | Onde |
|---|---|---|---|
| 2026-11-11 | Não instalar dependências no Python global, porque o venv solicitado não existe/está activo; não gerar freeze como se fosse o ambiente do projecto. | Agente de auditoria | Esta auditoria; `requirements.txt` contém inventário parcial explicitamente assinalado. |
| 2026-11-11 | Parar a implementação na Fase 0: `sys.prefix` aponta para Python global, não para o venv. | Codex | `python -c "import sys; print(sys.prefix)"`; aguardam-se venv activo. |

## Ambiente e versões

`python --version`: Python 3.11.9 · `python`/`pip`: instalação global em `C:\Users\traba\AppData\Local\Programs\Python\Python311\` · venv: ausente (`Test-Path .venv` devolveu `False`; `VIRTUAL_ENV` vazio). `requirements.txt` foi criado como inventário parcial, não como freeze validado.

| Pacote | Versão observada |
|---|---|
| pandas | 2.2.2 |
| pyarrow | 23.0.1 |
| numpy | 2.4.2 |
| scikit-learn | 1.8.0 |
| scipy | 1.17.1 |
| matplotlib | 3.10.8 |
| plotly | 6.7.0 |
| pytest | 8.2.2 |
| PyYAML | 6.0.3 |

Ausentes no ambiente verificado: `river`, `holidays`, `jupyter`, `nbconvert`. Não se correu smoke test completo nem `pip install -e .`; não há decisão de downgrade pandas.

## Por confirmar

- [ ] URL UCI, nome exacto do ficheiro e SHA-256 efectivo do raw.
- [ ] Versões e hash nas duas máquinas.
- [ ] Números v4 de ausências recalculados no NB05 (W3).
- [ ] Zona C do calendário escolar e localização do agregado (W3).
- [ ] Nomes das páginas do dashboard e rubrica da tarefa (CP1).
- [ ] Docente aceita anexo fora da janela e `data/raw` no ZIP (CP2).
- [ ] H1–H3 e limiares fixados por ambos antes de `RUN_FINAL`.
- [ ] `janela_dias` e `ewma_alpha` escolhidos em W4 e registados na config.

## Registo de IA

| Data | Trabalho | Detalhe |
|---|---|---|
| 2026-11-11 | Auditoria W1 e preparação destas instruções/memória | Este PROJECT.md; execução e limitações descritas acima. |

## Próximos passos

1. EC: activar/criar o venv correcto e instalar dependências do projecto; executar smoke test, instalação editável e congelar versões completas.
2. EC: completar `ensure_raw`, contratos do loader e testes; obter raw e verificar hash nos dois computadores.
3. TN: completar qualidade/lacunas, recálculo de `janela_medidas.json`, NB01, dicionário e decisão D1.
4. EC e TN: obter revisão cruzada e confirmar que ambos explicam o loader.
5. Só depois de todos os gates CP1 comprovados, iniciar W2.

## Achados e perguntas para o colega

### Crítico

- `src/lusoenergia/io.py`: loader não implementa os sete asserts; `ensure_raw` não descarrega; raw ausente.
- `tests/test_loader.py`, `tests/test_gaps.py`: testes não recolhem (`ModuleNotFoundError: lusoenergia`).
- Ambiente: venv inactivo/ausente, quatro pacotes D1 em falta e sem freeze validado.

### Importante

- `Makefile`, `scripts/`: faltam alvos e scripts essenciais; não há `make` no shell actual.
- `src/lusoenergia/quality.py`: cobertura diária e exclusão de falha >6 h por implementar; decisão D1 em falta.
- `notebooks/`, `docs/`: faltam NB01, dicionário, decisão e pergunta livre.
- `src/lusoenergia/api.py`: API extra ao plano.

### Menor

- `src/lusoenergia/config.py`: procura raiz a partir do directório actual; confirmar comportamento a partir de subdirectorias.
- `docs/ai_log.md`: adicionar registo desta auditoria após revisão humana.

### Perguntas para o colega

- Em que computador e versão Python foi executado o trabalho? O venv desse computador está disponível?
- Qual foi o SHA-256 calculado sobre o ficheiro raw em cada máquina?
- Que comandos e saídas verdes sustentam a alegação de Semana 1 concluída?
- Que revisor aprovou o PR e o que EC/TN explicaram oralmente sobre o loader?
- Qual foi a decisão D1 perante 8,62% de missing em Abril de 2007?
