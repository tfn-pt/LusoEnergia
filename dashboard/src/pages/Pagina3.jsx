import { useState } from 'react';
import PlotlyChart from '../components/PlotlyChart.jsx';

const pt = (iso) => iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4);
const fmt = (v, c = 1) => Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: c });

export default function Pagina3({ data }) {
  const resumo = data.resumo_veredicto;
  const todas = data.previsto_vs_real.filter((r) => r.modelo === resumo.modelo);
  const serie = todas.length ? todas : data.previsto_vs_real;
  const janelas = Math.max(1, Math.ceil(serie.length / 14));
  const [bloco, setBloco] = useState(janelas - 1);
  const inicio = bloco * 14;
  const ref = serie.slice(inicio, inicio + 14);
  const margem = Number(resumo.erro_kwh ?? 5);
  const datas = ref.map((r) => pt(r.data));
  const topo = ref.map((r) => r.previsto + margem);
  const fundo = ref.map((r) => Math.max(0, r.previsto - margem));
  const topVars = data.top_variaveis ?? [];

  return <>
    <div className="page-heading">
      <div><p className="eyebrow">ETAPA 3 · MODELOS DE PREVISÃO</p><h2>O que seria esperado amanhã?</h2></div>
      <p className="page-note">Para o gestor: antecipar o consumo com uma comparação simples.</p>
    </div>

    <section className="summary-strip" aria-label="Resumo da precisão da previsão">
      <div><span>ERRO MÉDIO DO MODELO</span><strong>±{fmt(resumo.erro_kwh)} kWh/dia</strong></div>
      <div><span>REPETIR A SEMANA PASSADA</span><strong>±{fmt(resumo.referencia_kwh)} kWh/dia</strong></div>
      <div><span>GANHO DO MODELO</span><strong>{fmt(resumo.melhoria_pct)}% mais preciso</strong></div>
    </section>

    <section className="panel">
      <div className="panel-head">
        <div>
          <p className="eyebrow">COMPARAÇÃO DE 14 DIAS</p>
          <h3>O consumo real ficou dentro da margem esperada?</h3>
          <p className="chart-help"><strong>Como ler:</strong> a sombra verde mostra a margem normal à volta da previsão. Se a linha escura (consumo real) ficar dentro da sombra, o modelo acertou dentro do esperado.</p>
          <p className="chart-meaning"><strong>O que isto significa:</strong> {resumo.frase}</p>
        </div>
        <label className="control">
          Período (2 semanas)
          <select value={bloco} onChange={(e) => setBloco(Number(e.target.value))}>
            {Array.from({ length: janelas }, (_, i) => {
              const seg = serie.slice(i * 14, i * 14 + 14);
              const label = seg.length ? `${pt(seg[0].data)} — ${pt(seg[seg.length - 1].data)}` : `Bloco ${i + 1}`;
              return <option key={i} value={i}>{label}</option>;
            })}
          </select>
        </label>
      </div>
      <div className="chart chart-medium">
        <PlotlyChart
          dados={[
            { type: 'scatter', mode: 'lines', name: 'Limite superior normal', x: datas, y: topo, line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
            { type: 'scatter', mode: 'lines', name: 'Margem normal prevista', x: datas, y: fundo, fill: 'tonexty', fillcolor: 'rgba(37, 99, 235, 0.14)', line: { width: 0 }, hoverinfo: 'skip' },
            { type: 'scatter', mode: 'lines+markers', name: 'Previsto pelo modelo', x: datas, y: ref.map((r) => r.previsto), line: { color: '#2563eb', width: 2, dash: 'dash' }, marker: { size: 5 } },
            { type: 'scatter', mode: 'lines+markers', name: 'Consumo real', x: datas, y: ref.map((r) => r.real), line: { color: '#d97706', width: 3 }, marker: { size: 7 } },
          ]}
          layout={{
            title: { text: 'Consumo real vs. margem prevista (14 dias)' },
            yaxis: { title: 'Energia por dia (kWh)', rangemode: 'tozero' },
            xaxis: { title: 'Dia' },
            legend: { orientation: 'h', y: 1.15 },
            paper_bgcolor: 'transparent',
            plot_bgcolor: 'transparent',
          }}
          descricao="Comparação de 14 dias entre consumo real e previsão com faixa de margem normal."
        />
      </div>
    </section>

    {topVars.length > 0 && (
      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">O QUE MAIS PESA NA PREVISÃO</p>
            <h3>As 5 pistas com maior impacto no consumo de amanhã</h3>
            <p className="chart-help"><strong>Como ler:</strong> de 16 pistas testadas, estas 5 são as que mais fazem subir ou descer o consumo previsto.</p>
          </div>
        </div>
        <div className="kpi-grid">
          {topVars.map((v, idx) => (
            <article className="kpi" key={v.variavel}>
              <span>PISTA #{idx + 1}</span>
              <strong>{v.nome}</strong>
              <i>{v.direcao === 'aumenta' ? 'Quando sobe, o consumo previsto tende a subir' : 'Quando sobe, o consumo previsto tende a baixar'} (±{fmt(v.efeito_abs, 2)} kWh)</i>
            </article>
          ))}
        </div>
      </section>
    )}

    <details className="panel">
      <summary>Saiba mais sobre modelos e períodos de teste</summary>
      <p className="chart-help">Os nomes técnicos e as tabelas detalhadas ficam aqui para quem quiser confirmar o cálculo.</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Modelo</th><th>Períodos melhores que a referência</th><th>Resultado</th></tr></thead>
          <tbody>{data.comparacao_referencia.map((r) => <tr key={r.modelo}><td>{r.modelo}</td><td>{r.melhor_em_periodos}/{r.n_periodos}</td><td>{r.melhor ? 'sim' : 'não'}</td></tr>)}</tbody>
        </table>
      </div>
    </details>
  </>;
}
