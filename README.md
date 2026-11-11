# LusoEnergia

Análise exploratória do consumo eléctrico de um agregado doméstico, com dados por minuto da UCI e janela fixa definida em `configs/config.yaml`.

## Como executar em cinco comandos

1. `python -m venv .venv`
2. `.venv\\Scripts\\python.exe -m pip install -r requirements.txt`
3. `.venv\\Scripts\\python.exe -m pip install -e .`
4. `.venv\\Scripts\\python.exe -m pytest -q`
5. `make verify_python`

Os dados brutos ficam em `data/raw/` e não são versionados. A execução de análise exige a verificação SHA-256 prevista pelo carregador.
