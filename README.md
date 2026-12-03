<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ubi_logo_dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="assets/ubi_logo.png" />
  <img src="assets/ubi_logo.png" alt="Universidade da Beira Interior (UBI)" height="62" />
</picture>

# LusoEnergia — Análise Exploratória e Monitorização de Consumo Elétrico

**Universidade da Beira Interior (UBI)** · Licenciatura em Inteligência Artificial e Ciência de Dados (3.º ano) · Unidade Curricular de *Análise de Dados*  
**Equipa:** Emmanoel Cardoso & Tiago Neto

[![UBI](https://img.shields.io/badge/UBI-An%C3%A1lise%20de%20Dados-0B2545?style=flat-square)](https://www.ubi.pt/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Pandas & scikit-learn](https://img.shields.io/badge/ML%20%26%20Dados-Pandas%20%7C%20scikit--learn%20%7C%20River-28775F?style=flat-square)](requirements.txt)
[![React & Vite](https://img.shields.io/badge/Dashboard-React%2019%20%7C%20TypeScript%20%7C%20Vite-61DAFB?style=flat-square&logo=react&logoColor=0B2545)](dashboard/package.json)
[![Plotly](https://img.shields.io/badge/Visualiza%C3%A7%C3%A3o-Plotly.js%20%7C%20Matplotlib-3F4F75?style=flat-square&logo=plotly&logoColor=white)](dashboard/package.json)
[![Playwright](https://img.shields.io/badge/Valida%C3%A7%C3%A3o%20Visual-Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white)](#dashboard-e-prints)
[![Pytest](https://img.shields.io/badge/Testes-Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)](tests/)

*Do registo bruto ao minuto até à previsão temporal sem fuga, monitorização em fluxo (ADWIN/EWMA) e deteção exploratória de ausências — com dashboard React local, notebooks reprodutíveis e slides de defesa.*

</div>

---

## Índice

- [Visão Geral](#visão-geral)
- [Metodologia](#metodologia)
- [Principais Resultados](#principais-resultados)
- [Dashboard e Prints](#dashboard-e-prints)
- [Slides da Apresentação](#slides-da-apresentação)
- [Como Executar](#como-executar)
- [Estrutura do Repositório](#estrutura-do-repositório)
- [Uso de Inteligência Artificial (IA)](#uso-de-inteligência-artificial-ia)
- [Limites Metodológicos](#limites-metodológicos)

---

## Visão Geral

O projeto **LusoEnergia** analisa **18 meses contínuos** de leituras de consumo elétrico ao minuto de uma única habitação doméstica (*Individual Household Electric Power Consumption*, UCI Machine Learning Repository), percorrendo o ciclo completo da unidade curricular de Análise de Dados:

1. **Parte I — Fundação e Qualidade:** carregamento validado, integridade por SHA-256, auditoria de lacunas em 3 escalões e investigação de valores extremos sem os eliminar.
2. **Parte II — Compreensão e Padrões:** sazonalidade diária/semanal/mensal, repartição por submedições, análise de perfis diários em **PCA** e comparação honesta com **t-SNE**.
3. **Parte III — Previsão a 1 Dia sem Fuga Temporal:** engenharia de 16 variáveis exclusivamente do passado ou calendário, seleção comparada (*Filter*, *RFE* e *LassoCV*) dentro de `Pipeline` com `TimeSeriesSplit`, e quantificação do valor das submedições (`ΔMAE`).
4. **Parte IV — Monitorização em Fluxo e Drift:** estatísticas incrementais linha a linha (**Welford**, janela deslizante de 60 min e **EWMA**), deteção de mudanças com **ADWIN (`river`)** nos sinais A/B/C e compromisso operacional entre deteção sintética e falsos alarmes.
5. **Pergunta Livre — Deteção de Ausências:** *«É possível sinalizar episódios de consumo anormalmente baixo, compatíveis com uma ausência, usando apenas o histórico de uma habitação e ausências sintéticas?»*
6. **Comunicação e Entrega:** dashboard interativo local (`dashboard/`), notebooks executáveis (`notebooks/`), relatório final (`notebooks/06_relatorio.ipynb`) e slides de defesa (`slides/`).

> **Parâmetros fixos e reprodutibilidade:** a janela fixa `[2007-02-01, 2008-08-01)` (fim exclusivo), a seed `107742` e todos os limiares residem num único ficheiro de configuração ([`configs/config.yaml`](configs/config.yaml)). Todos os números apresentados no relatório, nos slides e neste `README` têm origem exclusiva nos artefactos oficiais [`results/resultados.json`](results/resultados.json), [`results/janela_medidas.json`](results/janela_medidas.json) e [`results/alarms_grid.json`](results/alarms_grid.json).

---

## Metodologia

Todo o código analítico foi estruturado como pacote Python reutilizável ([`src/lusoenergia/`](src/lusoenergia/)), deixando os notebooks apenas para orquestração, visualizações e interpretação. O fluxo metodológico segue cinco pilares:

| Etapa | Abordagem adotada | Salvaguardas de rigor |
|---|---|---|
| **1. Ingestão e Qualidade** (`io.py`, `quality.py`) | `ensure_raw()` descarrega o ficheiro UCI e valida o SHA-256 contra [`data/checksums.txt`](data/checksums.txt). `carregar_dados()` aplica 7 contratos (`DatetimeIndex` único e ordenado, passo de 60 s, `float64`, não-negatividade, tensão em `[0, 300]` e limites da janela). | **Zero imputação no loader.** Tratamento de lacunas em 3 escalões: `≤ 5 min` com `ffill(limit=5)` (nunca interpolação do futuro); `5 min–6 h` mantido como `NaN` com cobertura diária mínima `≥ 80%`; `> 6 h` marcado como **falha de medição** (nunca consumo zero). |
| **2. Perfis, Extremos e Redução de Dimensão** (`agg.py`, `outliers.py`, `patterns.py`, `pca_tsne.py`) | Agregação diária e horária; sinalização de extremos via `1,5×IQR` e `z-score` robusto (mediana/MAD); matriz de perfis de 24 frações horárias normalizadas por dia para **PCA** e **t-SNE** com 3 seeds derivadas de `np.random.default_rng([SEED, etapa])`. | **Outliers nunca são eliminados** — são investigados com hipóteses contextuais. No **t-SNE** reporta-se *trustworthiness* e limita-se a leitura exclusivamente a vizinhanças locais (sem ler distâncias globais, tamanhos ou eixos). Estações do ano são usadas apenas como **proxy pelo calendário**. |
| **3. Previsão Temporal sem Fuga** (`features.py`, `cv.py`) | Previsão do consumo diário de `d` com 16 variáveis (lags, médias móveis passadas, submedições desfasadas, feriados franceses e férias escolares Zona C verificadas em [`data/external/ferias_zonaC.csv`](data/external/ferias_zonaC.csv)). Escalonamento e seleção (*SelectKBest*, *RFE*, *LassoCV*) + `Ridge` dentro de `Pipeline` com `TimeSeriesSplit(n_splits=5, gap=0)`. | **Zero fuga temporal:** todas as variáveis usam `shift(>= 1)` ou calendário, verificado automaticamente em [`tests/test_no_leakage.py`](tests/test_no_leakage.py). `KFold` aleatório é rejeitado por misturar futuro no treino. |
| **4. Fluxo Online e Drift** (`stream.py`, `drift.py`) | Processamento elemento a elemento com **Welford** (validado contra cálculo em lote com tolerância `1e-9`), janela móvel de 60 min e **EWMA** (`alpha = 0,5`). **ADWIN (`river`)** aplicado aos sinais diários A (bruto), B (resíduo semanal) e C (variação a 7 dias). Grelha exploratória de 330 combinações janela/limiar/`alpha` sobre 70 anomalias sintéticas injetadas (`14` por fator, espaçamento `≥ 7` dias). | Desvio de `100 → 70` injeções documentado em [`docs/decisoes.md`](docs/decisoes.md) pela capacidade medida da janela fixa (máximo de 79 dias espaçados `≥ 7` dias). O recall sintético é reportado explicitamente como **otimista** por seleção nas mesmas 70 injeções, com IC de Wilson a 95%. |
| **5. Deteção de Ausências e Dashboard** (`ausencias.py`, `artifacts.py`, `dashboard/`) | Referência robusta por mediana centrada de 91 dias (2 passos); episódio sinalizado quando média da razão `≤ 0,70`, `p95 ≤ 0,60` e duração `≥ 3` dias (tolerância 1 dia). Gerador sintético baseado em noites reais da própria habitação (`±30` dias) + fugas diurnas (`leaks_min`). O dashboard React lê exclusivamente 5 contratos JSON pré-calculados (`< 2 MB`), sem cálculos estatísticos no browser. | **`ausencias.run_final` mantém-se `false`** até congelamento explícito das hipóteses H1–H3 pela equipa. O ensaio de falhas de medição injetadas confirma `0/4` falsos alarmes de ausência (compatível com H2). |

---

## Principais Resultados

Todos os indicadores abaixo provêm diretamente de [`results/resultados.json`](results/resultados.json) e [`results/janela_medidas.json`](results/janela_medidas.json):

| Dimensão | Métrica / Observação | Leitura rigorosa |
|---|---|---|
| **Qualidade (Parte I)** | `787.680` minutos · `0,50%` em falta · abril/2007 com `8,62%` · maior lacuna `3.723` min (`28–30/04/2007`) | 99,5% de cobertura global (`544/547` dias válidos), mas a falha de ~62 horas deixa `29/04/2007` totalmente sem leituras. |
| **Ritmos e Submedições (Parte II)** | Média `26,22 kWh/dia` · fim de semana `+22,5%` (`30,20` vs. `24,65 kWh/dia`) · `52,2%` fora das 3 submedições | Nos dias úteis há pico às 07h; ao fim de semana o consumo sobe à tarde (`+82%` às 14h). Termoacumulador/AC pesa `32,6%`, lavandaria `8,5%` e cozinha `6,8%`. |
| **Extremos e PCA/t-SNE (Parte II)** | `10` dias extremos (todos em meses frios, máximo `67,16 kWh/dia` em `03/02/2007`) · `PC1+PC2 = 37,8%` · *trustworthiness* t-SNE `0,950` | Extremos mantidos e investigados. PCA revela separação parcial dia útil/fim de semana (`r = −0,35` e `−0,40`); t-SNE serve apenas para vizinhanças locais. |
| **Previsão a 1 Dia (Parte III)** | `MAE = 6,02 kWh/dia` vs. `6,62 kWh/dia` do baseline `lag-7` (`+9,2%`, melhor em `4/5` dobras) · `ΔMAE` sem submedições `+0,205 kWh/dia` | Ganho consistente sem fuga temporal; retirar submedições agrava o erro em todas as 5 dobras temporais. |
| **Fluxo e Drift (Parte IV)** | ADWIN: `4` mudanças (A), `4` (B), `0` (C) · grelha: janela `7 d`, `alpha = 0,5`, `z = 1,25` → `84,3%` deteção sintética e `6,17` falsos alarmes/mês | O maior desvio observado (`01/05/2007`, `z = 12,15`) associa-se à falha longa de abril; 3 dos 5 maiores alarmes coincidem com feriados/férias e 1 (`25/09/2007`) é pico real medido. |
| **Deteção de Ausências (Pergunta Livre)** | Episódio sinalizado `24/02–03/03/2007` (`8` dias a `35%` do normal, cozinha `0,0 kWh`) · `5/6` blocos de baixo consumo em férias Zona C · `0/4` falsos alarmes em falhas injetadas | Compatível com ausência usando o calendário escolar como **proxy**; desempenho ainda **estimado com ausências sintéticas** (`run_final = false`). |

---

## Dashboard e Prints

O dashboard interativo (`React 19 + TypeScript + Vite + Plotly.js`) traduz os resultados técnicos para dois perfis — **gestor de energia** e **operador de sala de controlo** — com gráficos interativos, caixas explícitas *«O que isto mostra»* / *«O que isto não permite concluir»* e zero cálculos no cliente.

- **Deploy automático (GitHub Pages):** configurado em [`.github/workflows/deploy-dashboard.yml`](.github/workflows/deploy-dashboard.yml) → [`https://tfn-pt.github.io/LusoEnergia/`](https://tfn-pt.github.io/LusoEnergia/) *(disponível assim que o GitHub Pages estiver ativo em Settings → Pages → Source: GitHub Actions)*.

As capturas abaixo foram obtidas diretamente sobre o dashboard em execução local através do **Playwright** (`1440 px`, `0` erros de consola) e estão guardadas em [`assets/screenshots/`](assets/screenshots/):

### 00 · Visão Geral e Indicadores Principais
![Visão geral do dashboard LusoEnergia](assets/screenshots/00_visao_geral.png)
*Página inicial orientada à pergunta principal («É possível detetar ausências pelo consumo elétrico?»), com os quatro KPIs pré-calculados em Python e acesso direto às quatro etapas da análise.*

### 01 · Dados e Qualidade (Calendário de Falhas)
![Etapa 1 — Dados e Qualidade com calendário de falhas](assets/screenshots/01_dados_qualidade.png)
*Mapa de calor diário (mês × dia 1–31) com minutos em falta por dia, destacando a interrupção contínua de 3.723 minutos no final de abril de 2007 (`29/04/2007` sem leituras) e seletor de variável.*

### 02 · Rotinas e Padrões de Consumo
![Etapa 2 — Rotinas e Padrões horários](assets/screenshots/02_rotinas_padroes.png)
*Comparação interativa do perfil horário entre dias úteis e fins de semana (`+22,5%` ao fim de semana, pico útil às 07h e reforço à tarde), acompanhada de seletor de vistas (sazonalidade, submedições, extremos e PCA).*

### 03 · Modelos de Previsão Temporal (Horizonte 1 Dia)
![Etapa 3 — Modelos de Previsão temporal vs baseline](assets/screenshots/03_modelos_previsao.png)
*Série prevista vs. real com faixas sazonais, comparação contra a referência `lag-7` (`6,02` vs. `6,62 kWh/dia`, ganho de `+9,2%`) e filtros interativos de modelo e período de teste.*

### 04 · Triagem dos 5 Maiores Alarmes e Limites de Interpretação
![Etapa 4 — Triagem dos cinco maiores alarmes observados](assets/screenshots/04_detecao_ausencias.png)
*Banner obrigatório de limites metodológicos e triagem operacional dos cinco maiores desvios observados, distinguindo falsos alarmes associados à falha de abril ou feriados do pico real de `25/09/2007`.*

### 05 · Sensibilidade do Operador, Sinais em Fluxo e ADWIN
![Etapa 4 — Controlo interativo de sensibilidade e sinais em fluxo](assets/screenshots/05_monitorizacao_sensibilidade.png)
*Controlo interativo sobre combinações pré-calculadas em Python (compromisso entre deteção sintética e falsos alarmes/mês), seletor de sinais A/B/C e marcação de mudanças ADWIN sobre as estações do ano.*

---

## Slides da Apresentação

A apresentação final de defesa está organizada na pasta dedicada [`slides/`](slides/):

- **Apresentação final de defesa (16 slides):** [`slides/LusoEnergia_DEF.pptx`](slides/LusoEnergia_DEF.pptx) — versão preparada para a defesa oral de 10 minutos (problema, qualidade dos dados, padrões/PCA, previsão sem fuga, monitorização em tempo real, dashboard, síntese e limites).
- **Índice e notas da pasta de slides:** [`slides/README.md`](slides/README.md).
- **Apresentação executiva gerada automaticamente a partir dos JSON oficiais (7 slides):** [`docs/apresentacao_LusoEnergia.pdf`](docs/apresentacao_LusoEnergia.pdf) (visualizável diretamente no GitHub), [`docs/apresentacao_LusoEnergia.pptx`](docs/apresentacao_LusoEnergia.pptx) e [`docs/apresentacao_LusoEnergia.html`](docs/apresentacao_LusoEnergia.html) — reproduzíveis com `make presentation`.
- **Guião rápido de defesa oral:** [`docs/guia_defesa.md`](docs/guia_defesa.md).

---

## Como Executar

### 1. Ambiente Python e validação completa

#### macOS / Linux (com `make`)
```bash
make setup           # cria .venv, instala requirements.txt e o pacote lusoenergia em modo editável
make data            # descarrega data/raw/ (se necessário) e valida o SHA-256
make lint-paths      # garante ausência de caminhos absolutos, Drive ou Colab
make test            # executa toda a suite pytest
make verify_python   # corre lint, testes e executa notebooks/01–06 via nbconvert
```

#### Windows (PowerShell + Git Bash)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pip install -e .
.venv\Scripts\python.exe -c "from lusoenergia.config import carregar_config; from lusoenergia.io import ensure_raw; print(ensure_raw(carregar_config()))"
```
E, em Git Bash:
```bash
bash scripts/verify_python.sh
```

### 2. Dashboard interativo local

O dashboard consome os ficheiros pré-calculados em `dashboard/public/artifacts/` (já versionados e prontos a usar):

```bash
cd dashboard
npm ci
npm run dev
```

Para validar o build e os 5 contratos JSON a partir da raiz do repositório:
```bash
bash scripts/verify_dashboard.sh
```

Para regenerar os artefactos JSON a partir dos dados em Python ou gerar o pacote ZIP de entrega (sem `data/raw/`, `data/interim/`, `.venv/` nem `node_modules/`):
```bash
make artifacts       # ou: PYTHONPATH=src .venv/bin/python -m lusoenergia.artifacts
make determinism     # valida reprodutibilidade determinística com a seed 107742
make presentation    # regenera docs/apresentacao_LusoEnergia.{pptx,html,pdf}
make package         # cria dist/LusoEnergia_entrega.zip com o build estático do dashboard
```

---

## Estrutura do Repositório

```text
LusoEnergia/
├── assets/
│   ├── ubi_logo.png                    # Logótipo oficial da UBI (modo claro e escuro)
│   └── screenshots/                    # 6 capturas do dashboard obtidas via Playwright
├── configs/
│   └── config.yaml                     # Fonte única de janela, seed e limiares
├── dashboard/                          # Aplicação React 19 + TypeScript + Vite + Plotly.js
│   ├── public/artifacts/               # 5 contratos JSON pré-calculados (< 2 MB)
│   ├── scripts/verify-contract.mjs     # Validação de contratos e linguagem rigorosa
│   └── src/                            # Visão geral + 4 páginas de etapa
├── data/
│   ├── checksums.txt                   # Manifesto SHA-256 do dataset UCI
│   ├── external/ferias_zonaC.csv       # Férias escolares Zona C verificadas (education.gouv.fr)
│   └── raw/                            # Ignorado no git (obtido via ensure_raw())
├── docs/                               # Decisões, dicionário, pergunta livre, guia de defesa e ai_log.md
├── notebooks/                          # NB01–NB06 executáveis + notebooks de leitura CP1–CP4
├── results/                            # resultados.json, janela_medidas.json, alarms_grid.json e figuras
├── scripts/                            # lint_paths.sh, verify_python.sh, verify_dashboard.sh
├── slides/                             # Apresentação final de defesa (LusoEnergia_DEF.pptx + README)
├── src/lusoenergia/                    # Pacote Python modular (io, quality, agg, patterns, pca_tsne, cv, stream, drift, ausencias, artifacts, ...)
├── tests/                              # Suite automatizada pytest (contratos, anti-fuga, determinismo, slides, pacote)
├── AGENTS.md                           # Regras operacionais do repositório
├── DESIGN.md                           # Diretrizes visuais e de acessibilidade do dashboard
├── PROJECT.md                          # Estado e histórico de validação dos checkpoints
└── Makefile                            # Atalhos de setup, dados, testes, artefactos e entrega
```

---

## Uso de Inteligência Artificial (IA)

Em cumprimento da política de integridade académica da UC de *Análise de Dados* (declaração obrigatória de onde e para quê foi utilizada IA generativa), toda a utilização de ferramentas de IA foi registada de forma contínua e transparente em [`docs/ai_log.md`](docs/ai_log.md).

### Ferramentas utilizadas e distribuição de trabalho

| Área do projeto | Ferramentas de IA usadas (conforme `docs/ai_log.md`) | O que foi feito com apoio de IA | O que foi definido, revisto e validado pela equipa |
|---|---|---|---|
| **Estrutura base, carregamento e qualidade (W1–W2)** | Gemini, Codex | Apoio na estruturação inicial do pacote `src/lusoenergia/`, carregador com 7 contratos (`io.py`), classificação de lacunas (`quality.py`), agregações, PCA/t-SNE e testes unitários iniciais. | Validação dos contratos de dados, confirmação do hash SHA-256 do dataset UCI, registo da decisão D1 em [`docs/decisoes.md`](docs/decisoes.md) e verificação das regras de tratamento de lacunas. |
| **Previsão, fluxo online e deteção de ausências (W3–W4)** | Codex, Antigravity | Implementação assistida de engenharia de variáveis sem fuga (`features.py`), validação temporal em `Pipeline` (`cv.py`), estimadores incrementais (`stream.py`), ADWIN e grelha de anomalias (`drift.py`), gerador/detetor de ausências (`ausencias.py`) e construtor de contratos JSON (`artifacts.py`). | Definição da pergunta livre e hipóteses H1–H3 ([`docs/pergunta_livre.md`](docs/pergunta_livre.md)), autorização explícita do desvio `100 → 70` injeções por limite da janela fixa, aprovação do critério de seleção da grelha (`janela 7 d`, `alpha 0,5`, `z = 1,25`) e decisão de manter `ausencias.run_final = false` até congelamento humano. |
| **Dashboard interativo e auditoria visual (W5)** | Codex, Antigravity, Claude Code (Opus) | Construção e refatoração do dashboard React/Vite/Plotly (`dashboard/`), simplificação de linguagem para utilizadores não técnicos, validação de acessibilidade/responsividade e captura de prints com **Playwright**. | Validação dos contratos JSON (`verify_dashboard.sh`), verificação de ausência de cálculos no cliente e de termos metodologicamente proibidos, revisão visual das vistas principais. |
| **Notebooks, relatório, slides e documentação** | Codex, Antigravity, Claude Code (Opus) | Geração assistida de notebooks executáveis (`01–06` e `CP1–CP4`), geração programática da apresentação executiva (`apresentacao.py` → `docs/apresentacao_LusoEnergia.*`), estruturação do `README.md`, `docs/guia_defesa.md` e `docs/ficha_checkpoint.md`. | Elaboração da apresentação final de defesa ([`slides/LusoEnergia_DEF.pptx`](slides/LusoEnergia_DEF.pptx)), conferência de todos os números contra os JSON oficiais, execução dos gates automatizados (`verify_python.sh`, `lint_paths.sh`, `determinism`, `pytest`) e preparação individual para explicação oral de qualquer célula na defesa. |

> **Transparência total:** o histórico integral das intervenções (datas, ferramenta, ficheiros, validações executadas e estado de revisão humana) encontra-se auditável em [`docs/ai_log.md`](docs/ai_log.md) e [`PROJECT.md`](PROJECT.md).

---

## Limites Metodológicos

Os resultados deste projeto são **exploratórios e descritivos** e obedecem estritamente aos seguintes limites:

- **Uma única habitação:** os padrões observados não permitem concluir generalização para outros agregados domésticos.
- **Janela de 18 meses:** as variações homólogas de `−15,7%` a `+24,9%` entre 2007 e 2008 mostram que 18 meses não permitem concluir um padrão anual fixo.
- **Associação não implica origem:** o estudo identifica associações compatíveis com rotinas ou calendário, mas não permite concluir a origem exata de cada pico ou quebra.
- **Ausências sem etiquetas reais:** o desempenho do detetor de ausências é **estimado com ausências sintéticas**, a associação a férias usa o calendário escolar (Zona C) apenas como **proxy**, e `ausencias.run_final` permanece `false` até validação e congelamento humano de H1–H3.
- **Mecanismo de dados em falta:** a auditoria das lacunas não permite concluir MCAR nem descartar MNAR apenas a partir da série observada.
