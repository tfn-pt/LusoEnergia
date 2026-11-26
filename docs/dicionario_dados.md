# Dicionário de dados

Fonte: UCI, *Individual Household Electric Power Consumption*. As unidades e descrições abaixo seguem a documentação da UCI.

| Coluna | Unidade | Significado | Tipo esperado após carregamento | Escala de Stevens |
|---|---|---|---|---|
| `Date` | data | Data no formato dia/mês/ano; combinada com `Time` no índice temporal. | texto na origem; parte do `DatetimeIndex` | Intervalar: diferenças temporais têm significado; origem é convencional. |
| `Time` | hora | Hora no formato hora:minuto:segundo; combinada com `Date`. | texto na origem; parte do `DatetimeIndex` | Intervalar/cíclica: diferenças têm significado, meia-noite não é ausência absoluta. |
| `Global_active_power` | kW | Potência activa média global do agregado por minuto. | `float64` | Razão: zero representa ausência de potência e razões são interpretáveis. |
| `Global_reactive_power` | kW | Potência reactiva média global por minuto. | `float64` | Razão. |
| `Voltage` | V | Tensão média por minuto. | `float64` | Razão. |
| `Global_intensity` | A | Intensidade de corrente média global por minuto. | `float64` | Razão. |
| `Sub_metering_1` | Wh | Energia activa da submedição da cozinha. | `float64` | Razão. |
| `Sub_metering_2` | Wh | Energia activa da submedição da lavandaria. | `float64` | Razão. |
| `Sub_metering_3` | Wh | Energia activa do termoacumulador e ar condicionado. | `float64` | Razão. |

O marcador `?` é lido como `NaN`. O carregador não preenche valores em falta.
