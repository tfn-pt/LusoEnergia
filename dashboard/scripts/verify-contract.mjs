import { readFile, stat } from 'node:fs/promises';
import { resolve } from 'node:path';

const base = resolve('public/artifacts');
const contracts = {
  p1_qualidade: ['missing_por_dia', 'lacunas', 'kpis'],
  p2_perfis: ['perfil_diario', 'perfil_semanal', 'pca', 'variancia_explicada'],
  p3_previsao: ['mae_por_dobra', 'variaveis', 'delta_mae_submedicoes', 'previsto_vs_real', 'erro_por_periodo'],
  p4_fluxo: ['serie', 'adwin', 'grelha_alarmes', 'n_alarmes'],
  p5_stream: ['horas', 'dias', 'eventos', 'marcadores'],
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
const proibidos = ['PCA', 'componente', 'PC1', 'PC2', 'MAE', 'RMSE', 'MASE', 'EWMA', 'z-score', 'limiar z', 'ADWIN', 'recall', 'baseline', 'lag', 'dobra', 'RFE', 'Lasso', 'escalão', 'missing', 't-SNE'];
const paginas = ['src/App.jsx', 'src/pages/Pagina1.jsx', 'src/pages/Pagina2.jsx', 'src/pages/Pagina3.jsx', 'src/pages/Pagina4.jsx', 'src/pages/Pagina5.jsx'];
for (const pagina of paginas) {
  let texto = await readFile(resolve(pagina), 'utf8');
  let anterior;
  do { anterior = texto; texto = texto.replace(/\{[^{}]*\}/g, ''); } while (texto !== anterior);
  texto = texto.replace(/<[^>]+>/g, ' ');
  for (const termo of proibidos) exige(!texto.toLocaleLowerCase().includes(termo.toLocaleLowerCase()), `${pagina}: termo proibido no texto visível: ${termo}`);
}
console.log('verify_dashboard: texto visível sem jargão proibido.');
