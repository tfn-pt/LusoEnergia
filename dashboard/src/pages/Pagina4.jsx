import { useState } from 'react';
import PlotlyChart from '../components/PlotlyChart.jsx';

export default function Pagina4({ data, ausencias }) {
  const selecao = data.grelha_alarmes.find((r) => r.selecionado) ?? data.grelha_alarmes[0];
  const janelas = [...new Set(data.grelha_alarmes.map((r) => r.janela))];
  const [janela, setJanela] = useState(selecao?.janela ?? janelas[0]);
  const limiares = [...new Set(data.grelha_alarmes.filter((r) => r.janela === Number(janela)).map((r) => r.limiar))];
  const [limiar, setLimiar] = useState(selecao?.limiar ?? limiares[0]);
  const [sinal, setSinal] = useState('A');
  const linhasGrid = data.grelha_alarmes.filter((r) => r.janela === Number(janela) && r.limiar === Number(limiar));
  const pontos = data.serie.filter((r) => r.sinal === sinal);
  return <>
    <div className="page-heading"><div><p className="eyebrow">04 / FLUXO E AUSÊNCIAS</p><h2>Mudança não é causa.</h2></div><p className="page-note">ADWIN assinala mudanças; a leitura entre recorrência e estrutura continua exploratória.</p></div>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">SÉRIE DIÁRIA</p><h3>Sinal, z-score e EWMA.</h3></div><div className="controls"><label>Sinal<select value={sinal} onChange={(e) => setSinal(e.target.value)}><option value="A">A · bruto</option><option value="B">B · resíduo semanal</option><option value="C">C · resíduo lag-7</option></select></label></div></div>
      <div className="chart chart-medium"><PlotlyChart dados={[{ type: 'scatter', mode: 'lines', name: 'Valor', x: pontos.map((r) => r.t), y: pontos.map((r) => r.valor), line: { color: '#28775f' } }, { type: 'scatter', mode: 'lines', name: 'EWMA', x: pontos.map((r) => r.t), y: pontos.map((r) => r.ewma), line: { color: '#d7864e', dash: 'dot' } }]} layout={{ yaxis: { title: 'kWh / resíduo' }, xaxis: { title: 'Data' }, legend: { orientation: 'h', y: 1.14 }, paper_bgcolor: 'transparent', plot_bgcolor: 'transparent' }} /></div>
      <div className="chart chart-short"><PlotlyChart dados={[{ type: 'scatter', mode: 'lines', name: 'z-score', x: pontos.map((r) => r.t), y: pontos.map((r) => r.z), line: { color: '#b34c35' } }]} layout={{ yaxis: { title: 'z-score' }, xaxis: { title: 'Data' }, paper_bgcolor: 'transparent', plot_bgcolor: 'transparent' }} /></div>
    </section>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">GRELLHA PRÉ-CALCULADA</p><h3>Janela e limiar.</h3></div><div className="controls"><label>Janela (dias)<select value={janela} onChange={(e) => { const valor = e.target.value; setJanela(valor); const primeira = data.grelha_alarmes.find((r) => r.janela === Number(valor)); setLimiar(primeira?.limiar ?? ''); }}>{janelas.map((v) => <option key={v}>{v}</option>)}</select></label><label>Limiar z<select value={limiar} onChange={(e) => setLimiar(e.target.value)}>{limiares.map((v) => <option key={v}>{v}</option>)}</select></label></div></div>
      <div className="table-wrap"><table><thead><tr><th>EWMA alpha</th><th>Alarmes</th><th>Falsos alarmes/mês</th><th>Recall</th><th>Recall por fator (k/n)</th></tr></thead><tbody>{linhasGrid.map((r) => <tr key={`${r.ewma_alpha}-${r.limiar}`} className={r.selecionado ? 'selected-row' : ''}><td>{r.ewma_alpha}{r.selecionado && <span className="soft-tag inline">selecionado</span>}</td><td>{r.n_alarmes}</td><td>{r.fa.toLocaleString('pt-PT', { maximumFractionDigits: 2 })}</td><td>{r.recall.toLocaleString('pt-PT', { style: 'percent', maximumFractionDigits: 1 })}</td><td>{r.recall_por_fator.map((f) => `${f.fator}: ${f.k}/${f.n}`).join(' · ')}</td></tr>)}</tbody></table></div>
    </section>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">AUDITORIA RETROSPETIVA</p><h3>Episódios de ausência.</h3></div><span className="soft-tag">Fiabilidade estimada com ausências sintéticas</span></div><div className="table-wrap"><table><thead><tr><th>Início</th><th>Fim</th><th>Fração do normal</th><th>Férias escolares</th></tr></thead><tbody>{ausencias.episodios.map((r, i) => <tr key={`${r.inicio}-${i}`}><td>{r.inicio}</td><td>{r.fim}</td><td>{r.fracao_normal.toLocaleString('pt-PT', { maximumFractionDigits: 3 })}</td><td>{r.em_ferias ? 'Sim' : 'Não'}</td></tr>)}</tbody></table></div>{ausencias.episodios.length === 0 && <p className="empty">Sem episódios detetados na janela.</p>}</section>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">ADWIN</p><h3>Instantes assinalados.</h3></div></div><div className="table-wrap"><table><thead><tr><th>Sinal</th><th>Instante</th></tr></thead><tbody>{data.adwin.map((r, i) => <tr key={`${r.sinal}-${r.t}-${i}`}><td>{r.sinal}</td><td>{r.t}</td></tr>)}</tbody></table></div>{data.adwin.length === 0 && <p className="empty">Sem alarmes ADWIN neste sinal.</p>}</section>
  </>;
}
