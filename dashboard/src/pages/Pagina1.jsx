import { useState } from 'react';
import PlotlyChart from '../components/PlotlyChart.jsx';

const fmt = (v, casas = 2) => Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: casas });

export default function Pagina1({ data }) {
  const [variavel, setVariavel] = useState(data.missing_por_dia[0]?.variavel ?? '');
  const [inicio, setInicio] = useState('');
  const [fim, setFim] = useState('');
  const [escalao, setEscalao] = useState('todos');
  const pontos = data.missing_por_dia.filter((r) => {
    const dia = r.data.slice(0, 10);
    return r.variavel === variavel && (!inicio || dia >= inicio) && (!fim || dia <= fim);
  });
  const lacunas = data.lacunas.filter((r) => escalao === 'todos' || String(r.escalao) === escalao);
  const variaveis = [...new Set(data.missing_por_dia.map((r) => r.variavel))];

  return <>
    <div className="page-heading"><div><p className="eyebrow">01 / QUALIDADE DOS DADOS</p><h2>Primeiro, a qualidade.</h2></div><p className="page-note">As lacunas ficam visíveis; os dias de falha não entram em médias.</p></div>
    <div className="kpi-grid">
      <article className="kpi"><span>CONSUMO MÉDIO DIÁRIO</span><strong>{fmt(data.kpis.consumo_medio_diario)} <small>kWh</small></strong><i>dias elegíveis</i></article>
      <article className="kpi"><span>LEITURAS EM FALTA</span><strong>{fmt(data.kpis.missing_pct, 3)}<small>%</small></strong><i>nas variáveis medidas</i></article>
      <article className="kpi"><span>DIAS SEM LEITURAS</span><strong>{fmt(data.kpis.dias_sem_leituras, 0)}</strong><i>sem potência ativa observada</i></article>
    </div>
    <section className="panel">
      <div className="panel-head"><div><p className="eyebrow">MÁSCARA DE AUSÊNCIAS</p><h3>Onde faltam medições?</h3></div><div className="controls">
        <label>Variável<select value={variavel} onChange={(e) => setVariavel(e.target.value)}>{variaveis.map((v) => <option key={v}>{v}</option>)}</select></label>
        <label>De<input type="date" value={inicio} onChange={(e) => setInicio(e.target.value)} /></label><label>Até<input type="date" value={fim} onChange={(e) => setFim(e.target.value)} /></label>
      </div></div>
      <div className="chart chart-tall"><PlotlyChart dados={[{ type: 'heatmap', x: pontos.map((r) => r.data), y: [variavel], z: [pontos.map((r) => r.pct)], colorscale: [[0, '#e5eee8'], [0.01, '#f1b454'], [1, '#bd4d34']], zmin: 0, zmax: 100, hovertemplate: '%{x}<br>missing: %{z:.1f}%<extra></extra>', showscale: true, colorbar: { title: '%' } }]} layout={{ xaxis: { title: 'Dia', tickangle: -35 }, yaxis: { automargin: true }, paper_bgcolor: 'transparent', plot_bgcolor: 'transparent' }} /></div>
    </section>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">REGISTO DE LACUNAS</p><h3>Três escalões, três respostas.</h3></div><label className="control">Escalão<select value={escalao} onChange={(e) => setEscalao(e.target.value)}><option value="todos">Todos</option><option value="1">Até 5 min</option><option value="2">5 min a 6 h</option><option value="3">Mais de 6 h</option></select></label></div>
      <div className="table-wrap"><table><thead><tr><th>Início</th><th>Fim</th><th>Duração (min)</th><th>Escalão</th></tr></thead><tbody>{lacunas.map((l, i) => <tr key={`${l.inicio}-${i}`}><td>{l.inicio}</td><td>{l.fim}</td><td>{l.min}</td><td><span className={`badge level-${l.escalao}`}>{l.escalao}</span></td></tr>)}</tbody></table></div>
    </section>
  </>;
}
