# Instruções para agentes

## Contexto

O projeto analisa consumos eléctricos de um agregado doméstico (medições por minuto). A janela fixa é `[2007-02-01, 2008-08-01)`, a seed é 107742; o plano tem cinco semanas, três checkpoints e Parts I–IV, pergunta livre e dashboard React local. Os dados não permitem concluir causas, um ciclo anual estável, generalização a outros lares ou fiabilidade em ausências reais.

## Comandos

Neste ambiente, `make` não está disponível no PowerShell: usar WSL, Git Bash ou instalar o `make`.

- `make setup` — cria o ambiente e instala o pacote.
- `make data` — descarregar o raw se necessário e validar o SHA-256.
- `make test` — executar os testes.
- `make lint-paths` — verificar caminhos proibidos.
- `make verify_python` — verificar execução Python.
- `make artifacts` — gerar artefactos.
- `make dashboard` — instalar as dependências e iniciar em localhost.
- `make verify_dashboard` — verificar o dashboard.
- `make determinism` — verificar determinismo.
- `make package` — criar o ZIP de entrega, sem `data/raw/` por omissão.
- `jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=900 --output-dir build/ notebooks/NN_nome.ipynb` — executar um notebook no gate.

## As 12 regras

1. Zero Drive, Colab e caminhos absolutos; tudo parte da raiz e de `configs/config.yaml`.
2. `data/raw/` nunca entra no git. `ensure_raw()` descarrega e verifica SHA-256.
3. Janela, seed e limiares vêm de `configs/config.yaml`; nunca escrever datas/seed num notebook.
4. Notebooks chamam apenas funções de `src/lusoenergia/`; sem lógica nova nas células.
5. Funções pequenas (cerca de 30 linhas ou menos), docstring em PT e um teste por função.
6. Variáveis da Part III vêm de `shift(>=1)` ou do calendário.
7. Escalonamento e selecção de variáveis apenas em `Pipeline` com `TimeSeriesSplit`.
8. Sem interpolação; apenas `ffill` com limite de 5 minutos.
9. Aleatoriedade apenas por `np.random.default_rng([SEED, etapa])`; nunca `np.random.seed` global.
10. “Feito” requer comando e saída verde colados no PR.
11. Números do relatório vêm apenas de `results/resultados.json`.
12. IA escreve, pessoa revê e regista em `docs/ai_log.md`; cada pessoa explica as células em voz alta.

## Fronteiras

**Dashboard:** antes de qualquer alteração em `dashboard/`, ler `DESIGN.md`, aplicar `$taste-skill` e `$web-design-guidelines`, e fazer validação visual obrigatória com `playwright-cli` em 1440, 1024, 768 e 390 px. Registar a auditoria e os resultados no `PROJECT.md`.

**Sempre:** ler `configs/config.yaml` antes de código que use janela/seed/limiares; testar na mesma alteração da função; executar `make lint-paths` e `make test`; actualizar `PROJECT.md` e `docs/ai_log.md`.

**Perguntar primeiro:** alterar H1–H3, limiares, `ewma_alpha`, `janela_dias` ou qualquer valor da configuração; adicionar dependências ou alterar versões fixadas; mudar o contrato JSON do dashboard; trabalho fora do plano.

**Nunca:** versionar `data/raw`, `data/interim`, `build`, `node_modules` ou `.venv`; eliminar outliers; interpolar; usar `KFold` aleatório; activar `ausencias.run_final` fora do seu commit próprio `RUN_FINAL ausencias` ou repeti-lo; escrever “causa”, “prova” ou “ciclo anual estável”; ler distâncias em t-SNE; declarar “feito” sem prova.

## Convenções de código

Usar o pacote `src/lusoenergia/`, funções puras sempre que possível e reutilizar funções com pelo menos três utilizações. Todas as figuras passam por `finalize_fig`. Para interpretar resultados, usar “associa-se a”, “é compatível com”, “não permite concluir”, “estimado com ausências sintéticas” e “proxy pelo calendário”.

## Definição de pronto

Teste verde colado, `lint-paths` verde, responsável explica em voz alta, linha em `docs/ai_log.md` e aprovação de revisor. Um agente nunca aprova o próprio PR.

## Modelo de pedido a um agente

Uma função de cada vez: contexto; tarefa; assinatura exacta; comportamento em 3–5 linhas; regras aplicáveis; teste; comando a executar.

## Se algo bloquear

Parar e perguntar; não improvisar fora das regras.
