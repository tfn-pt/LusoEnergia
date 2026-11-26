# LusoEnergia

Análise exploratória do consumo eléctrico por minuto de uma habitação. A janela, a seed e os limiares estão em `configs/config.yaml`. Os resultados descrevem este agregado e não permitem concluir causas, generalização para outras casas ou fiabilidade em ausências reais.

## Preparação em cinco comandos

1. `py -3.11 -m venv .venv`
2. `.venv\Scripts\python.exe -m pip install -r requirements.txt`
3. `.venv\Scripts\python.exe -m pip install -e .`
4. `.venv\Scripts\python.exe -c "from lusoenergia.config import carregar_config; from lusoenergia.io import ensure_raw; print(ensure_raw(carregar_config()))"`
5. `bash scripts/verify_python.sh`

No PowerShell, use o interpretador `.venv\Scripts\python.exe` para os comandos Python. Em ambientes sem `make`, execute os scripts via Git Bash.

## Dashboard local

Em `dashboard/`, execute `npm ci` e `npm run dev`. Para validar, volte à raiz e execute `bash scripts/verify_dashboard.sh`. O dashboard lê os JSON pré-calculados em `dashboard/public/artifacts/`; para os regenerar, use `.venv\Scripts\python.exe -m lusoenergia.artifacts`.

## Notebooks e relatório

Os notebooks executáveis estão em `notebooks/`. O relatório `06_relatorio.ipynb` lê os números exclusivamente de `results/resultados.json`. A avaliação final de ausências continua pendente: `ausencias.run_final` permanece `false` e as hipóteses não estão congeladas.

## Pacote

`.venv\Scripts\python.exe -m lusoenergia.package` cria `dist/LusoEnergia_entrega.zip`, sem `data/raw/`, `data/interim/`, ambientes ou dependências instaladas. O pacote inclui o build estático do dashboard.
