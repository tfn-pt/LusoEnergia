import { useEffect, useState } from 'react';
import { Link, Outlet, useOutletContext } from 'react-router-dom';
import Nav from '../components/Nav';
import { carregarDados } from '../lib/carregarDados';
import type { DadosDashboard } from '../types';

export interface LayoutContext {
  dados: DadosDashboard | null;
  erro: string;
}

export function useDados(): LayoutContext {
  return useOutletContext<LayoutContext>();
}

export default function Layout() {
  const [dados, setDados] = useState<DadosDashboard | null>(null);
  const [erro, setErro] = useState('');

  useEffect(() => {
    carregarDados()
      .then(setDados)
      .catch((falha: unknown) =>
        setErro(falha instanceof Error ? falha.message : String(falha))
      );
  }, []);

  return (
    <>
      <a className="skip-link" href="#conteudo">Saltar para o conteúdo</a>
      <header className="topbar">
        <div className="topbar-inner">
          <Link className="brand" to="/">
            <span className="brand-mark" aria-hidden="true">L</span>
            <span>
              LusoEnergia
              <small>consumo doméstico · leitura de dados</small>
            </span>
          </Link>
        </div>
      </header>

      <div className="shell">
        <Nav />
        <main id="conteudo" className="page-shell">
          {erro && (
            <div className="notice error" role="alert">
              {erro}. Confirma que os artefactos foram gerados.
            </div>
          )}
          {!dados && !erro && (
            <div className="notice" role="status" aria-live="polite">
              A carregar artefactos…
            </div>
          )}
          {dados && <Outlet context={{ dados, erro } satisfies LayoutContext} />}
        </main>

        <footer className="footer">
          <span>LUSOENERGIA <b>·</b> PROJETO EXPLORATÓRIO</span>
          <span>Uma habitação · resultados estimados com ausências sintéticas quando indicado</span>
        </footer>
      </div>
    </>
  );
}