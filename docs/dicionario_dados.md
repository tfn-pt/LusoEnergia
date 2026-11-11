# Dicionário de dados

Fonte: UCI, *Individual Household Electric Power Consumption*. As unidades e descrições abaixo seguem a documentação da UCI.

| Coluna | Unidade | Significado | Tipo esperado após carregamento |
|---|---|---|---|
| `Date` | data | Data no formato dia/mês/ano; combinada com `Time` no índice temporal. | texto na origem; parte do `DatetimeIndex` |
| `Time` | hora | Hora no formato hora:minuto:segundo; combinada com `Date`. | texto na origem; parte do `DatetimeIndex` |
| `Global_active_power` | kW | Potência activa média global do agregado por minuto. | `float64` |
| `Global_reactive_power` | kW | Potência reactiva média global por minuto. | `float64` |
| `Voltage` | V | Tensão média por minuto. | `float64` |
| `Global_intensity` | A | Intensidade de corrente média global por minuto. | `float64` |
| `Sub_metering_1` | Wh | Energia activa da submedição da cozinha. | `float64` |
| `Sub_metering_2` | Wh | Energia activa da submedição da lavandaria. | `float64` |
| `Sub_metering_3` | Wh | Energia activa do termoacumulador e ar condicionado. | `float64` |

O marcador `?` é lido como `NaN`. O carregador não preenche valores em falta.
