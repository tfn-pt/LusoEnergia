# Registo de Utilização de IA (docs/ai_log.md)

| Data rel. | Membro | Ferramenta | Onde | Para quê | O que verificámos ou mudámos | Explicável em voz alta? |
|---|---|---|---|---|---|---|
| W1/D1 | EC | Gemini | Raiz & src/lusoenergia/config.py | Esqueleto do repo, ambiente virtual e gestão de caminhos | Testado via make setup e make lint-paths | Sim |
| W1/D3 | EC | Gemini | src/lusoenergia/io.py & tests/test_loader.py | Carregador com 7 asserts e ensure_raw com SHA-256 | Testes unitários passaram no pytest, verificado tipo de dados | Sim |
| W1/D5 | EC | Gemini | src/lusoenergia/quality.py & tests/test_gaps.py | Algoritmo de identificação e classificação de lacunas | Testes unitários com série sintética e geração de janela_medidas.json | Sim |
| W1/D5 | EC | Gemini | src/lusoenergia/api.py | API FastAPI para servir artefactos JSON | Verificação de rotas e CORS | Sim |
| 2026-11-11 | Codex | Codex | PROJECT.md, AGENTS.md | Paragem obrigatória na Fase 0 após validar o ambiente | `sys.prefix` apontou para Python global, não para o venv; registado o bloqueio e a nota sobre `make` indisponível no PowerShell | N |
| 2026-11-11 | EC/TN | Codex | Fase W1 | Fecho local do CP1: ambiente, loader, auditoria, NB01, documentação e gates | `.venv` verificado; smoke pass; loader 787680 linhas; pytest 24 passed; lint limpo; verify_python concluído. Confirmações da Máquina B e humanas pendentes | N |
| 2026-11-11 | EC/TN | Codex | W2: agg, outliers, plots, PCA/t-SNE e NB02 | Implementar compreens?o e figuras reprodut?veis | `.venv\Scripts\python.exe -m pytest -q`: 46 passed; Git Bash `scripts/lint_paths.sh` limpa; `scripts/verify_python.sh` terminou ap?s NB01 e NB02. Uma chamada global apenas de leitura foi feita por engano ao inspeccionar um PNG; os restantes comandos Python usaram o venv. | N |
| 2026-11-11 | EC/TN | Codex | W3: agregações, features, validação e calendário | Implementar o contrato diário aceite, as 16 features A.6 sem fuga, avaliação temporal e calendário escolar | `.venv\Scripts\python.exe -m pytest -q`: 63 passed; Git Bash `scripts/lint_paths.sh` limpo; `scripts/verify_python.sh`: NB01–NB03 executados e gate concluído. `run_final` permaneceu false. | N |
