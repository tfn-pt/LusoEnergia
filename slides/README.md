# Slides — LusoEnergia

Esta pasta reúne a apresentação final de defesa do projeto **LusoEnergia** (Unidade Curricular de *Análise de Dados*, Licenciatura em Inteligência Artificial e Ciência de Dados, Universidade da Beira Interior).

## Apresentação de defesa

| Ficheiro | Formato | Conteúdo |
|---|---|---|
| [`LusoEnergia_DEF.pptx`](./LusoEnergia_DEF.pptx) | PowerPoint (16 slides) | Apresentação final de defesa (10 min): pergunta principal (*deteção de ausências*), qualidade dos dados, padrões/PCA, previsão temporal sem fuga, monitorização em tempo real (Welford, EWMA, ADWIN, z-score), dashboard, síntese e limites metodológicos. |

## Materiais complementares de apresentação

Para reprodutibilidade programática, o repositório mantém também uma versão executiva gerada automaticamente a partir dos ficheiros JSON oficiais (`results/resultados.json`, `results/janela_medidas.json` e `results/alarms_grid.json`) através de `make presentation` (`src/lusoenergia/apresentacao.py`):

- [`../docs/apresentacao_LusoEnergia.pdf`](../docs/apresentacao_LusoEnergia.pdf) — Versão executiva em PDF (7 slides, pronta a abrir no navegador ou no GitHub)
- [`../docs/apresentacao_LusoEnergia.pptx`](../docs/apresentacao_LusoEnergia.pptx) — Versão executiva em PowerPoint (7 slides)
- [`../docs/apresentacao_LusoEnergia.html`](../docs/apresentacao_LusoEnergia.html) — Espelho navegável em HTML
- [`../docs/guia_defesa.md`](../docs/guia_defesa.md) — Guião rápido de apoio à defesa oral
