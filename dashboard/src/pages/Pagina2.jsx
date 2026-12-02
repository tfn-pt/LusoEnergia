import { useState } from 'react';
const fmt = (v) => Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: 1 });
export default function Pagina2({ data }) {
  const [perfil, setPerfil] = useState('semanal');
  const series = perfil === 'semanal' ? data.perfil_semanal : data.perfil_diario; const eixo = perfil === 'semanal' ? 'dia_nome' : 'hora_label'; const resumo = data.resumo_fim_semana;
  return <>
    <div className="page-heading"><div><p className="eyebrow">ETAPA 2 · ROTINAS E PADRÕES</p><h2>Que ritmos aparecem?</h2></div><p className="page-note">Para o gestor: planear compras de energia a partir de padrões observados.</p></div>
    <section className="summary-strip" aria-label="Resumo entre fim de semana e dia útil"><div><span>FIM DE SEMANA</span><strong>{fmt(resumo?.fim_de_semana_kwh)} kWh/dia</strong></div><div><span>DIA ÚTIL</span><strong>{fmt(resumo?.dia_util_kwh)} kWh/dia</strong></div><div><span>DIFERENÇA</span><strong>{fmt(resumo?.diferenca_pct)}%</strong></div></section>
    <section className="panel"><div className="panel-head"><div><p className="eyebrow">PERFIL MÉDIO</p><h3>O consumo médio muda ao longo da semana?</h3><p className="chart-help"><strong>Como ler:</strong> compare a altura das barras; cada barra é energia média por dia (kWh).</p><p className="chart-meaning"><strong>O que isto significa:</strong> {resumo?.conclusao}</p></div><label className="control">Ver por<select value={perfil} onChange={(e) => setPerfil(e.target.value)}><option value="semanal">dia da semana</option><option value="diario">hora do dia</option></select></label></div><div className="chart chart-medium"><div className="chart-title">Energia média por dia (kWh)</div><div className="simple-bars">{series.map((r) => <div className="bar-item" key={r[eixo]}><span style={{ height: `${Math.max(4, (r.kwh / Math.max(...series.map((x) => x.kwh))) * 100)}%` }} title={`${r[eixo]} · ${fmt(r.kwh)} kWh/dia`} /><small>{r[eixo]}</small></div>)}</div><div className="axis-label">Energia por dia (kWh)</div></div><div className="legend"><span><i style={{ background: '#28775f' }} /> energia média</span></div></section>
  </>;
}
