import { useState } from 'react';
import PlotlyChart from '../../components/PlotlyChart';
import type { AusenciasData, FaixaEstacao, FluxoData } from '../../types';
import type { Data } from 'plotly.js';
import { useDados } from '../../app/layout';
import { camadasEstacoes } from '../../lib/estacoes';

const pt = (iso: string) => iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4);
const fmt = (v: number | null | undefined, casas = 1) =>
  Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: casas });
const pct = (v: number | null | undefined) =>
  Number(v ?? 0).toLocaleString('pt-PT', { style: 'percent', maximumFractionDigits: 1 });

export default function DetecaoAusenciasPage() {
  const { dados } = useDados();
  if (!dados) return null;
  return <Conteudo data={dados.p4_fluxo} ausencias={dados.ausencias} faixas={dados.p1_qualidade.contexto_temporal?.faixas_estacoes} />;
}

function Conteudo({ data, ausencias, faixas }: { data: FluxoData; ausencias: AusenciasData; faixas?: FaixaEstacao[] }) {
  const opcoes = data.sensibilidades ?? [];
  const selecionado = data.grelha_alarmes.find((x) => x.selecionado);
  const recomendada =
    opcoes.find(
      (r) => r.janela === selecionado?.janela && r.limiar === selecionado?.limiar
    ) ?? opcoes[0];

  const [indice, setIndice] = useState<number>(
    Math.max(0, opcoes.findIndex((r) => r.id === recomendada?.id))
  );
  const [sinalSel, setSinalSel] = useState<'A' | 'B' | 'C'>('A');

  const atual = opcoes[indice] ?? recomendada;
  const limiar = atual?.limiar ?? 1.25;
  const serieSinal = data.serie.filter((r) => r.sinal === sinalSel && r.z !== null);
  const mudancasSinal = data.adwin.filter((a) => a.sinal === sinalSel);
  const datasSerie = serieSinal.map((r) => r.t.slice(0, 10));
  const valoresZ = serieSinal.map((r) => Math.abs(r.z ?? 0));
  const mapaZ = new Map(serieSinal.map((r) => [r.t.slice(0, 10), Math.abs(r.z ?? 0)]));

  const infoSinal = data.resumo_sinais?.find((s) => s.sinal === sinalSel);

  const grafico: Data[] = [
    {
      type: 'scatter',
      mode: 'lines',
      name: 'Distância ao esperado (em valor absoluto)',
      x: datasSerie,
      y: valoresZ,
      customdata: serieSinal.map((r) => [r.valor, r.z]),
      line: { color: '#28775f', width: 1.6 },
      hovertemplate:
        '<b>%{x|%d/%m/%Y}</b><br>Distância ao esperado: %{y:.2f} unidades' +
        '<br>Valor medido: %{customdata[0]:.1f} kWh/dia<extra></extra>',
    },
    {
      type: 'scatter',
      mode: 'lines',
      name: `Limiar selecionado (${fmt(limiar, 2)})`,
      x: datasSerie.length ? [datasSerie[0], datasSerie[datasSerie.length - 1]] : [],
      y: datasSerie.length ? [limiar, limiar] : [],
      line: { color: '#dc2626', width: 2, dash: 'dash' },
      hoverinfo: 'skip',
    },
  ];

  if (mudancasSinal.length > 0) {
    grafico.push({
      type: 'scatter',
      mode: 'markers',
      name: 'Mudança de regime assinalada',
      x: mudancasSinal.map((m) => m.t.slice(0, 10)),
      y: mudancasSinal.map((m) => mapaZ.get(m.t.slice(0, 10)) ?? limiar),
      marker: { color: '#d97706', size: 10, symbol: 'diamond' },
      hovertemplate: '<b>Mudança de regime</b><br>Data: %{x|%d/%m/%Y}<extra></extra>',
    });
  }

  const alarmes = atual?.alarmes ?? data.alarmes_observados ?? [];
  const pistas = ausencias.pistas_baixo_consumo ?? [];

  return (
    <>
      <div className="page-heading">
        <div>
          <p className="eyebrow">ETAPA 4 · OPERADOR · DETEÇÃO DE AUSÊNCIAS</p>
          <h2>A casa parece vazia? Ou aconteceu algo estranho?</h2>
        </div>
        <p className="page-note">Um alarme toca quando um dia se afasta muito do esperado. Aqui vemos quais valem a pena investigar e quantos alarmes falsos aparecem.</p>
      </div>

      <aside className="limits-banner">
        <strong>Limites obrigatórios de interpretação</strong>
        <span>
          As ausências reais não estão etiquetadas neste registo. O desempenho é estimado com ausências sintéticas,
          o calendário escolar serve apenas como proxy e um alarme real é uma pista para inspeção, nunca uma certeza.
        </span>
      </aside>

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">TRIAGEM IMEDIATA</p>
            <h3>O que aconteceu nos cinco maiores alarmes observados?</h3>
            <p className="chart-help">
              <strong>Como ler:</strong> «investigar» = consumo estranho sem explicação no calendário nem falha do contador; «ignorar» = coincide com uma falha do contador ou com feriado/férias.
            </p>
            <p className="chart-meaning">
              <strong>O que isto mostra:</strong> o maior desvio (01/05/2007) surge logo após a falha longa de abril; três alarmes coincidem com férias/feriados e um (25/09/2007) corresponde a pico real medido.
            </p>
          </div>
        </div>
        <div className="alarm-list">
          {alarmes.map((r, i) => (
            <article className="alarm-card" key={`${r.data}-${i}`}>
              <strong>{pt(r.data)}</strong>
              <span>
                {r.classificacao === 'real' ? 'Alarme real' : 'Falso alarme'} ·{' '}
                {r.explicacao_simples ?? r.explicacao}
              </span>
              <b className={r.classificacao === 'real' ? 'verdict-yes' : 'verdict-no'}>
                {r.acao}
              </b>
              <small>
                Distância ao esperado: {fmt(r.distancia_esperado, 2)} unidades (limiar: {fmt(r.limiar, 2)})
              </small>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">SENSIBILIDADE E SINAIS EM FLUXO</p>
            <h3>Quantos alarmes o operador aceita rever por mês?</h3>
            <p className="chart-help">
              <strong>Como ler:</strong> a linha verde diz quão longe cada dia ficou do esperado. Quando passa a linha vermelha tracejada, toca um alarme. Mexa no controlo: para a esquerda há menos alarmes (mas escapam mais casos); para a direita há mais alarmes (e mais falsos). Os losangos laranja marcam mudanças de rotina. O fundo colorido é a estação: uma mudança que só acompanha a estação não é, por si, uma mudança de rotina.
            </p>
            <p className="chart-meaning">
              <strong>O que isto mostra:</strong> {atual?.frase}{' '}
              {infoSinal ? `Sinal ativo: ${infoSinal.nome} (${infoSinal.n_mudancas} mudanças assinaladas).` : ''}
            </p>
          </div>
          <label className="control">
            Sinal monitorizado
            <select value={sinalSel} onChange={(e) => setSinalSel(e.target.value as 'A' | 'B' | 'C')}>
              <option value="A">Consumo diário bruto</option>
              <option value="B">Desvio ao dia típico da semana</option>
              <option value="C">Variação face a há 7 dias</option>
            </select>
          </label>
        </div>

        <label className="sensitivity">
          Ajustar sensibilidade (combinações pré-calculadas em Python)
          <input
            type="range"
            min="0"
            max={Math.max(0, opcoes.length - 1)}
            step="1"
            value={indice}
            onChange={(e) => setIndice(Number(e.target.value))}
          />
          <span>
            menos alarmes{' '}
            <b>{fmt(atual?.alarmes_mes ?? 0, 1)} alarmes/mês</b>{' '}
            mais alarmes
          </span>
        </label>

        <div className="sensitivity-kpis">
          <strong>{fmt(atual?.fa ?? 0, 1)} falsos alarmes/mês</strong>
          <strong>{pct(atual?.recall)} das anomalias de teste encontradas</strong>
          <strong>Janela: {atual?.janela ?? '—'} dias · Limiar: {fmt(atual?.limiar ?? 0, 2)}</strong>
        </div>

        <PlotlyChart
          dados={grafico}
          altura={330}
          layout={{
            ...camadasEstacoes(faixas),
            yaxis: { title: { text: 'Distância ao esperado (unidades)' }, rangemode: 'tozero' },
            xaxis: { title: { text: 'Data (fundo colorido = estação do ano)' }, type: 'date', tickformat: '%b %Y' },
            legend: { orientation: 'h', y: 1.15 },
          }}
          descricao="Distância ao esperado ao longo dos dias com o limiar de sensibilidade escolhido."
        />

        <div className="limit-box">
          <strong>O que isto não permite concluir:</strong> a taxa de deteção foi medida nas mesmas 70 anomalias injetadas usadas para escolher a combinação entre 330 candidatas, pelo que é otimista. Cerca de 6,2 falsos alarmes por mês representam um custo operacional real que precisa de ponderação.
        </div>
      </section>

      <section className="panel">
        <div className="panel-head">
          <div>
            <p className="eyebrow">PERGUNTA LIVRE · DETEÇÃO DE AUSÊNCIAS</p>
            <h3>Episódios detetados e pistas de baixo consumo</h3>
            <p className="chart-help">
              <strong>Como ler:</strong> a primeira tabela mostra os períodos em que, durante 3 ou mais dias seguidos, a casa gastou muito menos do que o normal (regra do detetor). A segunda mostra todos os blocos de dias com consumo muito baixo (menos de 12 kWh/dia).
            </p>
            <p className="chart-meaning">
              <strong>O que isto mostra:</strong> o detetor sinaliza 24/02/2007 a 03/03/2007 (8 dias a 35% do consumo normal, cozinha a 0 kWh, durante férias escolares). Curiosamente, um ano depois (25 a 28/02/2008, também férias escolares e cozinha a 0 kWh) surge outro bloco idêntico que fica fora devido à tolerância de dias de transição.
            </p>
          </div>
        </div>

        <h4 className="subhead">Episódios sinalizados pelo detetor configurado ({ausencias.episodios.length})</h4>
        <div className="table-wrap" style={{ marginBottom: '20px' }}>
          <table>
            <thead>
              <tr>
                <th>Início</th>
                <th>Fim</th>
                <th>Duração</th>
                <th>Fração do consumo normal</th>
                <th>Calendário escolar (proxy)</th>
              </tr>
            </thead>
            <tbody>
              {ausencias.episodios.map((r, i) => (
                <tr key={`${r.inicio}-${i}`} className="selected-row">
                  <td>{pt(r.inicio)}</td>
                  <td>{pt(r.fim)}</td>
                  <td>{r.n_dias ?? r.kwh_dia.length} dias</td>
                  <td>{fmt(r.fracao_normal * 100, 0)}% do normal</td>
                  <td>{r.em_ferias ? 'coincide com férias escolares' : 'fora de férias'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {pistas.length > 0 && (
          <details open>
            <summary>Pistas exploratórias de consumo muito baixo (&lt; 12 kWh/dia · {pistas.length} blocos)</summary>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Período</th>
                    <th>Dias</th>
                    <th>Média (kWh/dia)</th>
                    <th>Cozinha a 0 kWh?</th>
                    <th>Férias escolares (proxy)</th>
                    <th>Leitura prudente</th>
                  </tr>
                </thead>
                <tbody>
                  {pistas.map((p, i) => (
                    <tr key={`${p.inicio}-${i}`}>
                      <td>{pt(p.inicio)} – {pt(p.fim)}</td>
                      <td>{p.n_dias}</td>
                      <td>{fmt(p.media_kwh, 1)}</td>
                      <td>{p.cozinha_zero ? 'Sim (0,0 kWh)' : 'Não'}</td>
                      <td>{p.em_ferias ? 'Sim' : 'Não'}</td>
                      <td style={{ whiteSpace: 'normal', minWidth: '240px' }}>{p.nota}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        )}

        <div className="limit-box">
          <strong>Estado da avaliação final:</strong> a avaliação final das hipóteses H1–H3 continua pendente de congelamento e execução autorizada única (RUN_FINAL desativado). Os ensaios atuais são exploratórios e estimados com ausências sintéticas.
        </div>
      </section>
    </>
  );
}
