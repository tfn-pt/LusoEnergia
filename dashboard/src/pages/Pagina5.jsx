import { useEffect, useMemo, useRef, useState } from 'react';
import PlotlyChart from '../components/PlotlyChart.jsx';

const fmt = (v, c = 2) => Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: c });
const ptData = (iso) => `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)}`;
const ptHora = (iso) => `${ptData(iso)} · ${iso.slice(11, 16)}`;
const VELOCIDADES = [0.5, 1, 5, 15, 60];

function Gauge({ valor, esperado, unidade, semLeitura }) {
  const max = Math.max(esperado ? esperado * 2 : 4, valor ?? 0, 2);
  const ratio = semLeitura || valor == null ? 0 : Math.min(1, Math.max(0, valor / max));
  const ang = -90 + ratio * 180;
  const cor = semLeitura ? '#dc2626' : ratio > 0.85 ? '#d97706' : '#2563eb';
  return (
    <div className="gauge-box" aria-label={`Medidor: ${semLeitura ? 'Sem leitura' : `${fmt(valor)} ${unidade}`}`}>
      <svg viewBox="0 0 160 95" className="gauge-svg" aria-hidden="true">
        <path d="M 20 82 A 60 60 0 0 1 140 82" fill="none" stroke="var(--line)" strokeWidth="12" strokeLinecap="round" />
        <path d="M 20 82 A 60 60 0 0 1 140 82" fill="none" stroke={cor} strokeWidth="12" strokeLinecap="round" strokeDasharray={`${ratio * 188.5} 188.5`} />
        <g transform={`translate(80 82) rotate(${ang})`}>
          <line x1="0" y1="0" x2="0" y2="-48" stroke="var(--ink)" strokeWidth="3" strokeLinecap="round" />
          <circle cx="0" cy="0" r="5" fill="var(--ink)" />
        </g>
      </svg>
      <div className="gauge-meta">
        <strong>{semLeitura ? '0,00' : fmt(valor)} <small>{unidade}</small></strong>
        <span>{esperado != null ? `Habitual: ${fmt(esperado)} ${unidade}` : 'Sem referência anterior'}</span>
      </div>
    </div>
  );
}

export default function Pagina5({ data }) {
  const horas = data?.horas ?? [];
  const dias = data?.dias ?? [];
  const eventos = data?.eventos ?? [];
  const marcadores = data?.marcadores ?? [];

  const [escala, setEscala] = useState('hora');
  const [indiceH, setIndiceH] = useState(() => Math.min(24 * 14, Math.max(0, horas.length - 1)));
  const [indiceD, setIndiceD] = useState(() => Math.min(14, Math.max(0, dias.length - 1)));
  const [minuto, setMinuto] = useState(0);
  const [ativo, setAtivo] = useState(false);
  const [velIdx, setVelIdx] = useState(1);
  const [shardMes, setShardMes] = useState(null);
  const [carregandoMin, setCarregandoMin] = useState(false);
  const [copiado, setCopiado] = useState(false);
  const [alertFeed, setAlertFeed] = useState([]);
  const cacheMin = useRef(new Map());

  const idxPorHora = useMemo(() => new Map(horas.map((h, i) => [h.t, i])), [horas]);
  const idxPorDia = useMemo(() => new Map(dias.map((d, i) => [d.t, i])), [dias]);

  const horaObj = horas[indiceH] ?? {};
  const diaObj = dias[indiceD] ?? {};
  const dataAtual = escala === 'dia' ? (diaObj.t ?? '2007-02-01') : (horaObj.t ? horaObj.t.slice(0, 10) : '2007-02-01');
  const horaAtual = horaObj.t ? horaObj.t.slice(11, 13) : '00';
  const mesAtual = dataAtual.slice(0, 7);
  const minData = horas[0]?.t.slice(0, 10) ?? '2007-02-01';
  const maxData = horas[horas.length - 1]?.t.slice(0, 10) ?? '2008-07-31';

  useEffect(() => {
    if (escala !== 'minuto') return undefined;
    const emCache = cacheMin.current.get(mesAtual);
    if (emCache) { setShardMes(emCache); return undefined; }
    let cancelado = false;
    setCarregandoMin(true);
    fetch(`${import.meta.env.BASE_URL}artifacts/stream_min/${mesAtual}.json`)
      .then((r) => (r.ok ? r.json() : null))
      .then((json) => { if (!cancelado && json) { cacheMin.current.set(mesAtual, json); setShardMes(json); } })
      .finally(() => { if (!cancelado) setCarregandoMin(false); });
    return () => { cancelado = true; };
  }, [escala, mesAtual]);

  const avancar = (passo) => {
    if (escala === 'dia') {
      setIndiceD((v) => (v + passo + dias.length) % Math.max(1, dias.length));
    } else if (escala === 'hora') {
      setIndiceH((v) => (v + passo + horas.length) % Math.max(1, horas.length));
    } else {
      const totalMin = minuto + passo;
      const dH = Math.floor(totalMin / 60);
      setMinuto(((totalMin % 60) + 60) % 60);
      if (dH !== 0) setIndiceH((v) => (v + dH + horas.length) % Math.max(1, horas.length));
    }
  };

  useEffect(() => {
    if (!ativo) return undefined;
    const vel = VELOCIDADES[velIdx];
    const ms = vel < 1 ? 1000 : 500;
    const passo = vel < 1 ? 1 : Math.round(vel);
    const id = setInterval(() => avancar(passo), ms);
    return () => clearInterval(id);
  }, [ativo, velIdx, escala, minuto, horas.length, dias.length]);

  const saltarPara = (novaData, novaHora = horaAtual, novoMin = minuto) => {
    const posD = idxPorDia.get(novaData);
    if (posD != null) setIndiceD(posD);
    const posH = idxPorHora.get(`${novaData}T${novaHora}:00`);
    if (posH != null) setIndiceH(posH);
    setMinuto(Number(novoMin));
  };

  const minIdxNoMes = useMemo(() => {
    if (escala !== 'minuto' || !shardMes) return null;
    return (Number(dataAtual.slice(8, 10)) - 1) * 1440 + Number(horaAtual) * 60 + minuto;
  }, [escala, shardMes, dataAtual, horaAtual, minuto]);

  const srcAtual = escala === 'dia' ? diaObj : horaObj;
  const diaCompra = dias[idxPorDia.get(dataAtual) ?? indiceD] ?? diaObj;
  const valorAtual = escala === 'minuto' ? (minIdxNoMes != null ? shardMes?.kw?.[minIdxNoMes] : null) : srcAtual.kwh;
  const espAtual = srcAtual.esp;
  const covAtual = escala === 'minuto' ? (valorAtual == null ? 0 : 1) : (srcAtual.cov ?? 0);
  const unidade = escala === 'minuto' ? 'kW' : escala === 'hora' ? 'kWh/h' : 'kWh/dia';
  const semLeitura = valorAtual == null || covAtual < 0.5;
  const diferenca = !semLeitura && espAtual != null ? valorAtual - espAtual : null;
  const fracaoDia = srcAtual.rz != null ? Math.round(srcAtual.rz * 100) : null;
  const desvioVal = srcAtual.z;
  const excesso = !semLeitura && desvioVal != null && desvioVal >= 1.25;
  const minimo = !semLeitura && desvioVal != null && desvioVal <= -1.25;

  const semaforo = semLeitura
    ? { cls: 'danger-banner', tag: 'ALERTA VERMELHO · SEM LEITURA', msg: `Sem leituras válidas (${Math.round(covAtual * 100)}% cobertura). Falha técnica, nunca consumo zero.` }
    : excesso
      ? { cls: 'excess-banner', tag: 'ALARME DE EXCESSO · PICO DE CONSUMO', msg: `Desvio de +${fmt(desvioVal, 2)} unidades (acima do limite +1,25). Consumo muito superior à última semana.` }
      : srcAtual.aus === 1 || minimo
        ? { cls: 'limits-banner', tag: srcAtual.aus === 1 ? 'AVISO ÂMBAR · POSSÍVEL AUSÊNCIA' : 'ALARME DE MÍNIMO · QUEDA DE CONSUMO', msg: `Consumo a ${fracaoDia ?? '—'}% do habitual (desvio ${desvioVal != null ? fmt(desvioVal, 2) : '—'} vs. limite −1,25). Considerar reduzir compra.` }
        : { cls: 'ok-banner', tag: 'ESTADO VERDE · ROTINA NORMAL', msg: `Consumo do dia a ${fracaoDia ?? 100}% do habitual, dentro da faixa normal (±1,25).` };

  const dadosGrafico = useMemo(() => {
    if (escala === 'minuto' && shardMes && minIdxNoMes != null) {
      const ini = Math.max(0, minIdxNoMes - 119);
      const pts = [];
      const baseMs = new Date(`${shardMes.inicio}:00`).getTime();
      for (let i = ini; i <= minIdxNoMes; i++) {
        const d = new Date(baseMs + i * 60000);
        const lbl = `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
        const hPos = idxPorHora.get(`${shardMes.mes}-${String(d.getDate()).padStart(2, '0')}T${String(d.getHours()).padStart(2, '0')}:00`);
        pts.push({ x: lbl, y: shardMes.kw[i], e: hPos != null ? horas[hPos]?.esp : null });
      }
      return pts;
    }
    if (escala === 'dia') {
      return dias.slice(Math.max(0, indiceD - 29), indiceD + 1).map((r) => ({ x: ptData(r.t), y: r.kwh, e: r.esp }));
    }
    return horas.slice(Math.max(0, indiceH - 47), indiceH + 1).map((r) => ({ x: ptHora(r.t), y: r.kwh, e: r.esp }));
  }, [escala, shardMes, minIdxNoMes, indiceH, indiceD, horas, dias, idxPorHora]);

  const scrubberMax = escala === 'dia' ? Math.max(0, dias.length - 1) : Math.max(0, horas.length - 1);
  const scrubberVal = escala === 'dia' ? indiceD : indiceH;
  const momentoTexto = escala === 'dia' ? ptData(dataAtual) : `${ptData(dataAtual)} · ${horaAtual}:${escala === 'minuto' ? String(minuto).padStart(2, '0') : '00'}`;

  const copiarResumo = () => {
    const txt = `[LusoEnergia ${momentoTexto}] ${semaforo.tag} | Leitura: ${semLeitura ? 'Sem leitura' : `${fmt(valorAtual)} ${unidade}`} | Comprar amanhã: ~${fmt(diaCompra.ck, 1)} kWh (Confiança ${diaCompra.conf ?? 'Baixa'})`;
    navigator.clipboard?.writeText(txt);
    setCopiado(true);
    setTimeout(() => setCopiado(false), 1800);
  };

  useEffect(() => {
    if (!semLeitura && !excesso && !minimo && srcAtual.aus !== 1) return;
    const tipo = semLeitura ? 'Falha de leitura' : excesso ? 'Alarme de excesso' : srcAtual.aus === 1 ? 'Possível ausência' : 'Alarme de mínimo';
    const cls = semLeitura ? 'danger' : excesso ? 'excess' : 'warn';
    setAlertFeed((prev) => {
      if (prev[0]?.t === momentoTexto && prev[0]?.tipo === tipo) return prev;
      return [{ t: momentoTexto, data: dataAtual, hora: horaAtual, min: minuto, tipo, cls }, ...prev.filter((x) => x.t !== momentoTexto)].slice(0, 4);
    });
  }, [momentoTexto, semLeitura, excesso, minimo, srcAtual.aus]);

  return <>
    <div className="page-heading">
      <div><p className="eyebrow">ETAPA 5 · COCKPIT DO OPERADOR</p><h2>Simulação em Tempo Real & Decisão de Compra</h2></div>
      <p className="page-note">Controlos à esquerda; indicadores de leitura, desvios (±1,25), confiança de compra e gráfico à direita.</p>
    </div>

    <div className="cockpit-grid">
      <aside className="panel cockpit-controls" aria-label="Controlos do simulador">
        <div className="cockpit-head">
          <div>
            <p className="eyebrow">CONTROLO DO TEMPO</p>
            <h3 className="mono-inline">{momentoTexto}</h3>
          </div>
          {ativo && <span className="live-badge"><i aria-hidden="true" /> AO VIVO</span>}
        </div>

        <button type="button" className={`cta-play ${ativo ? 'is-running' : ''}`} onClick={() => setAtivo((v) => !v)}>
          {ativo ? '⏸ Pausar simulação' : '▶ Iniciar simulação'}
        </button>

        <div className="segmented" role="group" aria-label="Escala temporal">
          {[['minuto', 'Minuto'], ['hora', 'Hora'], ['dia', 'Dia']].map(([id, lbl]) => (
            <button key={id} type="button" className={escala === id ? 'seg-btn active' : 'seg-btn'} onClick={() => { setAtivo(false); setEscala(id); }}>
              {lbl}
            </button>
          ))}
        </div>

        <div className="step-row">
          <div className="step-group" aria-label="Avançar ou recuar passo">
            <button type="button" className="stream-btn" onClick={() => avancar(-1)} aria-label="Recuar um passo">−1</button>
            <button type="button" className="stream-btn" onClick={() => avancar(1)} aria-label="Avançar um passo">+1</button>
          </div>
          <div className="speed-box" aria-label="Controlo de velocidade">
            <button type="button" className="stream-btn" onClick={() => setVelIdx((v) => Math.max(0, v - 1))} disabled={velIdx === 0} aria-label="Diminuir velocidade">−</button>
            <span>{VELOCIDADES[velIdx]}x</span>
            <button type="button" className="stream-btn" onClick={() => setVelIdx((v) => Math.min(VELOCIDADES.length - 1, v + 1))} disabled={velIdx === VELOCIDADES.length - 1} aria-label="Aumentar velocidade">+</button>
          </div>
        </div>

        <div className="scrubber-wrap">
          <span className="scrubber-title">Linha temporal (vermelho = falha · âmbar = ausência)</span>
          <div className="scrubber-track">
            <div className="scrubber-marks" aria-hidden="true">
              {marcadores.map((m, i) => (
                <i key={i} className={m.tipo === 'falha' ? 'mark-danger' : 'mark-warn'} style={{ left: `${(m.idx_d / Math.max(1, dias.length - 1)) * 100}%` }} />
              ))}
            </div>
            <input type="range" aria-label="Posição na linha temporal" min={0} max={scrubberMax} value={scrubberVal} onChange={(e) => { setAtivo(false); const val = Number(e.target.value); if (escala === 'dia') setIndiceD(val); else setIndiceH(val); }} />
          </div>
        </div>

        <div className="controls cockpit-inputs">
          <label>Dia<input type="date" min={minData} max={maxData} value={dataAtual} onChange={(e) => saltarPara(e.target.value)} /></label>
          {escala !== 'dia' && (
            <label>Hora<select value={horaAtual} onChange={(e) => saltarPara(dataAtual, e.target.value)}>{Array.from({ length: 24 }, (_, h) => <option key={h} value={String(h).padStart(2, '0')}>{String(h).padStart(2, '0')}:00</option>)}</select></label>
          )}
          {escala === 'minuto' && (
            <label>Minuto<select value={minuto} onChange={(e) => saltarPara(dataAtual, horaAtual, Number(e.target.value))}>{Array.from({ length: 60 }, (_, m) => <option key={m} value={m}>{String(m).padStart(2, '0')}</option>)}</select></label>
          )}
        </div>

        <div className="cockpit-shortcuts">
          <button type="button" className="pill-btn" onClick={() => { setAtivo(false); if (escala === 'dia') setEscala('hora'); saltarPara(dataAtual, '23', 0); }}>Fim do dia (23:00)</button>
          {eventos.filter((e) => e.grupo !== 'franca').map((ev) => (
            <button key={ev.id} type="button" className={`pill-btn ${ev.id === 'falha' ? 'pill-danger' : ev.id === 'excesso' ? 'pill-excess' : (ev.id === 'ausencia' || ev.id === 'minimo') ? 'pill-warn' : ''}`} onClick={() => { setAtivo(false); saltarPara(ev.t.slice(0, 10), ev.t.slice(11, 13), 0); }}>
              {ev.label}
            </button>
          ))}
          <button type="button" className="pill-btn" onClick={copiarResumo}>{copiado ? 'Resumo copiado!' : 'Copiar resumo'}</button>
        </div>

        {eventos.some((e) => e.grupo === 'franca') && (
          <label className="franca-select">
            Eventos históricos em França (2007)
            <select defaultValue="" onChange={(e) => { if (!e.target.value) return; const ev = eventos.find((x) => x.id === e.target.value); if (ev) { setAtivo(false); saltarPara(ev.t.slice(0, 10), ev.t.slice(11, 13), 0); } }}>
              <option value="">Escolher evento em França…</option>
              {eventos.filter((e) => e.grupo === 'franca').map((ev) => (
                <option key={ev.id} value={ev.id}>{ev.label} ({ptData(ev.t.slice(0, 10))})</option>
              ))}
            </select>
          </label>
        )}

        <div className="calc-note">
          <strong>Como é calculado:</strong> Minuto mede potência instantânea (`kW`); Hora e Dia medem energia (`kWh`). O esperado e o desvio (±1,25) usam apenas dias anteriores — zero dados futuros.
        </div>
      </aside>

      <div className="cockpit-main">
        <aside className={semaforo.cls} role={semLeitura ? 'alert' : 'status'}>
          <strong>{semaforo.tag}</strong>
          <span>{semaforo.msg}</span>
        </aside>

        <div className="cockpit-kpis kpi-6">
          <article className={semLeitura ? 'kpi kpi-danger' : 'kpi'}>
            <span>MEDIDOR INSTANTÂNEO</span>
            <Gauge valor={valorAtual} esperado={espAtual} unidade={unidade} semLeitura={semLeitura} />
            <i>Cobertura: {Math.round(covAtual * 100)}% {carregandoMin ? '· a carregar…' : ''}</i>
          </article>

          <article className="kpi">
            <span>HOJE ATÉ ESTA HORA</span>
            <strong>{horaObj.ar != null ? `${fmt(horaObj.ar, 1)} ` : '—'}<small>kWh</small></strong>
            <i>{horaObj.ae != null ? `Habitual até esta hora: ${fmt(horaObj.ae, 1)} kWh` : 'Acumulado do dia'}</i>
          </article>

          <article className="kpi">
            <span>ESPERADO (ZERO FUGAS)</span>
            <strong>{espAtual != null ? `${fmt(espAtual)} ` : '—'}{espAtual != null && <small>{unidade}</small>}</strong>
            <i>{diferenca == null ? 'Só com dias anteriores' : `${diferenca >= 0 ? '+' : ''}${fmt(diferenca)} ${unidade} vs. passado`}</i>
          </article>

          <article className={`kpi ${excesso ? 'kpi-excess' : minimo ? 'kpi-alert' : 'kpi-ok'}`}>
            <span>DESVIO (7 DIAS · LIMITE ±1,25)</span>
            <strong>{desvioVal != null ? `${desvioVal >= 0 ? '+' : ''}${fmt(desvioVal, 2)}` : '—'}</strong>
            <i>{excesso ? 'Acima de +1,25: alarme de excesso' : minimo ? 'Abaixo de −1,25: alarme de mínimo' : 'Dentro dos limites normais'}</i>
          </article>

          <article className={`kpi ${srcAtual.aus === 1 ? 'kpi-alert' : ''}`}>
            <span>CONSUMO DO DIA VS. NORMAL</span>
            <strong>{fracaoDia != null ? `${fracaoDia}` : '—'}<small>%</small></strong>
            <i>{srcAtual.aus === 1 ? 'Compatível com ausência (sem etiquetas)' : 'Comparado com últimos 28 dias'}</i>
          </article>

          <article className={`kpi ${diaCompra.conf === 'Alta' ? 'kpi-ok' : 'kpi-alert'}`}>
            <span>COMPRAR AMANHÃ · CONFIANÇA {String(diaCompra.conf ?? 'Baixa').toUpperCase()}</span>
            <strong>{diaCompra.ck != null ? `~${fmt(diaCompra.ck, 1)} ` : '—'}{diaCompra.ck != null && <small>kWh</small>}</strong>
            <i>{diaCompra.cmin != null ? `Intervalo seguro: ${fmt(diaCompra.cmin, 1)}–${fmt(diaCompra.cmax, 1)} kWh · ` : ''}{diaCompra.mot}</i>
          </article>
        </div>

        <section className="panel cockpit-chart">
          <div className="panel-head">
            <div>
              <p className="eyebrow">JANELA EM TEMPO REAL</p>
              <h3>{escala === 'minuto' ? 'Últimas 2 horas (minuto a minuto)' : escala === 'hora' ? 'Últimas 48 horas (hora a hora)' : 'Últimos 30 dias (dia a dia)'}</h3>
              <p className="chart-help"><strong>Como ler:</strong> linha azul = consumo real; linha laranja = esperado só com o passado. Quebras = falha de leitura.</p>
            </div>
            {alertFeed.length > 0 && (
              <div className="alert-feed" aria-label="Feed de alertas do turno">
                <span>Registo do turno:</span>
                {alertFeed.map((a) => (
                  <button key={`${a.t}-${a.tipo}`} type="button" className={`feed-chip feed-${a.cls}`} onClick={() => { setAtivo(false); saltarPara(a.data, a.hora, a.min); }}>
                    {a.t.slice(0, 5)} {a.t.slice(13)} · {a.tipo}
                  </button>
                ))}
              </div>
            )}
          </div>
          <div className="chart chart-medium">
            <PlotlyChart
              dados={[
                { type: 'scatter', mode: escala === 'minuto' ? 'lines' : 'lines+markers', name: `Real (${unidade})`, x: dadosGrafico.map((r) => r.x), y: dadosGrafico.map((r) => r.y), line: { color: semLeitura ? '#dc2626' : excesso ? '#ea580c' : '#2563eb', width: 2.5 }, marker: { size: 5 }, connectgaps: false },
                { type: 'scatter', mode: 'lines', name: `Esperado causal (${unidade})`, x: dadosGrafico.map((r) => r.x), y: dadosGrafico.map((r) => r.e), line: { color: '#d97706', width: 2, dash: 'dot' } },
              ]}
              layout={{ title: { text: `Janela até ${momentoTexto}` }, yaxis: { title: `Consumo (${unidade})`, rangemode: 'tozero' }, xaxis: { title: 'Tempo', nticks: 8 }, legend: { orientation: 'h', y: 1.15 }, paper_bgcolor: 'transparent', plot_bgcolor: 'transparent' }}
              descricao="Gráfico em tempo real do consumo observado comparado com o esperado causal."
            />
          </div>
        </section>
      </div>
    </div>
  </>;
}
