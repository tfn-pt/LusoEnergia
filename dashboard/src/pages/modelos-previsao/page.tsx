import { useMemo, useState } from 'react';
import PlotlyChart from '../../components/PlotlyChart';
import type { FaixaEstacao, PrevisaoData, PrevisaoLinha } from '../../types';
import type { Data } from 'plotly.js';
import { useDados } from '../../app/layout';
import { camadasEstacoes } from '../../lib/estacoes';

const fmt = (v: number | null | undefined, casas = 2) =>
  Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: casas });

const NOMES_MODELOS: Record<string, string> = {
  ridge_filter: 'Modelo estatístico (seleção por correlação)',
  ridge_rfe: 'Modelo estatístico (seleção passo a passo)',
  ridge_lasso: 'Modelo estatístico (seleção penalizada)',
  baseline_lag: 'Referência: mesmo dia da semana passada',
};

const NOMES_VARIAVEIS: Record<string, string> = {
  lag1: 'Consumo de ontem',
  lag2: 'Consumo de há 2 dias',
  lag7: 'Consumo do mesmo dia na semana passada',
  media7: 'Média dos 7 dias anteriores',
  desvio7: 'Variabilidade dos 7 dias anteriores',
  dia_semana: 'Dia da semana (calendário)',
  fim_semana: 'Indicador de fim de semana',
  feriado_fr: 'Feriado nacional (calendário)',
  ferias_zonaC: 'Férias escolares (proxy pelo calendário)',
  mes_sin: 'Posição no ano (ciclo calendário 1)',
  mes_cos: 'Posição no ano (ciclo calendário 2)',
  cozinha_lag1: 'Consumo da cozinha ontem',
  lavandaria_lag1: 'Consumo da lavandaria ontem',
  aquecimento_lag1: 'Termoacumulador/AC ontem',
  noite_lag1: 'Consumo noturno (00h–06h) ontem',
  tensao_media_lag1: 'Tensão elétrica média ontem',
};

export default function ModelosPrevisaoPage() {
  const { dados } = useDados();
  if (!dados) return null;
  return <Conteudo data={dados.p3_previsao} faixas={dados.p1_qualidade.contexto_temporal?.faixas_estacoes} />;
}

function Conteudo({ data, faixas }: { data: PrevisaoData; faixas?: FaixaEstacao[] }) {
  const modeloInicial = data.resumo_veredicto?.modelo ?? 'ridge_filter';
  const [modeloSel, setModeloSel] = useState<string>(modeloInicial);
  const [periodoSel, setPeriodoSel] = useState<string>('todos');

  const periodosDisponiveis = useMemo(
    () => [...new Set(data.previsto_vs_real.map((r) => r.dobra))].sort((a, b) => a - b),
    [data.previsto_vs_real]
  );

  const linhasSerie: PrevisaoLinha[] = useMemo(() => {
    const filtradas = data.previsto_vs_real.filter(
      (r) => r.modelo === modeloSel && (periodoSel === 'todos' || String(r.dobra) === periodoSel)
    );
    return periodoSel === 'todos' ? filtradas.slice(-90) : filtradas;
  }, [data.previsto_vs_real, modeloSel, periodoSel]);

  const veredicto = data.resumo_veredicto;
  const frase =
    veredicto?.frase ??
    'O modelo estatístico reduz o erro médio diário face a repetir o mesmo dia da semana passada.';

  const graficoPrevisao: Data[] = [
    {
      type: 'scatter',
      mode: 'lines',
      name: 'Consumo real',
      x: linhasSerie.map((r) => r.data.slice(0, 10)),
      y: linhasSerie.map((r) => r.real),
      line: { color: '#172d27', width: 2.2 },
      hovertemplate: '<b>Consumo real</b>: %{y:.2f} kWh/dia<extra></extra>',
    },
    {
      type: 'scatter',
      mode: 'lines',
      name: NOMES_MODELOS[modeloSel] ?? 'Previsão do modelo',
      x: linhasSerie.map((r) => r.data.slice(0, 10)),
      y: linhasSerie.map((r) => r.previsto),
      line: { color: '#28775f', width: 2 },
      hovertemplate: '<b>Previsão</b>: %{y:.2f} kWh/dia<extra></extra>',
    },
    {
      type: 'scatter',
      mode: 'lines',
      name: 'Mesmo dia da semana passada',
      x: linhasSerie.map((r) => r.data.slice(0, 10)),
      y: linhasSerie.map((r) => r.baseline),
      line: { color: '#d97706', width: 1.7, dash: 'dot' },
      hovertemplate: '<b>Semana passada</b>: %{y:.2f} kWh/dia<extra></extra>',
    },
  ];

  const erroModeloMes = data.erro_por_periodo.filter((r) => r.modelo === 'filter');
  const erroRefMes = data.erro_por_periodo.filter((r) => r.modelo === 'baseline_lag');
  const graficoErroMensal: Data[] = [
    {
      type: 'bar',
      name: 'Modelo estatístico',
      x: erroModeloMes.map((r) => r.periodo),
      y: erroModeloMes.map((r) => r.mae),
      marker: { color: '#28775f' },
      hovertemplate: '<b>%{x} · Modelo</b><br>Erro médio: %{y:.2f} kWh/dia<extra></extra>',
    },
    {
      type: 'bar',
      name: 'Mesmo dia da semana passada',
      x: erroRefMes.map((r) => r.periodo),
      y: erroRefMes.map((r) => r.mae),
      marker: { color: '#d97706' },
      hovertemplate: '<b>%{x} · Referência</b><br>Erro médio: %{y:.2f} kWh/dia<extra></extra>',
    },
  ];

  const resumoModelos = data.resumo_modelos ?? [];

  return (
    <>
      <div className="page-heading">
        <div>
          <p className="eyebrow">ETAPA 3 · MODELOS DE PREVISÃO</p>
          <h2>Conseguimos adivinhar quanto a casa vai gastar amanhã?</h2>
        </div>
        <p className="page-note">A previsão só usa dias que já aconteceram e o calendário, como faria alguém na véspera. Nunca espreita o futuro.</p>
      </div>

      {veredicto && (
        <section className="summary-strip" aria-label="Resumo do erro de previsão">
          <div><span>ERRO MÉDIO DO MODELO</span><strong>{fmt(veredicto.erro_kwh, 2)} kWh/dia</strong></div>
          <div><span>ERRO DA REFERÊNCIA (7 DIAS)</span><strong>{fmt(veredicto.referencia_kwh, 2)} kWh/dia</strong></div>
          <div><span>GANHO RELATIVO</span><strong>+{fmt(veredicto.melhoria_pct, 1)}%</strong></div>
        </section>
      )}

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">VEREDICTO TEMPORAL (HORIZONTE 1 DIA)</p>
            <p className="conclusion-hero">{frase}</p>
            <p className="chart-help">
              <strong>Como ler:</strong> linha escura = o que a casa gastou mesmo; verde = o que o modelo previu na véspera; laranja tracejada = a «batota simples» de copiar o mesmo dia da semana passada. Quanto mais a verde colar à escura, melhor. O fundo colorido mostra a estação.
            </p>
            <p className="chart-meaning">
              <strong>O que isto mostra:</strong> todas as previsões usam exclusivamente dias já observados antes da data prevista e informação de calendário, sem nunca olhar para o futuro.
            </p>
          </div>
          <div className="controls">
            <label className="control">
              Modelo
              <select value={modeloSel} onChange={(e) => setModeloSel(e.target.value)}>
                {(['ridge_filter', 'ridge_rfe', 'ridge_lasso'] as const).map((m) => (
                  <option key={m} value={m}>{NOMES_MODELOS[m]}</option>
                ))}
              </select>
            </label>
            <label className="control">
              Período de teste
              <select value={periodoSel} onChange={(e) => setPeriodoSel(e.target.value)}>
                <option value="todos">Últimos 90 dias avaliados</option>
                {periodosDisponiveis.map((p) => (
                  <option key={p} value={String(p)}>Período de teste {p}</option>
                ))}
              </select>
            </label>
          </div>
        </div>
        <PlotlyChart
          dados={graficoPrevisao}
          altura={350}
          layout={{
            ...camadasEstacoes(faixas),
            yaxis: { title: { text: 'Energia por dia (kWh/dia)' }, rangemode: 'tozero' },
            xaxis: {
              title: { text: 'Data (fundo colorido = estação do ano)' }, type: 'date', tickformat: '%d/%m/%Y', hoverformat: '%d/%m/%Y',
              range: linhasSerie.length ? [linhasSerie[0].data.slice(0, 10), linhasSerie[linhasSerie.length - 1].data.slice(0, 10)] : undefined,
            },
            hovermode: 'x unified',
            legend: { orientation: 'h', y: 1.14 },
          }}
          descricao="Comparação entre consumo real, previsão do modelo e repetição do mesmo dia da semana passada."
        />
        <div className="limit-box">
          <strong>O que isto não permite concluir:</strong> os períodos de teste são sequenciais no tempo (não independentes) e referem-se a uma única habitação; o erro medido não permite concluir desempenho noutras casas.
        </div>
      </section>

      {erroModeloMes.length > 0 && (
        <section className="panel">
          <div className="panel-head">
            <div>
              <p className="eyebrow">DESEMPENHO AO LONGO DOS MESES</p>
              <h3>Em que meses o modelo reduz mais o erro?</h3>
              <p className="chart-help">
                <strong>Como ler:</strong> cada par de barras é um mês: verde = erro do modelo, laranja = erro de copiar a semana passada. Barra mais baixa = errou menos.
              </p>
              <p className="chart-meaning">
                <strong>O que isto mostra:</strong> o modelo não ganha em todos os meses, mas na maior parte erra menos do que copiar a semana anterior, sobretudo quando a rotina muda de repente.
              </p>
            </div>
          </div>
          <PlotlyChart
            dados={graficoErroMensal}
            altura={300}
            layout={{
              barmode: 'group',
              yaxis: { title: { text: 'Erro médio diário (kWh/dia)' }, rangemode: 'tozero' },
              xaxis: { title: { text: 'Mês de teste' }, tickangle: -25 },
              hovermode: 'x unified',
              legend: { orientation: 'h', y: 1.15 },
              margin: { l: 58, r: 20, t: 36, b: 60 },
            }}
            descricao="Erro médio diário por mês entre o modelo estatístico e a referência da semana anterior."
          />
        </section>
      )}

      <details className="panel">
        <summary>Saiba mais: comparação entre variantes, submedições e sinais usados</summary>
        <p className="chart-help">
          Resumo pré-calculado em Python dos 5 períodos temporais de validação e do impacto de incluir ou retirar as três submedições.
        </p>
        {resumoModelos.length > 0 && (
          <div className="table-wrap" style={{ marginBottom: '16px' }}>
            <table>
              <thead>
                <tr>
                  <th>Variante avaliada</th>
                  <th>Erro médio (kWh/dia)</th>
                  <th>Erro quadrático (kWh/dia)</th>
                  <th>Períodos melhores que a referência</th>
                </tr>
              </thead>
              <tbody>
                {resumoModelos.map((m) => {
                  const comp = data.comparacao_referencia.find((c) => c.modelo === m.modelo);
                  return (
                    <tr key={m.modelo} className={m.modelo === modeloInicial ? 'selected-row' : ''}>
                      <td>{m.rotulo}</td>
                      <td>{fmt(m.mae_medio, 2)}</td>
                      <td>{fmt(m.rmse_medio, 2)}</td>
                      <td>{comp ? `${comp.melhor_em_periodos} de ${comp.n_periodos}` : 'referência'}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
        {data.variaveis.length > 0 && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Sinal de entrada (histórico passado ou calendário)</th>
                  <th>Consistência nos 5 períodos</th>
                </tr>
              </thead>
              <tbody>
                {data.variaveis.map((v) => (
                  <tr key={v.nome}>
                    <td>{NOMES_VARIAVEIS[v.nome] ?? v.nome}</td>
                    <td>{v.freq_dobras}/5 períodos</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </details>
    </>
  );
}
