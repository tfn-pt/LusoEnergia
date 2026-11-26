import type { Layout } from 'plotly.js';
import type { Estacao, FaixaEstacao } from '../types';

// Cores iguais às de src/lusoenergia/patterns.py (CORES_ESTACAO). Só desenho, sem cálculos.
export const CORES_ESTACAO: Record<Estacao, string> = {
  inverno: '#3b6ea5',
  primavera: '#5b9a4b',
  'verão': '#d9a21b',
  outono: '#b5622e',
};

const comAlfa = (hex: string, alfa: number) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alfa})`;
};

/** Ecrã estreito (telemóvel): aí os rótulos das estações sobrepõem-se e ficam só as cores. */
export const ecraEstreito = () =>
  typeof window !== 'undefined' && window.matchMedia('(max-width: 600px)').matches;

/** Faixas de fundo por estação para um eixo x de datas (desenhadas por baixo dos dados). */
export function camadasEstacoes(
  faixas: FaixaEstacao[] | undefined,
  rotular = true
): Pick<Layout, 'shapes' | 'annotations'> {
  const lista = faixas ?? [];
  return {
    shapes: lista.map((f) => ({
      type: 'rect', xref: 'x', yref: 'paper', x0: f.inicio, x1: f.fim, y0: 0, y1: 1,
      fillcolor: comAlfa(f.cor, 0.1), line: { width: 0 }, layer: 'below',
    })),
    annotations: rotular && !ecraEstreito()
      ? lista.filter((f) => (f.n_dias ?? 90) >= 45).map((f) => ({
          xref: 'x', yref: 'paper', x: f.inicio, y: 1, xanchor: 'left', yanchor: 'bottom',
          text: f.rotulo, showarrow: false, font: { size: 10, color: f.cor },
        }))
      : [],
  } as Pick<Layout, 'shapes' | 'annotations'>;
}

/** Faixas de fundo para um eixo x de categorias (uma categoria por mês). */
export function camadasMeses(estacoes: (Estacao | undefined)[]): Pick<Layout, 'shapes'> {
  return {
    shapes: estacoes.map((e, i) => ({
      type: 'rect', xref: 'x', yref: 'paper', x0: i - 0.5, x1: i + 0.5, y0: 0, y1: 1,
      fillcolor: comAlfa(CORES_ESTACAO[e ?? 'inverno'], e ? 0.1 : 0), line: { width: 0 }, layer: 'below',
    })),
  } as Pick<Layout, 'shapes'>;
}
