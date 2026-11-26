import type { DadosDashboard } from '../types';

const ARTEFACTOS = ['p1_qualidade', 'p2_perfis', 'p3_previsao', 'p4_fluxo', 'ausencias'] as const;
export type ArtefactoNome = (typeof ARTEFACTOS)[number];

export async function carregarDados(): Promise<DadosDashboard> {
  const pares = await Promise.all(
    ARTEFACTOS.map(async (nome) => {
      const resposta = await fetch(`${import.meta.env.BASE_URL}artifacts/${nome}.json`);
      if (!resposta.ok) throw new Error(`Não foi possível carregar ${nome}.json`);
      const json = (await resposta.json()) as { dados: unknown };
      return [nome, json.dados] as [ArtefactoNome, unknown];
    })
  );
  return Object.fromEntries(pares) as unknown as DadosDashboard;
}