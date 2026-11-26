import { useState } from 'react';
import PlotlyChart from '../../components/PlotlyChart';
import type { Data, Layout } from 'plotly.js';
import type { Estacao, PerfisData } from '../../types';
import { useDados } from '../../app/layout';
import { camadasMeses, CORES_ESTACAO } from '../../lib/estacoes';

const MESES_CURTOS = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
const mesPt = (anoMes: string) => `${MESES_CURTOS[Number(anoMes.slice(5, 7)) - 1]} ${anoMes.slice(0, 4)}`;
const ESTACOES: Estacao[] = ['inverno', 'primavera', 'verão', 'outono'];

const fmt = (v: number | null | undefined, casas = 1) =>
  Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: casas });

const pt = (iso: string | null | undefined) =>
  iso ? iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4) : '—';

const MESES_PT = ['', 'Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'];

export default function RotinasPadroesPage() {
  const { dados } = useDados();
  if (!dados) return null;
  return <Conteudo data={dados.p2_perfis} />;
}

function Conteudo({ data }: { data: PerfisData }) {
  const [vistaRitmo, setVistaRitmo] = useState<'horario_tipo' | 'semanal' | 'mensal'>('horario_tipo');
  const [vistaSub, setVistaSub] = useState<'global' | 'mensal'>('mensal');
  const [grupoMapa, setGrupoMapa] = useState<'todos' | 'dia_util' | 'fim_de_semana'>('todos');
  const [corMapa, setCorMapa] = useState<'tipo' | 'estacao'>('tipo');
  const [pcSel, setPcSel] = useState<number>(0);

  const resumo = data.resumo_fim_semana;
  const horarioTipo = data.perfil_horario_tipo_dia ?? [];
  const subGlobal = data.submedicoes?.global ?? [];
  const subMensal = data.submedicoes?.mensal ?? [];
  const mesesResumo = data.resumo_mensal?.mensal ?? [];
  const homologo = data.resumo_mensal?.homologo ?? [];
  const outliers = data.outliers_investigados ?? [];
  const pico = data.pico_diario;

  // Gráfico 1: Ritmos (3 vistas interativas)
  let dadosRitmo: Data[] = [];
  let layoutRitmo: Partial<Layout> = {};
  let tituloRitmo = 'Nos dias úteis a casa «acorda» às 07h; ao fim de semana gasta mais à hora de almoço e à tarde';
  let ajudaRitmo = 'Duas linhas: verde = dias úteis, laranja = fim de semana. Cada ponto é a energia média gasta nessa hora. Passe o rato para comparar.';
  let mostraRitmo = 'Às 07h dos dias úteis gasta-se mais do dobro do fim de semana; às 14h é ao contrário (+82% ao fim de semana). Isto é compatível com haver mais gente em casa ao fim de semana.';
  let naoConcluiRitmo = 'Este perfil resume uma única habitação e não permite concluir motivos exatos das rotinas nem generalizar para outras famílias.';

  if (vistaRitmo === 'horario_tipo' && horarioTipo.length > 0) {
    dadosRitmo = [
      {
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Dia útil (seg–sex)',
        x: horarioTipo.map((r) => r.hora_label),
        y: horarioTipo.map((r) => r.dia_util),
        line: { color: '#28775f', width: 2.5 },
        marker: { size: 6 },
        hovertemplate: '<b>%{x} · Dia útil</b><br>%{y:.2f} kWh/hora<extra></extra>',
      },
      {
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Fim de semana (sáb–dom)',
        x: horarioTipo.map((r) => r.hora_label),
        y: horarioTipo.map((r) => r.fim_de_semana),
        line: { color: '#d97706', width: 2.5 },
        marker: { size: 6 },
        hovertemplate: '<b>%{x} · Fim de semana</b><br>%{y:.2f} kWh/hora<extra></extra>',
      },
    ];
    layoutRitmo = {
      yaxis: { title: { text: 'Energia média (kWh/hora)' }, rangemode: 'tozero' },
      xaxis: { title: { text: 'Hora do dia' } },
      hovermode: 'x unified',
      legend: { orientation: 'h', y: 1.15 },
    };
  } else if (vistaRitmo === 'semanal') {
    tituloRitmo = `Sábado e domingo lideram o consumo (+${fmt(resumo?.diferenca_pct, 1)}% face aos dias úteis)`;
    ajudaRitmo = 'Cada barra mostra a energia média diária (kWh/dia). Passe o rato para ver também cozinha, lavandaria e noite.';
    mostraRitmo = `${resumo?.conclusao ?? ''} Além do fim de semana, a lavandaria concentra-se à terça-feira e ao domingo, e a cozinha quase duplica ao sábado e domingo.`;
    dadosRitmo = [
      {
        type: 'bar',
        x: data.perfil_semanal.map((r) => r.dia_nome),
        y: data.perfil_semanal.map((r) => r.kwh),
        customdata: data.perfil_semanal.map((r) => [r.cozinha_kwh, r.lavandaria_kwh, r.aquecimento_kwh, r.noite_kwh]),
        marker: {
          color: data.perfil_semanal.map((r) => (r.dia_semana >= 5 ? '#d97706' : '#28775f')),
        },
        hovertemplate:
          '<b>%{x}</b><br>Total médio: %{y:.2f} kWh/dia' +
          '<br>Cozinha: %{customdata[0]:.2f} kWh · Lavandaria: %{customdata[1]:.2f} kWh' +
          '<br>Termoacumulador/AC: %{customdata[2]:.2f} kWh · Noite (00h–06h): %{customdata[3]:.2f} kWh<extra></extra>',
        name: 'Energia média diária',
      },
    ];
    layoutRitmo = {
      yaxis: { title: { text: 'Energia média (kWh/dia)' }, rangemode: 'tozero' },
      xaxis: { title: { text: 'Dia da semana' } },
    };
  } else {
    tituloRitmo = 'Nos meses frios gasta-se mais do dobro do verão, mas o mesmo mês mudou até 25% de um ano para o outro';
    ajudaRitmo = 'Cada barra é um mês, pintada com a cor da estação (azul = inverno, verde = primavera, amarelo = verão, castanho = outono). A linha tracejada é a mediana: o dia «do meio» desse mês.';
    mostraRitmo = 'Dezembro de 2007 atingiu 39,0 kWh/dia contra 16,0 kWh/dia em julho de 2007. Nos 6 meses repetidos (fev–jul), 2008 variou entre −15,7% (fev) e +24,9% (abr) face a 2007.';
    naoConcluiRitmo = 'São só 18 meses (cerca de 1,5 voltas ao ano): cada estação aparece uma ou duas vezes. Os meses frios associam-se a mais consumo, mas isto não permite concluir um padrão anual que se repita.';
    dadosRitmo = [
      {
        type: 'bar',
        name: 'Média diária (kWh/dia)',
        x: mesesResumo.map((r) => mesPt(r.mes)),
        y: mesesResumo.map((r) => r.media),
        customdata: mesesResumo.map((r) => r.estacao ?? ''),
        marker: {
          color: mesesResumo.map((r) => (r.estacao ? CORES_ESTACAO[r.estacao] : '#28775f')),
        },
        hovertemplate: '<b>%{x}</b> (%{customdata})<br>Média: %{y:.2f} kWh/dia<extra></extra>',
      },
      {
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Mediana diária (kWh/dia)',
        x: mesesResumo.map((r) => mesPt(r.mes)),
        y: mesesResumo.map((r) => r.mediana),
        line: { color: '#172d27', width: 2, dash: 'dot' },
        hovertemplate: '<b>%{x}</b><br>Mediana: %{y:.2f} kWh/dia<extra></extra>',
      },
    ];
    layoutRitmo = {
      ...camadasMeses(mesesResumo.map((r) => r.estacao)),
      yaxis: { title: { text: 'Energia por dia (kWh/dia)' }, rangemode: 'tozero' },
      xaxis: { title: { text: 'Mês (cor = estação)' }, tickangle: -30 },
      hovermode: 'x unified',
      legend: { orientation: 'h', y: 1.15 },
      margin: { l: 58, r: 20, t: 36, b: 64 },
    };
  }

  // Gráfico 2: Submedições
  const dadosSub: Data[] =
    vistaSub === 'global'
      ? [
          {
            type: 'bar',
            orientation: 'h',
            y: subGlobal.map((s) => s.nome),
            x: subGlobal.map((s) => s.pct),
            customdata: subGlobal.map((s) => [s.kwh_dia, s.kwh_total]),
            marker: { color: ['#94a3b8', '#d97706', '#0e7c86', '#6940a5'] },
            hovertemplate:
              '<b>%{y}</b><br>Peso no total: %{x:.1f}%<br>Média: %{customdata[0]:.2f} kWh/dia<extra></extra>',
          },
        ]
      : [
          {
            type: 'bar',
            name: 'Termoacumulador e AC',
            x: subMensal.map((m) => mesPt(m.mes)),
            y: subMensal.map((m) => m.aquecimento_kwh),
            marker: { color: '#d97706' },
            hovertemplate: 'Termoacumulador/AC: %{y:.2f} kWh/dia<extra></extra>',
          },
          {
            type: 'bar',
            name: 'Lavandaria e frigorífico',
            x: subMensal.map((m) => mesPt(m.mes)),
            y: subMensal.map((m) => m.lavandaria_kwh),
            marker: { color: '#0e7c86' },
            hovertemplate: 'Lavandaria/frigorífico: %{y:.2f} kWh/dia<extra></extra>',
          },
          {
            type: 'bar',
            name: 'Cozinha',
            x: subMensal.map((m) => mesPt(m.mes)),
            y: subMensal.map((m) => m.cozinha_kwh),
            marker: { color: '#6940a5' },
            hovertemplate: 'Cozinha: %{y:.2f} kWh/dia<extra></extra>',
          },
          {
            type: 'bar',
            name: 'Resto não submedido',
            x: subMensal.map((m) => mesPt(m.mes)),
            y: subMensal.map((m) => m.resto_kwh),
            marker: { color: '#94a3b8' },
            hovertemplate: 'Resto não submedido: %{y:.2f} kWh/dia<extra></extra>',
          },
        ];

  const mesResumoEstacao = new Map(mesesResumo.map((r) => [r.mes, r.estacao]));

  // Gráfico 3: Drill-down do dia de maior consumo
  const dadosPico: Data[] = pico
    ? [
        {
          type: 'bar',
          x: pico.horas.map((h) => h.hora_label),
          y: pico.horas.map((h) => h.kwh),
          marker: { color: pico.horas.map((h) => (h.hora < 6 ? '#d97706' : '#28775f')) },
          hovertemplate: '<b>%{x}</b><br>Consumo: %{y:.2f} kWh<extra></extra>',
          name: 'Energia horária (kWh)',
        },
      ]
    : [];

  // Gráfico 4: Mapa PCA dos perfis diários (só filtra e colore; os números vêm do Python)
  const leituras = data.pca_leitura ?? [];
  const leituraSel = leituras[pcSel];
  const corr = data.pca_correlacoes;
  const visiveis = data.pca.filter((r) => grupoMapa === 'todos' || r.grupo === grupoMapa);
  const grupos =
    corMapa === 'tipo'
      ? [
          { nome: 'Dia útil', cor: '#28775f', pontos: visiveis.filter((r) => r.grupo === 'dia_util') },
          { nome: 'Fim de semana', cor: '#d97706', pontos: visiveis.filter((r) => r.grupo === 'fim_de_semana') },
        ]
      : ESTACOES.map((e) => ({ nome: e, cor: CORES_ESTACAO[e], pontos: visiveis.filter((r) => r.estacao === e) }));
  const dadosMapa: Data[] = grupos
    .filter((g) => g.pontos.length > 0)
    .map((g) => ({
      type: 'scatter',
      mode: 'markers',
      name: g.nome,
      x: g.pontos.map((r) => r.pc1),
      y: g.pontos.map((r) => r.pc2),
      customdata: g.pontos.map((r) => [pt(r.data), r.grupo === 'fim_de_semana' ? 'fim de semana' : 'dia útil', r.estacao ?? '']),
      marker: { color: g.cor, size: 7, opacity: 0.75 },
      hovertemplate: '<b>%{customdata[0]}</b><br>%{customdata[1]} · %{customdata[2]}<br>PC1 = %{x:.3f} · PC2 = %{y:.3f}<extra></extra>',
    }));
  const dadosLoadings: Data[] = leituraSel
    ? [
        {
          type: 'bar',
          x: Array.from({ length: 24 }, (_, h) => `${String(h).padStart(2, '0')}h`),
          y: leituraSel.loadings,
          marker: { color: leituraSel.loadings.map((v) => (v >= 0 ? '#28775f' : '#d97706')) },
          hovertemplate: '<b>%{x}</b><br>Peso da hora: %{y:.3f}<extra></extra>',
          name: `Pesos das horas no ${leituraSel.pc}`,
        },
      ]
    : [];
  const pctTexto = (v: number | undefined) => `${fmt(v, 1)}%`;

  return (
    <>
      <div className="page-heading">
        <div>
          <p className="eyebrow">ETAPA 2 · ROTINAS E PADRÕES</p>
          <h2>Que hábitos aparecem no consumo?</h2>
        </div>
        <p className="page-note">A que horas, em que dias e em que meses a casa gasta mais? E que dias são diferentes dos outros?</p>
      </div>

      <section className="summary-strip" aria-label="Resumo entre fim de semana e dia útil">
        <div><span>FIM DE SEMANA</span><strong>{fmt(resumo?.fim_de_semana_kwh)} kWh/dia</strong></div>
        <div><span>DIA ÚTIL</span><strong>{fmt(resumo?.dia_util_kwh)} kWh/dia</strong></div>
        <div><span>DIFERENÇA</span><strong>+{fmt(resumo?.diferenca_pct)}%</strong></div>
      </section>

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">RITMOS DE CONSUMO</p>
            <h3>{tituloRitmo}</h3>
            <p className="chart-help"><strong>Como ler:</strong> {ajudaRitmo}</p>
            <p className="chart-meaning"><strong>O que isto mostra:</strong> {mostraRitmo}</p>
          </div>
          <label className="control">
            Escolher vista
            <select
              value={vistaRitmo}
              onChange={(e) => setVistaRitmo(e.target.value as 'horario_tipo' | 'semanal' | 'mensal')}
            >
              <option value="horario_tipo">Hora do dia: útil vs. fim de semana</option>
              <option value="semanal">Média por dia da semana</option>
              <option value="mensal">Evolução nos 18 meses</option>
            </select>
          </label>
        </div>
        <PlotlyChart
          dados={dadosRitmo}
          altura={340}
          layout={layoutRitmo}
          descricao={tituloRitmo}
        />
        {vistaRitmo === 'mensal' && homologo.length > 0 && (
          <details>
            <summary>Comparação dos 6 meses repetidos entre 2007 e 2008</summary>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Mês</th>
                    <th>2007 (kWh/dia)</th>
                    <th>2008 (kWh/dia)</th>
                    <th>Variação</th>
                  </tr>
                </thead>
                <tbody>
                  {homologo.map((h) => (
                    <tr key={h.mes_num}>
                      <td>{MESES_PT[h.mes_num]}</td>
                      <td>{fmt(h.kwh_ano_1, 2)}</td>
                      <td>{fmt(h.kwh_ano_2, 2)}</td>
                      <td>{h.variacao_pct != null ? `${h.variacao_pct >= 0 ? '+' : ''}${fmt(h.variacao_pct, 1)}%` : '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        )}
        <div className="limit-box">
          <strong>O que isto não permite concluir:</strong> {naoConcluiRitmo}
        </div>
      </section>

      {subGlobal.length > 0 && (
        <section className="panel">
          <div className="panel-head">
            <div>
              <p className="eyebrow">REPARTIÇÃO POR CIRCUITOS</p>
              <h3>Mais de metade da energia (52,2%) está fora das três submedições</h3>
              <p className="chart-help">
                <strong>Como ler:</strong> escolha entre «peso no total» (que fatia de toda a energia vai para cada parte da casa) e «mês a mês» (barras empilhadas; o fundo tem a cor da estação).
              </p>
              <p className="chart-meaning">
                <strong>O que isto mostra:</strong> o circuito de termoacumulador e ar condicionado (32,6%) varia fortemente entre inverno e verão; cozinha (6,8%) e lavandaria (8,5%) têm peso menor, mas quando caem a zero funcionam como pista forte de casa vazia.
              </p>
            </div>
            <label className="control">
              Ver composição
              <select value={vistaSub} onChange={(e) => setVistaSub(e.target.value as 'global' | 'mensal')}>
                <option value="mensal">Evolução mês a mês (kWh/dia)</option>
                <option value="global">Peso no total dos 18 meses (%)</option>
              </select>
            </label>
          </div>
          <PlotlyChart
            dados={dadosSub}
            altura={330}
            layout={
              vistaSub === 'global'
                ? {
                    xaxis: { title: { text: 'Percentagem da energia total (%)' }, rangemode: 'tozero' },
                    margin: { l: 210, r: 24, t: 20, b: 48 },
                  }
                : {
                    barmode: 'stack',
                    ...camadasMeses(subMensal.map((m) => mesResumoEstacao.get(m.mes))),
                    yaxis: { title: { text: 'Energia média por dia (kWh/dia)' }, rangemode: 'tozero' },
                    xaxis: { title: { text: 'Mês' }, tickangle: -30 },
                    hovermode: 'x unified',
                    legend: { orientation: 'h', y: 1.15 },
                    margin: { l: 58, r: 20, t: 36, b: 64 },
                  }
            }
            descricao="Repartição da energia pelas três submedições e parcela não submedida."
          />
          <div className="limit-box">
            <strong>O que isto não permite concluir:</strong> a parcela não submedida agrega todos os restantes circuitos da casa; os dados não discriminam que aparelhos específicos estiveram ligados.
          </div>
        </section>
      )}

      {outliers.length > 0 && (
        <section className="panel">
          <div className="panel-head">
            <div>
              <p className="eyebrow">DIAS ATÍPICOS · INVESTIGADOS, NUNCA APAGADOS</p>
              <h3>Todos os {outliers.length} dias de pico extremo ocorreram em meses frios (8 ao fim de semana)</h3>
              <p className="chart-help">
                <strong>Como ler:</strong> a tabela lista os dias muito acima do normal (regras estatísticas IQR e MAD) e um palpite de contexto para cada um. O gráfico mostra hora a hora o dia com mais consumo ({pt(pico?.resumo.data)}).
              </p>
              <p className="chart-meaning">
                <strong>O que isto mostra:</strong> em {pt(pico?.resumo.data)}, o consumo atingiu {fmt(pico?.resumo.kwh, 1)} kWh/dia (mais do dobro da mediana dos sábados: {fmt(pico?.resumo.mediana_mesmo_dia_semana, 1)} kWh), com forte atividade logo de madrugada (barras laranja: 00h–05h).
              </p>
            </div>
          </div>
          {pico && (
            <PlotlyChart
              dados={dadosPico}
              altura={270}
              layout={{
                yaxis: { title: { text: 'Energia horária (kWh/h)' }, rangemode: 'tozero' },
                xaxis: { title: { text: `Perfil hora a hora do dia de pico (${pt(pico.resumo.data)}) · laranja = madrugada` } },
                margin: { l: 58, r: 20, t: 18, b: 54 },
              }}
              descricao="Perfil horário do dia de maior consumo observado."
            />
          )}
          <details open>
            <summary>Ver todos os {outliers.length} dias extremos investigados</summary>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Data</th>
                    <th>Dia</th>
                    <th>Consumo (kWh/dia)</th>
                    <th>Noite 00h–06h (kWh)</th>
                    <th>Termoacumulador/AC (kWh)</th>
                    <th>Hipótese de investigação</th>
                  </tr>
                </thead>
                <tbody>
                  {outliers.map((o) => (
                    <tr key={o.data}>
                      <td>{pt(o.data)}</td>
                      <td style={{ textTransform: 'capitalize' }}>{o.dia_semana}</td>
                      <td><strong>{fmt(o.valor, 1)}</strong></td>
                      <td>{fmt(o.noite_kwh, 1)}</td>
                      <td>{fmt(o.aquecimento_kwh, 1)}</td>
                      <td style={{ whiteSpace: 'normal', minWidth: '260px' }}>{o.hipotese}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
          <div className="limit-box">
            <strong>O que isto não permite concluir:</strong> nenhum destes valores foi removido; as hipóteses descrevem associações observadas no calendário e nos circuitos, não confirmam o motivo real do pico.
          </div>
        </section>
      )}

      <section className="panel curious">
        <div className="panel-head">
          <div>
            <p className="eyebrow">MAPA DE «FORMAS DE DIA» · PCA (ANÁLISE DE COMPONENTES PRINCIPAIS)</p>
            <h3>Que tipos de dia existem? O PCA resume cada dia em dois números: PC1 e PC2</h3>
            <p className="chart-help">
              <strong>O que entra:</strong> cada dia vira uma lista de 24 números, um por hora, que dizem que fatia da energia desse dia foi gasta
              em cada hora. Assim comparamos a <em>forma</em> do dia (a que horas se gasta), não o total (quanto se gasta).
              O PCA procura as «balanças» entre horas que mais distinguem os dias uns dos outros.
            </p>
          </div>
        </div>

        {leituras.length > 0 && (
          <div className="pc-grid">
            {leituras.map((l) => (
              <article className="pc-card" key={l.pc}>
                <span className="etapa-num">{l.pc} · EXPLICA {pctTexto(l.variancia_pct)} DAS DIFERENÇAS</span>
                <p><b className="pc-alto">{l.pc} alto</b> = {l.alto}</p>
                <p><b className="pc-baixo">{l.pc} baixo</b> = {l.baixo}</p>
              </article>
            ))}
            <article className="pc-card">
              <span className="etapa-num">JUNTOS · {pctTexto(leituras.reduce((t, l) => t + l.variancia_pct, 0))}</span>
              <p>
                A «variância explicada» é a parte das diferenças entre dias que cada componente resume. Juntos, PC1 e PC2 resumem menos de metade:
                o mapa é um <b>resumo incompleto</b>, como uma fotografia de um só ângulo.
              </p>
            </article>
          </div>
        )}

        {leituraSel && (
          <>
            <div className="panel-head">
              <div>
                <h4 className="subhead">Que horas pesam em cada componente? (loadings)</h4>
                <p className="chart-help">
                  <strong>Como ler:</strong> barras verdes = horas que puxam o {leituraSel.pc} para cima; laranja = horas que o puxam para baixo.
                  O sinal + / − é arbitrário: o que importa é que horas ficam em lados opostos da balança.
                </p>
              </div>
              <label className="control">
                Componente
                <select value={pcSel} onChange={(e) => setPcSel(Number(e.target.value))}>
                  {leituras.map((l, i) => (
                    <option key={l.pc} value={i}>{l.pc} ({pctTexto(l.variancia_pct)})</option>
                  ))}
                </select>
              </label>
            </div>
            <PlotlyChart
              dados={dadosLoadings}
              altura={260}
              layout={{
                yaxis: { title: { text: 'Peso da hora (loading)' }, zeroline: true },
                xaxis: { title: { text: 'Hora do dia' }, tickangle: -45 },
                margin: { l: 64, r: 16, t: 16, b: 64 },
              }}
              descricao={`Loadings horários do ${leituraSel.pc}: ${leituraSel.alto}`}
            />
          </>
        )}

        <div className="panel-head">
          <div>
            <h4 className="subhead">O mapa dos dias (PC1 × PC2)</h4>
            <p className="chart-help">
              <strong>Como ler:</strong> cada ponto é um dia. Para a direita = PC1 mais alto; para cima = PC2 mais alto. Dias perto um do outro tiveram
              uma forma de consumo parecida. Mude a cor para comparar tipo de dia e estação.
            </p>
            <p className="chart-meaning"><strong>O que isto mostra:</strong> {data.pca_conclusao}</p>
          </div>
          <div className="controls">
            <label className="control">
              Cor dos pontos
              <select value={corMapa} onChange={(e) => setCorMapa(e.target.value as typeof corMapa)}>
                <option value="tipo">Dia útil vs. fim de semana</option>
                <option value="estacao">Estação do ano (calendário)</option>
              </select>
            </label>
            <label className="control">
              Mostrar
              <select value={grupoMapa} onChange={(e) => setGrupoMapa(e.target.value as typeof grupoMapa)}>
                <option value="todos">Todos os dias ({data.pca.length})</option>
                <option value="dia_util">Só dias úteis</option>
                <option value="fim_de_semana">Só fins de semana</option>
              </select>
            </label>
          </div>
        </div>
        <PlotlyChart
          dados={dadosMapa}
          altura={380}
          layout={{
            xaxis: { title: { text: data.pca_eixos.x, font: { size: 11 } }, zeroline: true },
            yaxis: { title: { text: data.pca_eixos.y, font: { size: 11 } }, zeroline: true },
            legend: { orientation: 'h', y: 1.12 },
          }}
          descricao="Mapa PCA dos perfis horários diários, colorido por tipo de dia ou por estação."
        />
        {corr && (
          <p className="chart-help">
            <strong>Números de apoio:</strong> correlação entre «é fim de semana» e PC1 = {fmt(corr.pc1_fim_semana, 2)}; e PC2 = {fmt(corr.pc2_fim_semana, 2)}.
            Valores negativos e moderados: ao fim de semana os pontos tendem a ir para a esquerda e para baixo, mas muitos misturam-se com dias úteis
            (separação parcial). Por estação, as cores misturam-se: a forma do dia muda pouco com a estação.
          </p>
        )}
        <div className="limit-box">
          <strong>O que não se lê no t-SNE (o outro mapa, feito no caderno 02):</strong>{' '}
          {data.tsne_nota ?? 'só se lê que dias ficam vizinhos; distâncias, tamanhos de grupos e eixos não têm significado.'}{' '}
          No PCA os eixos têm significado (os pesos acima); no t-SNE não.
        </div>
        <div className="limit-box">
          <strong>O que isto não permite concluir:</strong> o mapa associa formas de dia ao calendário; não permite concluir porque é que a casa
          gasta a essas horas, nem vale para outras casas.
        </div>
      </section>
    </>
  );
}
