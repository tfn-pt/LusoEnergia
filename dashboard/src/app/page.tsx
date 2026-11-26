import { Link } from 'react-router-dom';
import { useDados } from './layout';

const fmt = (v: number | null | undefined, casas = 1) =>
  Number(v ?? 0).toLocaleString('pt-PT', { maximumFractionDigits: casas });

const pt = (iso: string | null | undefined) =>
  iso ? iso.slice(8, 10) + '/' + iso.slice(5, 7) + '/' + iso.slice(0, 4) : '—';

export default function HomePage() {
  const { dados } = useDados();
  if (!dados) return null;

  const { p1_qualidade, p2_perfis, p3_previsao, p4_fluxo, ausencias } = dados;

  const consumo = p1_qualidade.kpis.consumo_medio_diario;
  const leiturasFalta = p1_qualidade.kpis.missing_pct;
  const erroMedio = p3_previsao.resumo_veredicto?.erro_kwh ?? 0;
  const melhoriaPct = p3_previsao.resumo_veredicto?.melhoria_pct ?? 0;

  const selecionado = p4_fluxo.grelha_alarmes.find((x) => x.selecionado);
  const recomendada =
    p4_fluxo.sensibilidades.find(
      (r) => r.janela === selecionado?.janela && r.limiar === selecionado?.limiar
    ) ?? p4_fluxo.sensibilidades[0];
  const alarmesMes = recomendada?.alarmes_mes ?? 0;

  const restoSub = p2_perfis.submedicoes?.global.find((s) => s.id === 'resto');
  const aquecSub = p2_perfis.submedicoes?.global.find((s) => s.id === 'aquecimento');
  const nOutliers = p2_perfis.outliers_investigados?.length ?? 0;
  const pico = p2_perfis.pico_diario?.resumo;
  const episodios = ausencias.episodios;

  return (
    <>
      <section className="hero">
        <p className="eyebrow">PAINEL EXPLORATÓRIO · UMA HABITAÇÃO</p>
        <h1>É possível detetar <em>ausências</em> pelo consumo elétrico?</h1>
        <p className="lede">
          Uma casa, 18 meses (fevereiro de 2007 a julho de 2008), uma leitura do contador a cada minuto.
          Em quatro passos: ver se os dados são de confiança, descobrir os hábitos da casa, prever o dia seguinte
          e procurar dias em que a casa parece vazia.
        </p>
        <div className="hero-actions">
          <Link className="btn btn-primary" to="/detecao-ausencias">Explorar deteção de ausências →</Link>
          <Link className="btn" to="/rotinas-padroes">Ver padrões escondidos</Link>
          <Link className="btn" to="/dados-qualidade">Começar pela qualidade</Link>
        </div>
      </section>

      <section className="section" aria-labelledby="kpis-title">
        <div className="section-head">
          <h2 id="kpis-title">Os quatro números principais</h2>
          <p>Todos os números foram calculados em Python antes de abrir esta página; aqui só se mostram.</p>
        </div>
        <div className="kpi-grid">
          <article className="kpi">
            <span>CONSUMO MÉDIO DIÁRIO</span>
            <strong>{fmt(consumo, 2)} <small>kWh/dia</small></strong>
            <i>média nos dias com cobertura igual ou superior a 80%</i>
          </article>
          <article className="kpi">
            <span>LEITURAS EM FALTA</span>
            <strong>{fmt(leiturasFalta, 2)}<small>%</small></strong>
            <i>concentradas na falha longa de fim de abril de 2007</i>
          </article>
          <article className="kpi">
            <span>ERRO MÉDIO DA PREVISÃO</span>
            <strong>{fmt(erroMedio, 2)} <small>kWh/dia</small></strong>
            <i>melhora {fmt(melhoriaPct, 1)}% face ao mesmo dia da semana passada</i>
          </article>
          <article className="kpi">
            <span>ALARMES POR MÊS</span>
            <strong>{fmt(alarmesMes, 1)}</strong>
            <i>na configuração recomendada para inspeção</i>
          </article>
        </div>
      </section>

      <section className="section" aria-labelledby="descobertas-title">
        <div className="section-head">
          <h2 id="descobertas-title">Quatro padrões escondidos que saltam à vista</h2>
          <p>O que os dados mostram, dito de forma simples. São associações: não permitem concluir porquê.</p>
        </div>
        <div className="insight-grid">
          <article className="insight-card">
            <span className="etapa-num">PADRÃO 01 · ROTINA SEMANAL</span>
            <h3>Fim de semana consome +{fmt(p2_perfis.resumo_fim_semana?.diferenca_pct, 1)}% e muda o horário</h3>
            <p>
              Nos dias úteis a casa acorda cedo (pico às 07h). Ao fim de semana o consumo matinal desce para menos de metade,
              mas dispara à tarde (+82% às 14h) e na madrugada de domingo.
            </p>
          </article>
          <article className="insight-card">
            <span className="etapa-num">PADRÃO 02 · ONDE ESTÁ A ENERGIA</span>
            <h3>{fmt(restoSub?.pct ?? 52.2, 1)}% da energia não está nas três submedições</h3>
            <p>
              Mais de metade da fatura corresponde a iluminação, tomadas e equipamentos não submedidos.
              Entre os circuitos medidos, termoacumulador e ar condicionado representam {fmt(aquecSub?.pct ?? 32.6, 1)}%.
            </p>
          </article>
          <article className="insight-card">
            <span className="etapa-num">PADRÃO 03 · EXTREMOS INVESTIGADOS</span>
            <h3>{nOutliers} dias extremos — todos no inverno e nunca apagados</h3>
            <p>
              O pico máximo ocorreu em {pt(pico?.data)} ({fmt(pico?.kwh ?? 67.2, 1)} kWh/dia), com consumo noturno muito acima do habitual.
              Todos os dias atípicos mantêm-se visíveis com hipóteses de contexto.
            </p>
          </article>
          <article className="insight-card">
            <span className="etapa-num">PADRÃO 04 · LIMITES SAZONAIS</span>
            <h3>O mesmo mês variou até 25% entre 2007 e 2008</h3>
            <p>
              Meses frios consomem mais do que o verão, mas a diferença entre anos no mesmo mês mostra
              que 18 meses não permitem concluir um comportamento anual fixo.
            </p>
          </article>
        </div>
      </section>

      <section className="section" aria-labelledby="etapas-title">
        <div className="section-head">
          <h2 id="etapas-title">Explorar pelas quatro etapas</h2>
          <p>Cada vista inclui gráficos interativos, filtros úteis, leitura guiada e limites explícitos.</p>
        </div>
        <div className="etapas-grid">
          <Link className="etapa-card" to="/dados-qualidade">
            <span className="etapa-num">01 · DADOS E QUALIDADE</span>
            <h3>Podemos confiar no registo?</h3>
            <p>Calendário com um quadrado por dia, falhas ao longo das estações e o que fazemos a cada falha.</p>
            <span className="etapa-link">Abrir etapa →</span>
          </Link>
          <Link className="etapa-card" to="/rotinas-padroes">
            <span className="etapa-num">02 · ROTINAS E PADRÕES</span>
            <h3>Que ritmos e extremos aparecem?</h3>
            <p>Dia útil vs. fim de semana, meses e estações, partes da casa, dias estranhos e o mapa de «formas de dia».</p>
            <span className="etapa-link">Abrir etapa →</span>
          </Link>
          <Link className="etapa-card" to="/modelos-previsao">
            <span className="etapa-num">03 · MODELOS DE PREVISÃO</span>
            <h3>O que seria esperado amanhã?</h3>
            <p>Previsão a 1 dia comparada com o mesmo dia da semana passada, por período de teste.</p>
            <span className="etapa-link">Abrir etapa →</span>
          </Link>
          <Link className="etapa-card" to="/detecao-ausencias">
            <span className="etapa-num">04 · OPERADOR · AUSÊNCIAS</span>
            <h3>O consumo é compatível com ausência?</h3>
            <p>Cinco alarmes priorizados, sensibilidade interativa e pistas de baixo consumo.</p>
            <span className="etapa-link">Abrir etapa →</span>
          </Link>
        </div>
      </section>

      <section className="section" aria-labelledby="episodios-title">
        <div className="section-head">
          <h2 id="episodios-title">Episódios compatíveis com ausência detetados</h2>
          <p>
            Pistas sinalizadas pelo detetor configurado. A associação a férias usa o calendário escolar como proxy.
          </p>
        </div>
        <div className="panel">
          {episodios.length === 0 ? (
            <p className="empty">Sem episódios detetados na janela.</p>
          ) : (
            <div className="table-wrap">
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
                  {episodios.map((r, i) => (
                    <tr key={`${r.inicio}-${i}`}>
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
          )}
          <div className="limit-box">
            <strong>O que este painel não permite concluir:</strong> estes dados pertencem a uma única habitação e não
            têm etiquetas reais de ausência. Os testes de desempenho são estimados com ausências sintéticas, o calendário
            funciona apenas como proxy e os resultados não permitem concluir generalização para outras casas.
          </div>
        </div>
      </section>
    </>
  );
}
