import { useEffect, useState } from 'react';
import Pagina1 from './pages/Pagina1.jsx';
import Pagina2 from './pages/Pagina2.jsx';
import Pagina3 from './pages/Pagina3.jsx';
import Pagina4 from './pages/Pagina4.jsx';

const paginas = [
  ['1. Dados e Qualidade', 'Fiabilidade das medições e falhas'],
  ['2. Rotinas e Padrões', 'Ciclos diários e semanais'],
  ['3. Modelos de Previsão', 'Esperado vs. observado'],
  ['4. Deteção de Ausências', 'A pergunta livre e os fluxos'],
];
const artefactos = ['p1_qualidade', 'p2_perfis', 'p3_previsao', 'p4_fluxo', 'ausencias'];

export default function App() {
  const [dados, setDados] = useState(null);
  const [erro, setErro] = useState('');
  const [pagina, setPagina] = useState(3);

  useEffect(() => {
    Promise.all(artefactos.map(async (nome) => {
      const resposta = await fetch(`${import.meta.env.BASE_URL}artifacts/${nome}.json`);
      if (!resposta.ok) throw new Error(`Não foi possível carregar ${nome}.json`);
      return [nome, (await resposta.json()).dados];
    })).then((pares) => setDados(Object.fromEntries(pares))).catch((falha) => setErro(falha.message));
  }, []);

  const paginasUI = dados ? [
    <Pagina1 key="p1" data={dados.p1_qualidade} />,
    <Pagina2 key="p2" data={dados.p2_perfis} />,
    <Pagina3 key="p3" data={dados.p3_previsao} />,
    <Pagina4 key="p4" data={dados.p4_fluxo} ausencias={dados.ausencias} />,
  ] : null;

  return <main id="inicio" className="shell wrap">
    <a className="skip-link" href="#conteudo">Saltar para o conteúdo</a>
    <header className="topbar">
      <a className="brand" href="#inicio"><span className="brand-mark" aria-hidden="true">L</span><span translate="no">LusoEnergia<small>consumo doméstico · leitura de dados</small></span></a>
      <div className="window-tag"><span className="live-dot" aria-hidden="true" /> Janela observada <b>Fev 2007 — Jul 2008</b></div>
    </header>
    <section className="intro hero" aria-labelledby="hero-title">
      <div><p className="eyebrow">PERGUNTA LIVRE · UMA HABITAÇÃO</p><h1 id="hero-title">É possível detetar <em>ausências</em> pelo consumo elétrico?</h1><p className="lede">Este painel acompanha a investigação: primeiro avaliamos os dados, depois descrevemos rotinas, estimamos o comportamento esperado e finalmente procuramos episódios compatíveis com ausência.</p><button className="hero-action" type="button" onClick={() => { setPagina(3); document.getElementById('conteudo')?.scrollIntoView({ behavior: 'smooth' }); }}>Explorar deteção de ausências <span aria-hidden="true">↓</span></button></div>
      <div className="intro-index"><span>INVESTIGAÇÃO</span><strong>01—04</strong><span>DO REGISTO À HIPÓTESE</span></div>
    </section>
    <nav className="tabs" aria-label="Etapas da análise">{paginas.map(([nome, apoio], i) => <button key={nome} aria-current={pagina === i ? 'page' : undefined} className={pagina === i ? 'tab active' : 'tab'} onClick={() => setPagina(i)}><span className="tab-num">0{i + 1}</span><span><strong>{nome}</strong><small>{apoio}</small></span></button>)}</nav>
    {erro && <div className="notice error" role="alert">{erro}. Confirma que os artefactos foram gerados.</div>}
    {!dados && !erro && <div className="notice" role="status" aria-live="polite">A carregar artefactos…</div>}
    {paginasUI && <section id="conteudo" className="page-shell" aria-live="polite">{paginasUI[pagina]}</section>}
    <footer className="footer"><span>LUSOENERGIA <b>·</b> PROJETO EXPLORATÓRIO</span><span>Uma habitação · resultados estimados com ausências sintéticas quando indicado</span></footer>
  </main>;
}
