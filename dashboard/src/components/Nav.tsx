import { NavLink } from 'react-router-dom';

interface NavItem {
  to: string;
  num: string;
  nome: string;
  apoio: string;
}

const ITENS: NavItem[] = [
  { to: '/', num: '00', nome: 'Visão geral', apoio: '' },
  { to: '/dados-qualidade', num: '01', nome: 'Dados e Qualidade', apoio: 'confirmar a qualidade' },
  { to: '/rotinas-padroes', num: '02', nome: 'Rotinas e Padrões', apoio: 'planear compras de energia' },
  { to: '/modelos-previsao', num: '03', nome: 'Modelos de Previsão', apoio: 'antecipar o consumo' },
  { to: '/detecao-ausencias', num: '04', nome: 'Deteção de Ausências', apoio: 'alarmes e limiar' },
];

export default function Nav() {
  return (
    <nav className="tabs" aria-label="Etapas da análise">
      {ITENS.map((it) => (
        <NavLink
          key={it.to}
          to={it.to}
          end={it.to === '/'}
          className={({ isActive }) => (isActive ? 'tab active' : 'tab')}
        >
          <span className="tab-num">{it.num}</span>
          <span>
            <strong>{it.nome}</strong>
            {it.apoio && <small>{it.apoio}</small>}
          </span>
        </NavLink>
      ))}
    </nav>
  );
}