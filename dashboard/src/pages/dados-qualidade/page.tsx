import { useMemo, useState } from 'react';
import PlotlyChart from '../../components/PlotlyChart';
import type { Data } from 'plotly.js';
import type { QualidadeData } from '../../types';
import { useDados } from '../../app/layout';
import { camadasEstacoes, camadasMeses, CORES_ESTACAO } from '../../lib/estacoes';

const fmt = (v: number | null | undefined, casas = 2) =>
  Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: casas });

const nomes: Record<string, string> = {
  Global_active_power: 'Potência ativa global (kW)',
  Global_reactive_power: 'Potência reativa global (kW)',
  Voltage: 'Tensão elétrica (V)',
  Global_intensity: 'Intensidade de corrente (A)',
  Sub_metering_1: 'Cozinha (Wh)',
  Sub_metering_2: 'Lavandaria e frigorífico (Wh)',
  Sub_metering_3: 'Termoacumulador e ar condicionado (Wh)',
};

const MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
const pt = (iso: string | null | undefined) =>
  iso ? iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4) : '—';
const mesPt = (anoMes: string) => `${MESES[Number(anoMes.slice(5, 7)) - 1]} ${anoMes.slice(0, 4)}`;

// Cores das 5 classes calculadas em Python (lusoenergia.plots.classe_falha).
const CLASSES = [
  { cor: '#e7efe9', rotulo: 'sem falhas' },
  { cor: '#f3d36b', rotulo: '1 a 5 minutos' },
  { cor: '#f08c2e', rotulo: '6 minutos a 6 horas' },
  { cor: '#c2410c', rotulo: 'mais de 6 horas' },
  { cor: '#7f1d1d', rotulo: 'dia inteiro sem leituras' },
];
const ESCALA_CLASSES = CLASSES.flatMap((c, i) => [
  [i / 5, c.cor],
  [(i + 1) / 5, c.cor],
]) as [number, string][];

const nivelTexto = (nivel: 1 | 2 | 3) =>
  nivel === 1
    ? 'Curta (até 5 min): repete-se o último valor medido'
    : nivel === 2
      ? 'Média (5 min a 6 h): fica vazia, sem inventar valores'
      : 'Longa (mais de 6 h): falha de medição, nunca conta como consumo zero';

export default function DadosQualidadePage() {
  const { dados } = useDados();
  if (!dados) return null;
  return <Conteudo data={dados.p1_qualidade} />;
}

function Conteudo({ data }: { data: QualidadeData }) {
  const variaveis = useMemo(() => [...new Set(data.missing_por_dia.map((r) => r.variavel))], [data]);
  const [variavel, setVariavel] = useState<string>(variaveis[0] ?? '');
  const [duracao, setDuracao] = useState<string>('todos');

  const faixas = data.contexto_temporal?.faixas_estacoes;
  const calendario = useMemo(() => data.missing_calendario ?? [], [data]);
  const lacunas = data.lacunas.filter((r) => duracao === 'todos' || String(r.escalao) === duracao);
  const maiorHoras = (data.kpis.maior_lacuna_min ?? 0) / 60;

  // Mapa de calor: linhas = meses, colunas = dias 1–31 (só reorganiza o JSON, sem estatística).
  const mapa = useMemo(() => {
    const linhas = data.missing_por_dia.filter((r) => r.variavel === variavel);
    const meses = [...new Set(linhas.map((r) => r.data.slice(0, 7)))];
    const z = meses.map(() => Array<number | null>(31).fill(null));
    const texto = meses.map(() => Array<string>(31).fill(''));
    const info = meses.map(() => Array<string>(31).fill('dia que não existe neste mês'));
    for (const r of linhas) {
      const i = meses.indexOf(r.data.slice(0, 7));
      const d = Number(r.data.slice(8, 10)) - 1;
      const minutos = r.min_em_falta ?? 0;
      z[i][d] = r.classe ?? 0;
      texto[i][d] = minutos === 0 ? '' : minutos >= 1440 ? 'todo' : String(minutos);
      info[i][d] = minutos === 0
        ? `${pt(r.data)} · todos os minutos registados`
        : `${pt(r.data)} · ${fmt(minutos, 0)} minutos sem leitura (${fmt(r.pct, 1)}% do dia)`;
    }
    const est = new Map(calendario.map((c) => [c.data.slice(0, 7), c.estacao]));
    const rotulos = meses.map((m) => `${mesPt(m)} · ${est.get(m) ?? ''}`);
    return { z, texto, info, rotulos, meses };
  }, [data.missing_por_dia, variavel, calendario]);

  const graficoCalendario = [
    {
      type: 'heatmap',
      x: Array.from({ length: 31 }, (_, i) => i + 1),
      y: mapa.rotulos,
      z: mapa.z,
      text: mapa.texto,
      texttemplate: '%{text}',
      textfont: { size: 10, color: '#1f2937' },
      customdata: mapa.info,
      hovertemplate: '%{customdata}<extra></extra>',
      colorscale: ESCALA_CLASSES,
      zmin: -0.5,
      zmax: 4.5,
      showscale: false,
      xgap: 2,
      ygap: 2,
      hoverongaps: false,
    },
  ] as unknown as Data[];

  const comFalha = calendario.filter((d) => d.min_em_falta > 0);
  const graficoDias: Data[] = [
    {
      type: 'bar',
      x: comFalha.map((d) => d.data),
      y: comFalha.map((d) => d.min_em_falta),
      marker: { color: comFalha.map((d) => CLASSES[d.classe].cor) },
      customdata: comFalha.map((d) => [pt(d.data), d.estacao]),
      hovertemplate: '<b>%{customdata[0]}</b> (%{customdata[1]})<br>%{y} minutos sem leitura<extra></extra>',
      name: 'Minutos sem leitura',
    },
  ];

  const mensal = data.missing_por_mes ?? [];
  const graficoMensal: Data[] = [
    {
      type: 'bar',
      x: mensal.map((m) => mesPt(m.mes)),
      y: mensal.map((m) => m.pct),
      marker: { color: mensal.map((m) => (m.estacao ? CORES_ESTACAO[m.estacao] : '#28775f')) },
      customdata: mensal.map((m) => m.estacao ?? ''),
      hovertemplate: '<b>%{x}</b> (%{customdata})<br>Minutos sem leitura: %{y:.2f}% do mês<extra></extra>',
      name: 'Leituras em falta (%)',
    },
  ];

  const porVariavel = data.missing_por_variavel ?? [];

  return (
    <>
      <div className="page-heading">
        <div>
          <p className="eyebrow">ETAPA 1 · OS DADOS SÃO DE CONFIANÇA?</p>
          <h2>O contador registou todos os minutos?</h2>
        </div>
        <p className="page-note">Antes de tirar conclusões, vemos onde o registo falhou. Um dado em falta nunca é tratado como «a casa não gastou nada».</p>
      </div>

      <div className="kpi-grid">
        <article className="kpi">
          <span>GASTO MÉDIO POR DIA</span>
          <strong>{fmt(data.kpis.consumo_medio_diario)} <small>kWh/dia</small></strong>
          <i>1 kWh ≈ um aquecedor de 1000 W ligado durante 1 hora</i>
        </article>
        <article className="kpi">
          <span>MINUTOS SEM LEITURA</span>
          <strong>{fmt(data.kpis.missing_pct, 2)}<small>%</small></strong>
          <i>em cada 200 minutos, falta mais ou menos 1</i>
        </article>
        <article className="kpi kpi-alert">
          <span>MAIOR FALHA SEGUIDA</span>
          <strong>{fmt(maiorHoras, 0)} <small>horas</small></strong>
          {data.kpis.dia_sem_leituras
            ? <a href="#lacunas">{fmt(data.kpis.maior_lacuna_min, 0)} minutos · dia vazio: {pt(data.kpis.dia_sem_leituras)} ↓</a>
            : <i>não houve nenhum dia vazio</i>}
        </article>
      </div>

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">CALENDÁRIO DAS FALHAS · UM QUADRADO POR DIA</p>
            <h3>Que dias têm falhas? Quase nenhum, e o pior foi no fim de abril de 2007</h3>
            <p className="chart-help">
              <strong>Como ler:</strong> cada linha é um mês e cada quadrado é um dia (do dia 1 ao 31). Verde-claro = tudo registado.
              Do amarelo ao vermelho-escuro = cada vez mais minutos sem leitura; o número dentro do quadrado diz quantos.
              Passe o rato (ou toque) num quadrado para ver a data.
            </p>
            <p className="chart-meaning">
              <strong>O que isto mostra:</strong> {data.kpis.conclusao}{' '}
              {data.variaveis_falham_juntas
                ? 'As 7 medições falham sempre ao mesmo tempo: quando o registo pára, pára tudo. Por isso o calendário é igual para todas.'
                : 'Mude a medição para comparar.'}
            </p>
          </div>
          <label className="control">
            Medição
            <select value={variavel} onChange={(e) => setVariavel(e.target.value)}>
              {variaveis.map((v) => (
                <option key={v} value={v}>{nomes[v] ?? v}</option>
              ))}
            </select>
          </label>
        </div>
        <p className="scroll-hint">Num ecrã pequeno, deslize o calendário para o lado para ver todos os dias.</p>
        <div className="chart-scroll">
          <div className="chart-scroll-inner">
        <PlotlyChart
          dados={graficoCalendario}
          altura={Math.max(360, mapa.meses.length * 26 + 80)}
          layout={{
            xaxis: { title: { text: 'Dia do mês' }, tickmode: 'linear', dtick: 1, tick0: 1, side: 'top', fixedrange: true, showgrid: false },
            yaxis: { autorange: 'reversed', fixedrange: true, showgrid: false, automargin: true },
            margin: { l: 128, r: 12, t: 44, b: 16 },
          }}
          descricao="Calendário de leituras em falta: um quadrado por dia, uma linha por mês, cor pela quantidade de minutos sem leitura."
        />
          </div>
        </div>
        <div className="legend" aria-label="Legenda das cores do calendário">
          {CLASSES.map((c) => (
            <span key={c.rotulo}><i style={{ background: c.cor }} /> {c.rotulo}</span>
          ))}
        </div>
      </section>

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">LINHA DO TEMPO COM AS ESTAÇÕES</p>
            <h3>As falhas pequenas espalham-se pelo ano; a grande fica na primavera de 2007</h3>
            <p className="chart-help">
              <strong>Como ler:</strong> cada barra é um dia com falhas; quanto mais alta, mais minutos faltaram. A escala sobe aos saltos
              (1, 10, 100, 1000) para as falhas de 1 minuto não desaparecerem. O fundo colorido indica a estação, só pelo calendário.
            </p>
            <p className="chart-meaning">
              <strong>O que isto mostra:</strong> não há uma estação com muito mais falhas do que as outras; a falha grande é um bloco único de vários dias seguidos.
            </p>
          </div>
        </div>
        <PlotlyChart
          dados={graficoDias}
          altura={300}
          layout={{
            ...camadasEstacoes(faixas),
            yaxis: { title: { text: 'Minutos sem leitura' }, type: 'log', range: [-0.15, 3.5], tickvals: [1, 10, 100, 1000], ticktext: ['1', '10', '100', '1000'] },
            xaxis: { type: 'date', tickformat: '%b %Y', range: [faixas?.[0]?.inicio, faixas?.[faixas.length - 1]?.fim] },
            margin: { l: 64, r: 20, t: 32, b: 48 },
          }}
          descricao="Minutos sem leitura em cada dia com falhas, numa linha do tempo com as estações ao fundo."
        />
        {data.contexto_temporal?.nota && (
          <div className="limit-box">
            <strong>Sobre as estações:</strong> {data.contexto_temporal.nota}
          </div>
        )}
      </section>

      {mensal.length > 0 && (
        <section className="panel">
          <div className="panel-head">
            <div>
              <p className="eyebrow">RESUMO POR MÊS</p>
              <h3>Abril de 2007 é o único mês com muitas falhas (8,6% dos minutos)</h3>
              <p className="chart-help">
                <strong>Como ler:</strong> cada barra é um mês; a altura é a parte dos minutos desse mês sem leitura. A cor da barra é a estação.
              </p>
              <p className="chart-meaning">
                <strong>O que isto mostra:</strong> nos outros 17 meses quase não falta nada. Um resumo por mês esconde os dias; por isso o calendário acima mostra cada dia.
              </p>
            </div>
          </div>
          <PlotlyChart
            dados={graficoMensal}
            altura={290}
            layout={{
              ...camadasMeses(mensal.map((m) => m.estacao)),
              yaxis: { title: { text: 'Minutos sem leitura (% do mês)' }, rangemode: 'tozero' },
              xaxis: { title: { text: 'Mês' }, tickangle: -35 },
              margin: { l: 64, r: 20, t: 20, b: 72 },
            }}
            descricao="Percentagem de minutos sem leitura por mês, com a cor da estação."
          />
          {porVariavel.length > 0 && (
            <details>
              <summary>Ver a parte em falta de cada medição</summary>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Medição</th><th>Minutos sem leitura</th></tr></thead>
                  <tbody>
                    {porVariavel.map((v) => (
                      <tr key={v.variavel}><td>{nomes[v.variavel] ?? v.variavel}</td><td>{fmt(v.pct, 2)}%</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
          )}
          <div className="limit-box">
            <strong>O que isto não permite concluir:</strong> saber onde faltam minutos não permite concluir que as falhas foram ao acaso,
            nem garantir que não coincidiram com dias de consumo diferente.
          </div>
        </section>
      )}

      <section className="panel" id="lacunas">
        <div className="panel-head">
          <div>
            <p className="eyebrow">REGRA DE TRATAMENTO EM 3 NÍVEIS</p>
            <h3>O que fazemos a cada falha depende de quanto tempo durou</h3>
            <p className="chart-help">
              <strong>Como ler:</strong> escolha a duração para filtrar a lista. Nunca usamos valores do futuro para tapar buracos.
            </p>
            <p className="chart-meaning">
              <strong>O que isto mostra:</strong> até 5 minutos repete-se o último valor medido; de 5 minutos a 6 horas o buraco fica vazio
              (e o dia só entra nas contas se tiver pelo menos 80% dos minutos); mais de 6 horas é falha de medição e nunca conta como consumo zero.
            </p>
          </div>
          <label className="control">
            Duração da falha
            <select value={duracao} onChange={(e) => setDuracao(e.target.value)}>
              <option value="todos">Todas ({data.lacunas.length})</option>
              <option value="1">Até 5 min</option>
              <option value="2">5 min a 6 h</option>
              <option value="3">Mais de 6 h</option>
            </select>
          </label>
        </div>
        <details open={duracao !== 'todos'}>
          <summary>Ver lista de falhas ({lacunas.length})</summary>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Começou</th>
                  <th>Acabou</th>
                  <th>Duração</th>
                  <th>O que fizemos</th>
                </tr>
              </thead>
              <tbody>
                {lacunas.map((l, i) => (
                  <tr key={`${l.inicio}-${i}`} className={l.escalao === 3 ? 'selected-row' : ''}>
                    <td>{pt(l.inicio)} {l.inicio.slice(11, 16)}</td>
                    <td>{pt(l.fim)} {l.fim.slice(11, 16)}</td>
                    <td>{fmt(l.min, 0)} min</td>
                    <td>{nivelTexto(l.escalao)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </section>
    </>
  );
}
