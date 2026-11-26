# Pergunta livre — detecção de ausência do agregado

## Pergunta

É possível sinalizar episódios de consumo anormalmente baixo, compatíveis com uma ausência, usando apenas o histórico de uma habitação e ausências sintéticas?

A pergunta é falsificável porque o sinalizador pode ser avaliado em blocos sintéticos conhecidos, com fracções do consumo normal e duração definidas antes da avaliação. O desempenho pode ficar abaixo dos limiares propostos.

## Hipóteses propostas, ainda não congeladas

- **H1:** recall ≥ 0,80 para ausências sintéticas com duração ≥ 5 dias e fracção do normal ≤ 0,5; limite inferior do IC95 ≥ 0,70. Refuta-se H1 se o recall ficar abaixo de 0,70.
- **H2:** no máximo 5% das falhas de medição injectadas são classificadas como ausência.
- **H3 (exploratória):** pelo menos 60% dos episódios reais sinalizados coincidem com férias escolares, usando o calendário como proxy.

EC e TN têm de fixar em conjunto as hipóteses e limiares antes de qualquer execução final.

## Limites de interpretação

Há uma só habitação. Ausências reais não estão etiquetadas; por isso a avaliação é retrospectiva e estimada com ausências sintéticas. A associação com férias usa o calendário como proxy. Os dados não permitem concluir causas, generalização a outros lares ou fiabilidade em ausências reais. MNAR não é testável apenas com observações da mesma série.

## Plano de falsificação

1. Fixar hipóteses e limiares em `docs/decisoes.md` antes de `RUN_FINAL`.
2. Separar afinação e avaliação conforme `configs/config.yaml`, excluindo dias na vizinhança da divisão.
3. Injectar ausências com o gerador determinístico por etapa e medir recall por fracção do consumo normal, com intervalos de Wilson.
4. Injectar falhas de medição separadamente e medir falsos alarmes.
5. Rejeitar as hipóteses cujos limiares não sejam atingidos; não executar `RUN_FINAL` sem autorização explícita.
