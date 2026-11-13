import { useState } from 'react';
import PlotlyChart from '../components/PlotlyChart.jsx';

const fmt = (v) => Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: 3 });

export default function Pagina3({ data }) {
  const modelos = [...new Set(data.mae_por_dobra.map((r) => r.modelo))];
  const [modelo, setModelo] = useState(modelos[0] ?? '');
  const dobras = [...new Set(data.mae_por_dobra.filter((r) => r.modelo === modelo).map((r) => r.dobra))];
  const [dobra, setDobra] = useState(dobras[0] ?? 1);
  const metricas = data.mae_por_dobra.filter((r) => r.modelo === modelo && r.dobra === Number(dobra));
  const preview = data.previsto_vs_real.filter((r) => r.modelo === modelo && r.dobra === Number(dobra));
  const escolhidas = data.variaveis;
  return <>
    <div className="page-heading"><div><p className="eyebrow">03 / PREVISÃO A UM DIA</p><h2>Prever, com prudência.</h2></div><p className="page-note">Validação temporal em dobras sequenciais. O baseline lag-7 fica sempre visível.</p></div>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">ERRO FORA DA AMOSTRA</p><h3>Modelo e baseline.</h3></div><div className="controls"><label>Modelo<select value={modelo} onChange={(e) => { setModelo(e.target.value); setDobra(1); }}>{modelos.map((m) => <option key={m}>{m}</option>)}</select></label><label>Dobra<select value={dobra} onChange={(e) => setDobra(e.target.value)}>{dobras.map((d) => <option key={d}>{d}</option>)}</select></label></div></div>
      <div className="metric-row">{metricas.map((r) => <article className="metric" key={r.modelo}><span>{r.modelo}</span><b>MAE {fmt(r.mae)}</b><small>RMSE {fmt(r.rmse)} · MASE {fmt(r.mase)}</small></article>)}</div>
      <div className="chart chart-medium"><PlotlyChart dados={[
        { type: 'scatter', mode: 'lines', name: 'Real', x: preview.map((r) => r.data), y: preview.map((r) => r.real), line: { color: '#253c34', width: 2 } },
        { type: 'scatter', mode: 'lines', name: 'Previsto', x: preview.map((r) => r.data), y: preview.map((r) => r.previsto), line: { color: '#28775f' } },
        { type: 'scatter', mode: 'lines', name: 'Baseline lag-7', x: preview.map((r) => r.data), y: preview.map((r) => r.baseline), line: { color: '#d7864e', dash: 'dot' } },
      ]} layout={{ yaxis: { title: 'kWh/dia', rangemode: 'tozero' }, xaxis: { title: 'Data' }, legend: { orientation: 'h', y: 1.14 }, paper_bgcolor: 'transparent', plot_bgcolor: 'transparent' }} /></div>
    </section>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">SELEÇÃO ESTÁVEL</p><h3>Variáveis escolhidas.</h3></div><span className="soft-tag">≥4/5 dobras · ≥2 métodos</span></div><div className="table-wrap"><table><thead><tr><th>Variável</th><th>Frequência nas dobras</th><th>Métodos</th></tr></thead><tbody>{escolhidas.map((r) => <tr key={r.nome}><td>{r.nome}</td><td>{r.freq_dobras}/5</td><td>{r.metodos.join(', ')}</td></tr>)}</tbody></table></div></section>
    <section className="panel compact"><h3>Erro por período</h3><div className="table-wrap"><table><thead><tr><th>Período</th><th>Modelo</th><th>MAE</th><th>RMSE</th><th>MASE</th></tr></thead><tbody>{data.erro_por_periodo.map((r, i) => <tr key={`${r.periodo}-${r.modelo}-${i}`}><td>{r.periodo}</td><td>{r.modelo}</td><td>{fmt(r.mae)}</td><td>{fmt(r.rmse)}</td><td>{fmt(r.mase)}</td></tr>)}</tbody></table></div></section>
  </>;
}
