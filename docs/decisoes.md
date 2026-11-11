# Decisões do projecto

| Data | Decisão | Responsáveis | Evidência/local |
|---|---|---|---|
| 2026-11-11 | D1: seguir para a análise, pois o missing total recalculado é inferior a 2%; reportar também a distribuição mensal e interpretar Abril com prudência. | EC e TN — proposta registada pelo Codex, confirmação humana pendente | `results/janela_medidas.json`: missing total 0,500076%; Abril 2007 8,62%; maior lacuna 3723 min (<7 dias). |
| 2026-11-11 | H1–H3 são propostas e não estão congeladas. | Por confirmar entre EC e TN | `docs/pergunta_livre.md`. |
| 2026-11-11 | Os limiares `razao_media_max=0.7`, `p95_max=0.6`, `n_min_dias=3`, `tolerancia_dias=1`, `leaks_min` e `excluir_dias_divisao=45` são propostas a validar por afinação até 2007-10-31; manter sem alterações até haver prova de inadequação clara e nova decisão. | EC/TN | `configs/config.yaml`, `notebooks/05_pergunta_livre.ipynb`. |
| 2026-11-11 | Geração sintética: por dia, escolher com RNG uma noite dadora de dia normal num raio de ±30 dias, fora de ausências; energia = `4*noite_kwh_dador + max(kwh_dia - 4*noite_kwh_dia, 0)*leak_min/1440`. | EC/TN | Decisão do grupo, implementação em `src/lusoenergia/ausencias.py`. |
| 2026-11-11 | Detetor: agrupar razões kWh/referência; exigir média da razão e percentil 95 da razão no episódio abaixo dos limiares de configuração. | EC/TN | Decisão do grupo, testes em `tests/test_ausencias.py`. |
| 2026-11-11 | Drift: cinco alarmes de z-score em janela, classificados com explicações feriado, ausência, falha, estação ou pico real; quando nenhuma se aplica, «não identificável»; sem ocorrências, registar «sem ocorrência». ADWIN discute drift recorrente/estrutural separadamente. | EC/TN | Decisão do grupo, NB04. |
| 2026-11-11 | Injeção de anomalias: 100 dias observados, espaçados pelo menos sete dias, fatores repartidos igualmente entre 0.5, 0.7, 1.3, 1.5 e 2.0; recall por fator e falso alarme a mais de um dia de uma injeção, por mês. | EC/TN | Decisão do grupo; `configs/config.yaml` secção `drift`. Exequibilidade na janela deve ser verificada. |
| 2026-11-11 | Seleção final do par janela/limiar: mínimo de falsos alarmes mensais com recall ≥0.8; desempate pela janela maior. | EC/TN | Autorização explícita; só registar após a grelha medida. |
| 2026-11-11 | Contratos autorizados: KPIs em P1; previsto vs. real e erro por período em P3; contagem de alarmes por janela/limiar em P4. | EC/TN | Decisão do grupo; atualizar `tests/test_artifacts.py`. |
| 2026-11-11 | Replay usa janela móvel de 60 minutos e gráfico comparativo Welford/janela/EWMA; `stream.janela_dias` é só para z-score diário. | EC/TN | Decisão do grupo, NB04. |
| 2026-11-11 | Parte III implementa as 16 features enumeradas na Bíblia; omite `ferias_zonaC` se o CSV não estiver verificado. | EC/TN | Decisão do grupo, `src/lusoenergia/features.py`. |
| 2026-11-11 | `ausencias.py` e NB05 foram escritos por Codex a partir da especificação da Bíblia, sem notebook prévio. | Registo factual | `docs/ai_log.md`. |

## Bloqueios medidos

| Data | Bloqueio | Prova | Resolução necessária |
|---|---|---|---|
| 2026-11-11 | A janela fixa contém 547 dias (544 com kWh e noite observados); o maior conjunto com distância de pelo menos sete dias contém 79 datas. Não é possível satisfazer simultaneamente a janela e 100 injeções espaçadas. | `.venv\Scripts\python.exe -c ...` sobre o diário carregado: `dias_janela=547`, `dias_kwh_e_noite_observados=544`, `max_datas_separadas_7d=79`, `n_pedido=100`. | EC/TN decidir se a grelha pode usar dias fora da janela fixa ou se revê o número/espaçamento. Até lá não executar a grelha nem escolher `janela_dias`/`ewma_alpha` definitivos. |
