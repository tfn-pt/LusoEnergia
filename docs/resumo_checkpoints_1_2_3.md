# Resumo do Repositório por Checkpoints (CP1, CP2 e CP3)

**Repositório:** `LusoEnergia-feat-w5-entrega` · **Janela fixa:** `[2007-02-01, 2008-08-01)` (fim exclusivo, 18 meses) · **Seed:** `107742` · **Âmbito:** uma única habitação (UCI *Individual Household Electric Power Consumption*, leituras ao minuto) · **Hash `configs/config.yaml`:** `009e713d61e23b0e1e278058b38603742ec126bf67ce4cfb34b9884cbb240174`.

> **Nota de rigor:** todos os números provêm diretamente de `results/resultados.json`, `results/janela_medidas.json`, `results/alarms_grid.json` e `dashboard/public/artifacts/*.json`. Os dados não permitem concluir origem, um comportamento anual fixo, generalização a outros lares ou fiabilidade em ausências reais.

---

## CHECKPOINT 1 (Fim da Semana 1 — Base, carregador e auditoria)

### O que o gate exige
- Ambiente virtual fixado (`requirements.txt` e pacote instalável `src/lusoenergia/`), sem caminhos absolutos, Drive ou Colab.
- `data/raw/` fora do git, descarregado e validado via `ensure_raw()` com SHA-256 conferido contra `data/checksums.txt` (igual nas duas máquinas).
- `carregar_dados()` com 7 contratos/asserts verdes (`DatetimeIndex`, monotonia, unicidade, `float64`, não-negatividade, tensão em `[0, 300]`, passo de 60 s e limites da janela), **sem imputar nem interpolar** no loader.
- Auditoria de missing em `results/janela_medidas.json`, classificação de lacunas em 3 escalões (`<= 5 min` ffill, `5 min–6 h` NaN + cobertura `>= 80%`, `> 6 h` falha de medição e nunca consumo zero), `notebooks/01_fundacao.ipynb` executável e explicação oral do loader pela equipa.

### O que existe no repositório, métricas e evidências
- **Código e documentação:** `configs/config.yaml`, `pyproject.toml`, `requirements.txt`, `src/lusoenergia/config.py`, `io.py`, `quality.py`, `docs/dicionario_dados.md`, `docs/decisoes.md`, `notebooks/01_fundacao.ipynb`, `scripts/lint_paths.sh`.
- **Integridade do raw:** SHA-256 `4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7` (`data/checksums.txt`, 132.960.755 bytes) conferido na Máquina A.
- **Métricas em `results/janela_medidas.json`:**
  - `787.680` linhas na janela (`547` dias civis; `544` dias válidos com cobertura `>= 80%`).
  - Missing global: **`0,5001%`** (idêntico nas 7 variáveis medidas); **abril/2007 = `8,62%`**; **`1` dia sem leituras** (`2007-04-29`, 100% em falta).
  - **28 lacunas** classificadas (`23` no escalão 1 `<= 5 min`; `4` no escalão 2 `5 min–6 h`; `1` no escalão 3 `> 6 h`), sendo a maior **`3.723` minutos** (`2007-04-28 00:21` a `2007-04-30 14:23`).
  - Decisão D1 registada em `docs/decisoes.md`: prosseguir (`< 2%` global) reportando abril/2007 com prudência; a máscara não permite concluir MCAR nem excluir MNAR.
- **Evidências e testes verdes:** `test_loader.py` (**17 testes**), `test_gaps.py` (**7 testes**), `scripts/lint_paths.sh` limpo, `results/figures/missing_diario.png` gerado.
- **Pendências humanas registadas em `PROJECT.md`:** confirmação do ambiente/SHA-256 na Máquina B, revisão cruzada de PR e explicação oral do loader por ambos os membros.

---

## CHECKPOINT 2 (Fim da Semana 3 — Partes I–II completas, pergunta livre estruturada, base das Partes III–IV)

### O que o gate exige
- `NB01` e `NB02` limpos e reprodutíveis; agregação diária com cobertura `>= 80%` e exclusão de dias intersectados por falhas `> 6 h`.
- Outliers sinalizados e investigados com hipóteses — **nunca eliminados**.
- Figuras via `finalize_fig`, **PCA** e **t-SNE** (3 seeds fixas, *trustworthiness* reportada e aviso explícito de que não se leem distâncias, tamanhos ou eixos em t-SNE).
- Pergunta livre falsificável com calendário escolar verificado (`data/external/ferias_zonaC.csv`), `NB05` sem Drive, e hipóteses H1–H3 formalizadas (a congelar pela equipa antes de qualquer `RUN_FINAL`).
- Variáveis da Parte III construídas apenas com `shift(>= 1)` ou calendário (`test_no_leakage` verde).
- Estatísticas incrementais (Welford, janela móvel, EWMA) verificadas contra batch (`tol = 1e-9` na configuração).

### O que existe no repositório, resultados e evidências
- **Parte II (`agg.py`, `outliers.py`, `patterns.py`, `pca_tsne.py`, `plots.py`, `NB02`):**
  - Consumo médio diário: **`26,22 kWh/dia`** (mediana `25,61 kWh/dia`; mínimo `5,35` em `29/07/2007`; máximo `67,16` em `03/02/2007`).
  - **Fim de semana vs. dia útil:** `30,20` vs. `24,65 kWh/dia` (**`+22,5%`**); nos dias úteis há pico às `07h` (`1,66 kWh/h`), enquanto ao fim de semana o consumo às `07h` cai `−53%` e sobe `+82%` às `14h`.
  - **Submedições:** `32,6%` termoacumulador/AC (`Sub_metering_3`), `8,5%` lavandaria (`Sub_metering_2`), `6,8%` cozinha (`Sub_metering_1`) e **`52,2%` não submedidos**.
  - **Comparação homóloga 2007 vs. 2008 (fev–jul):** variações de **`−15,7%` a `+24,9%`**, confirmando que 18 meses não permitem concluir comportamento anual fixo.
  - **10 outliers investigados (nunca apagados):** todos em meses frios (`8` ao fim de semana); maior consumo em `03/02/2007` (`67,16 kWh/dia`, madrugada `17,58 kWh`, `Sub_metering_3` `17,83 kWh`).
  - **PCA (2 componentes em 543 dias × 24h normalizadas):** `PC1 = 22,39%` (alto = mais consumo às `21h`, `20h`, `07h` e menos às `12h`–`14h`), `PC2 = 15,39%` (alto = mais às `07h`–`09h` e menos às `18h`–`20h`), acumulado **`37,78%`**; correlação com fim de semana `r = −0,345` (PC1) e `−0,396` (PC2) — separação parcial. *(Corrigido em 2026-11-26: a versão anterior atribuía «20h» ao PC2, mas esse valor era a 2.ª hora mais forte do PC1.)*
  - **t-SNE (3 seeds via `default_rng([107742, 2])`):** *trustworthiness* = **`0,9501`** nas três seeds; nota interpretativa explícita limita a leitura a vizinhanças locais.
- **Pergunta livre (`docs/pergunta_livre.md`, `ausencias.py`, `data/external/ferias_zonaC.csv`, `NB05`):**
  - 8 períodos de férias escolares Zona C verificados em `education.gouv.fr` (`verificado_em = 2026-11-11`; associação Sceaux → Zona C documentada como inferência via Académie de Versailles).
  - Gerador sintético por noites dadoras normais (`±30 dias`, fora de episódios) + fugas `leaks_min`; detetor por média (`<= 0,70`) e `p95` (`<= 0,60`) da razão contra mediana centrada de 91 dias (2 passos), `>= 3 dias`, tolerância `1 dia`; ensaio de falhas de medição injetadas com **`0/4` falsos alarmes** (compatível com H2).
  - **Estado humano pendente:** H1–H3 permanecem propostas **não congeladas** e `ausencias.run_final` mantém-se `false`.
- **Base das Partes III–IV (`features.py`, `stream.py`):**
  - **16 variáveis** (15 base + `ferias_zonaC` verificada; omitida se não verificada), todas `shift(>= 1)` ou calendário.
  - `Welford`, `JanelaMovel` e `EWMA` implementados e testados contra `numpy`/`pandas` (`stream.tol = 1e-9` configurado; `test_welford_iguala_numpy_com_valores_grandes` verifica estabilidade a `1e9`).
- **Evidências e testes verdes:** `test_agg.py` (**7**), `test_outliers.py` (**7**), `test_patterns.py` (**5**), `test_pca_tsne.py` (**3**), `test_plots.py` (**13**), `test_no_leakage.py` (**4**), `test_stream.py` (**5**), `test_ausencias.py` (**12**).

---

## CHECKPOINT 3 (Fim da Semana 4 — Partes III–IV avançadas, artefactos JSON e esqueleto de narrativa)

### O que o gate exige
- `test_no_leakage` e `test_stream` verdes; validação temporal `TimeSeriesSplit(n_splits=5, gap=0)` dentro de `Pipeline` (sem `KFold` aleatório), comparação de seleção (`filter`, `rfe`, `lasso`), estabilidade entre dobras e `ΔMAE` das submedições.
- Sinais A/B/C, ADWIN (`river`), injeção controlada de anomalias, grelha janela/limiar/`ewma_alpha` persistida com hash, e classificação heurística dos 5 maiores alarmes observados.
- `RUN_FINAL` executado uma única vez **apenas se** CP2 estiver aprovado e H1–H3 congeladas (caso contrário, `run_final: false` e sem ledger final).
- Fonte única `results/resultados.json` e os 5 contratos JSON em `dashboard/public/artifacts/` validados (`< 2 MB`).

### O que existe no repositório, resultados e evidências
- **Parte III (`cv.py`, `NB03`):**
  - `Pipeline(StandardScaler → SelectKBest/RFE/LassoCV → Ridge)` avaliado em `TimeSeriesSplit(n_splits=5, gap=0)` vs. baseline `lag-7`.
  - **MAE médio OOS:** **`6,02 kWh/dia`** (`RMSE = 7,44`, `MASE = 0,789`) face a **`6,62 kWh/dia`** (`RMSE = 8,71`, `MASE = 0,875`) do baseline `lag-7` (**`+9,2%` de ganho**, melhor em **4 de 5 dobras**).
  - **Estabilidade:** 16 variáveis consistentes nas 5 dobras na configuração base (`k = 16`).
  - **Impacto das submedições (`ΔMAE`):** retirar `cozinha_lag1`, `lavandaria_lag1` e `aquecimento_lag1` agrava o MAE em **`+0,205 kWh/dia`** em média (pior nas 5 dobras: `+0,018` a `+0,453 kWh/dia`).
- **Parte IV (`drift.py`, `stream.py`, `NB04`, `results/alarms_grid.json`):**
  - Replay minuto a minuto de `2007-02-03` (1.440 min, janela móvel de 60 min vs. Welford vs. EWMA `alpha = 0,5`).
  - **ADWIN (`river`) nos sinais diários:** `A` (bruto) = **4** mudanças; `B` (resíduo semanal) = **4** mudanças; `C` (resíduo `lag-7`) = **0** mudanças. ADWIN não identifica origem.
  - **Injeção e grelha (`results/alarms_grid.json`):** por capacidade medida da janela fixa (máximo de `79` dias espaçados `>= 7 dias`), o grupo autorizou desvio explícito para **`70` anomalias** (`14` por fator `[0.5, 0.7, 1.3, 1.5, 2.0]`, espaçamento `>= 7 dias`). Em **330 combinações**, a seleção única foi **`janela = 7 dias`, `ewma_alpha = 0,5`, `limiar z = 1,25`**: deteção sintética **`84,3%`** (`59/70`, **otimista por seleção nas mesmas 70 injeções**) e **`6,17` falsos alarmes/mês**.
  - **5 maiores alarmes observados (leitura heurística, não etiquetas reais):** `01/05/2007` (`z = 12,15`, falso/falha de abril); `28/10/2007`, `18/08/2007`, `04/03/2007` (falsos/feriado-férias); `25/09/2007` (`z = 7,22`, pico real medido).
- **Pergunta livre no CP3:** como H1–H3 continuam **não congeladas**, **`ausencias.run_final` permanece `false`** e `recall_por_fracao` permanece vazio (`[]`) em `ausencias.json`, cumprindo rigorosamente a regra de não executar `RUN_FINAL` antes de decisão humana. Episódio real sinalizado: `24/02/2007–03/03/2007` (8 dias a `35%` do normal, cozinha `0,0 kWh`, férias escolares Zona C → proxy `1/1`, IC Wilson 95% `[0,21; 1,00]`); nos 6 blocos `< 12 kWh/dia` (cozinha `0`), `5/6` (`83,3%`, IC `[0,44; 0,97]`) coincidem com férias.
- **Artefactos JSON (`artifacts.py`, `resultados.py`):** `results/resultados.json` + 5 ficheiros em `dashboard/public/artifacts/` (`p1_qualidade.json` 268 KB, `p2_perfis.json` 74 KB, `p3_previsao.json` 251 KB, `p4_fluxo.json` 507 KB, `ausencias.json` 2,3 KB — todos `< 2 MB`, envelope `versao: 1` e `config_hash` SHA-256).
- **Evidências e testes verdes:** `test_cv.py` (**7**), `test_drift.py` (**8**), `test_artifacts.py` (**15**), `test_resultados.py` (**3**), `test_determinism.py` (**1**, `lusoenergia.determinism` verde com seed `107742`).

---

## O QUE ESTÁ ALÉM DO CP3 NO REPOSITÓRIO (Semana 5 / Entrega / Apresentação)

Estes elementos já estão implementados e validados no repositório, pertencendo à fase de entrega final (W5) e defesa oral, **além** do escopo estrito de CP1–CP3:

1. **Dashboard React + Vite + Plotly.js completo (`dashboard/`):** 5 vistas (`Visão geral` + 4 etapas guiadas) com gráficos interativos Plotly, filtros úteis, caixas «O que isto mostra» / «O que isto não permite concluir», zero cálculos estatísticos no cliente, `tsc --noEmit` + `npm run build` + `verify-contract.mjs` (contratos JSON + ausência de jargão e termos proibidos) verdes.
2. **Relatório final executável (`notebooks/06_relatorio.ipynb` + `src/lusoenergia/relatorio.py`):** lê exclusivamente `results/resultados.json`, gera `results/figures/figura_sintese.png` e tabela estruturada por Parte.
3. **Apresentação de defesa de 10 minutos (`src/lusoenergia/apresentacao.py`):** gera `docs/apresentacao_LusoEnergia.pptx`, `docs/apresentacao_LusoEnergia.html` e `docs/apresentacao_LusoEnergia.pdf` (7 slides 16:9 + figuras dedicadas `previsao_oos.png` e `ausencias_episodio.png`, testados em `test_apresentacao.py`) e apoio oral em `docs/guia_defesa.md`.
4. **Pacote de entrega reprodutível (`src/lusoenergia/package.py`, `test_package.py`):** `dist/LusoEnergia_entrega.zip` (12,2 MB, inclui código, notebooks, artefactos, build do dashboard e apresentação; exclui `data/raw/`, `data/interim/`, `.venv/`, `node_modules/` e `build/`).
5. **Desvio de escopo ainda presente:** `src/lusoenergia/api.py` (FastAPI) continua registado em `PROJECT.md` como desvio ao plano pendente de decisão humana.
