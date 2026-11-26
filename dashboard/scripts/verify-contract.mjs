import { readFile, stat } from 'node:fs/promises';
import { resolve } from 'node:path';

const base = resolve('public/artifacts');
const contracts = {
  p1_qualidade: ['missing_por_dia', 'lacunas', 'kpis'],
  p2_perfis: ['perfil_diario', 'perfil_semanal', 'pca', 'variancia_explicada'],
  p3_previsao: ['mae_por_dobra', 'variaveis', 'delta_mae_submedicoes', 'previsto_vs_real', 'erro_por_periodo'],
  p4_fluxo: ['serie', 'adwin', 'grelha_alarmes', 'n_alarmes'],
  ausencias: ['episodios', 'recall_por_fracao'],
};
const exige = (condicao, mensagem) => { if (!condicao) throw new Error(mensagem); };

for (const [nome, campos] of Object.entries(contracts)) {
  const caminho = resolve(base, `${nome}.json`);
  const info = await stat(caminho);
  exige(info.size < 2_000_000, `${nome}.json excede 2 MB.`);
  const item = JSON.parse(await readFile(caminho, 'utf8'));
  exige(item.versao === 1 && /^[0-9a-f]{64}$/.test(item.config_hash), `${nome}: envelope inválido.`);
  exige(item.dados && campos.every((campo) => campo in item.dados), `${nome}: contrato incompleto.`);
  for (const campo of campos.filter((c) => c !== 'kpis')) {
    exige(Array.isArray(item.dados[campo]), `${nome}.${campo} tem de ser lista.`);
  }
}

const p1 = JSON.parse(await readFile(resolve(base, 'p1_qualidade.json'), 'utf8')).dados;
exige(['consumo_medio_diario', 'missing_pct', 'dias_sem_leituras'].every((k) => k in p1.kpis), 'P1: KPIs incompletos.');
const p3 = JSON.parse(await readFile(resolve(base, 'p3_previsao.json'), 'utf8')).dados;
exige(p3.previsto_vs_real.every((r) => ['data', 'real', 'previsto', 'baseline', 'dobra', 'modelo'].every((k) => k in r)), 'P3: detalhe OOS incompleto.');
const p4 = JSON.parse(await readFile(resolve(base, 'p4_fluxo.json'), 'utf8')).dados;
exige(p4.serie.some((r) => r.sinal === 'A') && p4.serie.some((r) => r.sinal === 'B') && p4.serie.some((r) => r.sinal === 'C'), 'P4: faltam sinais A/B/C.');
console.log('verify_dashboard: cinco contratos JSON válidos e abaixo de 2 MB.');

const proibidos = [
  'PCA', 'componente', 'PC1', 'PC2', 'MAE', 'RMSE', 'MASE', 'EWMA',
  'z-score', 'limiar z', 'ADWIN', 'recall', 'baseline', 'lag', 'dobra',
  'RFE', 'Lasso', 'escalão', 'missing', 't-SNE', 'ciclo anual estável',
];
const rigorProibidos = [/\bcausa\b/i, /\bprova\b/i, /\bprovam\b/i];

const paginas = [
  'src/app/layout.tsx',
  'src/app/page.tsx',
  'src/pages/dados-qualidade/page.tsx',
  'src/pages/rotinas-padroes/page.tsx',
  'src/pages/modelos-previsao/page.tsx',
  'src/pages/detecao-ausencias/page.tsx',
];

function extrairTextoVisivel(fonte) {
  const idx = fonte.lastIndexOf('return (');
  let jsx = idx >= 0 ? fonte.slice(idx) : fonte;
  let anterior;
  do { anterior = jsx; jsx = jsx.replace(/\{[^{}]*\}/g, ' '); } while (jsx !== anterior);
  jsx = jsx.replace(/<[^>]+>/g, ' ');
  return jsx;
}

// Exceção deliberada: na página de padrões, os termos do PCA aparecem sempre com explicação
// em linguagem simples (pedido do grupo: leitura didática de PC1/PC2 e nota sobre o t-SNE).
const permitidosPorPagina = {
  'src/pages/rotinas-padroes/page.tsx': ['PCA', 'componente', 'PC1', 'PC2', 't-SNE'],
};

for (const pagina of paginas) {
  const texto = extrairTextoVisivel(await readFile(resolve(pagina), 'utf8'));
  const baixo = texto.toLocaleLowerCase();
  const permitidos = permitidosPorPagina[pagina] ?? [];
  for (const termo of proibidos.filter((t) => !permitidos.includes(t))) {
    exige(!baixo.includes(termo.toLocaleLowerCase()), `${pagina}: termo proibido no texto visível: ${termo}`);
  }
  for (const padrao of rigorProibidos) {
    exige(!padrao.test(texto), `${pagina}: linguagem rigorosa violada (${padrao})`);
  }
}
console.log('verify_dashboard: texto visível sem jargão nem linguagem proibida.');
