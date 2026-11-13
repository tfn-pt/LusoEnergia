import { useState } from 'react';
import PlotlyChart from '../components/PlotlyChart.jsx';

export default function Pagina2({ data }) {
  const [perfil, setPerfil] = useState('diario');
  const [grupo, setGrupo] = useState('todos');
  const series = perfil === 'diario' ? data.perfil_diario : data.perfil_semanal;
  const eixo = perfil === 'diario' ? 'hora' : 'dia_semana';
  const pontos = grupo === 'todos' ? data.pca : data.pca.filter((r) => r.grupo === grupo);
  return <>
    <div className="page-heading"><div><p className="eyebrow">02 / PADRÕES DE CONSUMO</p><h2>Há ritmos na casa.</h2></div><p className="page-note">Os componentes resumem perfis horários; associam-se ao calendário, não o explicam.</p></div>
    <div className="two-col">
      <section className="panel"><div className="panel-head"><div><p className="eyebrow">PERFIL MÉDIO</p><h3>Um dia e uma semana.</h3></div><label className="control">Vista<select value={perfil} onChange={(e) => setPerfil(e.target.value)}><option value="diario">Diária · hora</option><option value="semanal">Semanal · dia</option></select></label></div>
        <div className="chart chart-medium"><PlotlyChart dados={[{ type: 'bar', x: series.map((r) => r[eixo]), y: series.map((r) => r.kwh), marker: { color: '#28775f' }, hovertemplate: '%{x}<br>%{y:.2f} kWh<extra></extra>' }]} layout={{ yaxis: { title: 'Energia média (kWh)', rangemode: 'tozero' }, xaxis: { title: perfil === 'diario' ? 'Hora do dia' : 'Dia da semana' }, paper_bgcolor: 'transparent', plot_bgcolor: 'transparent' }} /></div>
      </section>
      <section className="panel"><div className="panel-head"><div><p className="eyebrow">PCA · PERFIS HORÁRIOS</p><h3>Proximidade no perfil.</h3></div><label className="control">Grupo<select value={grupo} onChange={(e) => setGrupo(e.target.value)}><option value="todos">Todos</option><option value="dia_util">Dia útil</option><option value="fim_de_semana">Fim de semana</option></select></label></div>
        <div className="chart chart-medium"><PlotlyChart dados={[{ type: 'scatter', mode: 'markers', x: pontos.map((r) => r.pc1), y: pontos.map((r) => r.pc2), text: pontos.map((r) => r.data), marker: { color: pontos.map((r) => r.grupo === 'fim_de_semana' ? '#d7864e' : '#28775f'), size: 8, opacity: 0.7 }, hovertemplate: '%{text}<br>PC1 %{x:.3f}<br>PC2 %{y:.3f}<extra></extra>' }]} layout={{ xaxis: { title: 'PC1' }, yaxis: { title: 'PC2' }, paper_bgcolor: 'transparent', plot_bgcolor: 'transparent' }} /></div>
      </section>
    </div>
    <aside className="callout"><span>VARIÂNCIA EXPLICADA</span><strong>PC1 {(data.variancia_explicada[0] * 100).toLocaleString('pt-PT', { maximumFractionDigits: 1 })}%</strong><strong>PC2 {(data.variancia_explicada[1] * 100).toLocaleString('pt-PT', { maximumFractionDigits: 1 })}%</strong><small>O PCA associa-se a diferenças de perfil. O t-SNE não está incluído nesta vista; distâncias e eixos não têm leitura direta.</small></aside>
  </>;
}
