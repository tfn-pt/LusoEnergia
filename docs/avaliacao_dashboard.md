# Avaliação do dashboard

## Reavaliação

Data: 2026-11-14. Validação visual com `playwright-cli` em 1440, 1024, 768 e 390 px; capturas em `docs/capturas/reavaliacao-*.png`. Não foram observados erros da aplicação na consola (apenas a mensagem informativa do React DevTools).

As cinco simplificações foram aplicadas, sem páginas ou controlos novos:

- linguagem visível traduzida; nomes técnicos ficaram apenas no contexto dos dados;
- separadores com persona e objetivo, sendo o quarto explicitamente do operador;
- página 1 destaca o dia sem leituras e abre o detalhe da tabela com a linha correspondente;
- página 2 mostra a faixa fim de semana/dia útil e coloca o PCA depois do contexto;
- página 3 mostra o veredicto por modelo e recolhe tabelas técnicas;
- página 4 começa pelos cinco alarmes avaliados e pela recomendação Python; grelha e detetor ficam recolhidos.

### Tarefas repetidas

| Tarefa | Resultado | Interação observada |
|---|---|---|
| (b) Gestor: fim de semana vs dia útil | Sucesso | 0 cliques: a faixa de resumo mostra os três valores logo à entrada da página 2. |
| (c) Gestor: modelo vs “mesmo dia da semana passada” | Sucesso | 0 cliques para o veredicto; 2 cliques opcionais para escolher modelo e período de teste e ler o gráfico. |
| (g) Operador: alarme real/falso e porquê | Sucesso | 0 cliques: a lista inicial mostra data, distância ao esperado, limiar, classificação e explicação. |
| (h) Operador: limiar/janela recomendados | Sucesso | 0 cliques para a recomendação; 2 cliques para abrir o painel técnico e alterar janela/limiar. |

### Antes / depois das notas (1–5)

| Critério | Antes | Depois | Justificação curta |
|---|---:|---:|---|
| Clareza | 3 | 5 | Resumos e veredictos usam linguagem operacional. |
| Impacto visual | 4 | 4 | Mantém a composição e melhora a hierarquia dos cartões. |
| Adequação ao gestor | 3 | 5 | A diferença fim de semana/dia útil e a comparação com a referência estão à vista. |
| Adequação ao operador | 3 | 5 | Alarmes classificados e recomendação aparecem antes da grelha técnica. |
| Conformidade | 4 | 5 | Os quatro separadores mantêm os conteúdos exigidos e os campos aditivos são pré-calculados. |
| Robustez | 4 | 4 | Build, contrato, gate Python e quatro larguras foram validados; a grelha continua dependente dos artefactos medidos. |

### Evidência técnica

- `npm run build`: verde.
- `npm run test:contract`: verde; cinco JSON válidos e abaixo de 2 MB.
- `bash scripts/verify_dashboard.sh`: verde após fechar o processo Vite que mantinha um binário de `node_modules` aberto.
- `bash scripts/lint_paths.sh` + `\.venv\Scripts\python.exe -m pytest -q`: 106 testes passados.
- `bash scripts/verify_python.sh`: verde, incluindo NB01–NB06.

Os números apresentados continuam a vir dos artefactos gerados por Python. A interface não calcula estatística.

## Teste dos 16 anos

Capturas novas: `docs/capturas/16anos-1440-p1.png`, `16anos-1440-p2.png`, `16anos-1440-p3.png`, `16anos-1440-p4.png`, `16anos-390-p3.png` e `16anos-390-p4.png`. A consola não apresentou erros da aplicação; apenas a mensagem informativa do React DevTools.

| Gráfico / visual | R1 frase, eixos, cores, como ler, significado | R2 unidades, datas e dias legíveis | R3 sem jargão visível por defeito | R4 sem ferramentas Plotly e no máximo um visual por secção |
|---|---|---|---|---|
| P1 calendário de leituras em falta | Sim — título em pergunta, legenda verde/amarelo/vermelho e duas linhas de interpretação | Sim — percentagem, datas em `dd/mm/aaaa` nos detalhes e dias da semana abreviados com legenda | Sim | Sim |
| P2 perfil médio | Sim — título afirmativo, energia por dia (kWh), legenda e conclusão Python | Sim — `kWh/dia`, horas em `00h` e dias por nome | Sim | Sim |
| P2 mapa dos dias parecidos | Sim — título, cores por tipo de dia, como ler e conclusão Python | Sim — datas em PT no hover e eixos descritivos vindos de Python | Sim | Sim |
| P3 previsão | Sim — frase de resultado, legenda Real/Previsão/referência, como ler e significado | Sim — `kWh/dia` e datas no eixo | Sim; detalhes técnicos estão fechados | Sim |
| P4 distância ao esperado | Sim — título, unidade de distância, linha de leitura e significado | Sim — datas em PT, falsos alarmes/mês e percentagem de anomalias encontradas | Sim | Sim — barra Plotly escondida |

O teste `dashboard/scripts/verify-contract.mjs` falha se os termos proibidos aparecerem no texto visível por defeito. Os nomes técnicos só aparecem dentro de “Saiba mais”.

Capturas finais após a correção de acessibilidade: `docs/capturas/16anos-final-1440-p4.png` e `docs/capturas/16anos-final-390-p4.png`. O snapshot confirma datas `dd/mm/aaaa`, unidades nos valores e a barra de ferramentas Plotly escondida.
