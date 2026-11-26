// Tipos dos JSON pré-calculados em public/artifacts/.

export interface Envelope<T> {
  versao: 1;
  config_hash: string;
  dados: T;
}

/* ---------- P1 · Qualidade ---------- */
export interface KpisQualidade {
  consumo_medio_diario: number;
  missing_pct: number;
  dias_sem_leituras: number;
  dia_sem_leituras: string | null;
  maior_lacuna_min: number;
  conclusao: string;
}

export interface MissingPorDia {
  data: string;
  variavel: string;
  pct: number;
  min_em_falta?: number;
  classe?: 0 | 1 | 2 | 3 | 4;
}

export interface MissingPorMes {
  mes: string;
  pct: number;
  estacao?: Estacao;
}

export type Estacao = 'inverno' | 'primavera' | 'verão' | 'outono';

export interface FaixaEstacao {
  estacao: Estacao;
  inicio: string;
  fim: string;
  rotulo: string;
  cor: string;
  n_dias?: number;
}

export interface DiaCalendario {
  data: string;
  min_em_falta: number;
  pct: number;
  estado: 'completo' | 'parcial' | 'sem_leituras';
  classe: 0 | 1 | 2 | 3 | 4;
  estacao: Estacao;
}

export interface Lacuna {
  inicio: string;
  fim: string;
  min: number;
  escalao: 1 | 2 | 3;
}

export interface QualidadeData {
  missing_por_dia: MissingPorDia[];
  missing_por_mes?: MissingPorMes[];
  lacunas: Lacuna[];
  kpis: KpisQualidade;
  missing_calendario?: DiaCalendario[];
  variaveis_falham_juntas?: boolean;
  missing_por_variavel?: { variavel: string; pct: number }[];
  contexto_temporal?: { faixas_estacoes: FaixaEstacao[]; nota: string };
}

/* ---------- P2 · Perfis ---------- */
export interface PerfilDiario {
  hora: number;
  kwh: number;
  cobertura: number;
  hora_label: string;
}

export interface PerfilSemanal {
  dia_semana: number;
  kwh: number;
  cobertura: number;
  cozinha_kwh: number;
  lavandaria_kwh: number;
  aquecimento_kwh: number;
  tensao_media: number;
  noite_kwh: number;
  dia_nome: string;
}

export interface PerfilHorarioTipoDia {
  hora: number;
  hora_label: string;
  dia_util: number;
  fim_de_semana: number;
  diferenca_pct: number | null;
}

export interface SubmedicaoGlobal {
  id: string;
  nome: string;
  kwh_total: number;
  kwh_dia: number;
  pct: number;
}

export interface SubmedicaoMensal {
  mes: string;
  cozinha_kwh: number;
  lavandaria_kwh: number;
  aquecimento_kwh: number;
  resto_kwh: number;
}

export interface MesResumo {
  mes: string;
  media: number;
  mediana: number;
  minimo: number;
  maximo: number;
  n_dias: number;
  estacao?: Estacao;
}

export interface HomologoItem {
  mes_num: number;
  ano_1: number;
  kwh_ano_1: number;
  ano_2: number;
  kwh_ano_2: number;
  variacao_pct: number | null;
}

export interface OutlierInvestigado {
  data: string;
  valor: number;
  dia_semana: string;
  noite_kwh: number | null;
  aquecimento_kwh: number | null;
  hipotese: string;
}

export interface PicoDiario {
  resumo: {
    data: string;
    kwh: number;
    cobertura: number;
    mediana_mesmo_dia_semana: number;
    n_mesmo_dia_semana: number;
  };
  horas: { hora: number; hora_label: string; kwh: number }[];
  submedidas: {
    sub_metering_1_kwh: number;
    sub_metering_2_kwh: number;
    sub_metering_3_kwh: number;
  };
}

export interface PcaPonto {
  data: string;
  pc1: number;
  pc2: number;
  grupo: 'dia_util' | 'fim_de_semana';
  estacao?: Estacao;
}

export interface LeituraPC {
  pc: string;
  variancia_pct: number;
  horas_mais: number[];
  horas_menos: number[];
  loadings: number[];
  alto: string;
  baixo: string;
}

export interface GrupoPCA {
  grupo: string;
  pc1_media: number;
  pc2_media: number;
  n_dias: number;
}

export interface ResumoFimSemana {
  fim_de_semana_kwh: number;
  dia_util_kwh: number;
  diferenca_pct: number;
  conclusao: string;
}

export interface PerfisData {
  perfil_diario: PerfilDiario[];
  perfil_semanal: PerfilSemanal[];
  perfil_horario_tipo_dia?: PerfilHorarioTipoDia[];
  submedicoes?: { global: SubmedicaoGlobal[]; mensal: SubmedicaoMensal[] };
  resumo_mensal?: { mensal: MesResumo[]; homologo: HomologoItem[] };
  outliers_investigados?: OutlierInvestigado[];
  pico_diario?: PicoDiario | null;
  pca: PcaPonto[];
  variancia_explicada: number[];
  resumo_fim_semana: ResumoFimSemana;
  pca_eixos: { x: string; y: string };
  pca_conclusao: string;
  pca_leitura?: LeituraPC[];
  pca_correlacoes?: { pc1_fim_semana: number; pc2_fim_semana: number };
  pca_grupos?: { tipo_dia: GrupoPCA[]; estacao: GrupoPCA[] };
  tsne_nota?: string;
}

/* ---------- P3 · Previsão ---------- */
export interface MaePorDobra {
  dobra: number;
  modelo: string;
  mae: number;
  rmse: number;
  mase: number;
}

export interface ResumoModelo {
  modelo: string;
  rotulo: string;
  mae_medio: number;
  rmse_medio: number;
  mase_medio: number;
}

export interface VariavelModelo {
  nome: string;
  freq_dobras: number;
  metodos: string[];
}

export interface DeltaMaeSubmedicoes {
  dobra: number;
  mae_com: number;
  mae_sem: number;
  delta_mae: number;
}

export interface PrevisaoLinha {
  data: string;
  real: number;
  previsto: number;
  baseline: number;
  dobra: number;
  modelo: string;
}

export interface ErroPorPeriodo {
  periodo: string;
  modelo: string;
  mae: number;
  rmse: number;
  mase: number;
}

export interface ComparacaoReferencia {
  modelo: string;
  melhor_em_periodos: number;
  n_periodos: number;
  melhor: boolean;
}

export interface ResumoVeredicto {
  modelo: string;
  erro_kwh: number;
  referencia_kwh: number;
  melhoria_pct: number;
  frase: string;
}

export interface PrevisaoData {
  mae_por_dobra: MaePorDobra[];
  resumo_modelos?: ResumoModelo[];
  variaveis: VariavelModelo[];
  delta_mae_submedicoes: DeltaMaeSubmedicoes[];
  previsto_vs_real: PrevisaoLinha[];
  erro_por_periodo: ErroPorPeriodo[];
  comparacao_referencia: ComparacaoReferencia[];
  resumo_veredicto?: ResumoVeredicto;
}

/* ---------- P4 · Fluxo / alarmes ---------- */
export interface SeriePonto {
  t: string;
  sinal: 'A' | 'B' | 'C';
  valor: number;
  z: number | null;
  ewma: number;
}

export interface AdwinPonto {
  sinal: 'A' | 'B' | 'C';
  t: string;
}

export interface ResumoSinal {
  sinal: 'A' | 'B' | 'C';
  nome: string;
  descricao: string;
  n_mudancas: number;
}

export interface RecallPorFator {
  fator: number;
  k: number;
  n: number;
  recall: number;
  ic95_inferior: number;
  ic95_superior: number;
}

export interface GrelhaAlarme {
  janela: number;
  limiar: number;
  ewma_alpha: number;
  fa: number;
  recall: number;
  n_alarmes: number;
  recall_por_fator: RecallPorFator[];
  selecionado: boolean;
}

export interface Alarme {
  data: string;
  distancia_esperado: number;
  limiar: number;
  classificacao: 'real' | 'falso' | 'não identificável';
  explicacao: string;
  explicacao_simples?: string;
  acao: string;
}

export interface Sensibilidade extends GrelhaAlarme {
  id: number;
  alarmes_mes: number;
  alarmes: Alarme[];
  frase: string;
}

export interface NAlarmesItem {
  janela: number;
  limiar: number;
  ewma_alpha: number;
  n: number;
  selecionado: boolean;
}

export interface FluxoData {
  serie: SeriePonto[];
  adwin: AdwinPonto[];
  resumo_sinais?: ResumoSinal[];
  grelha_alarmes: GrelhaAlarme[];
  n_alarmes: NAlarmesItem[];
  alarmes_observados: Alarme[];
  recomendacao: string;
  sensibilidades: Sensibilidade[];
}

/* ---------- Ausências ---------- */
export interface AusenciaEpisodio {
  inicio: string;
  fim: string;
  n_dias?: number;
  kwh_dia: number[];
  fracao_normal: number;
  em_ferias: boolean;
}

export interface PistaBaixoConsumo {
  inicio: string;
  fim: string;
  n_dias: number;
  media_kwh: number;
  min_kwh: number;
  cozinha_zero: boolean;
  em_ferias: boolean;
  nota: string;
}

export interface AusenciasData {
  episodios: AusenciaEpisodio[];
  recall_por_fracao: unknown[];
  pistas_baixo_consumo?: PistaBaixoConsumo[];
  estado_avaliacao?: string;
}

/* ---------- Envelope global ---------- */
export interface DadosDashboard {
  p1_qualidade: QualidadeData;
  p2_perfis: PerfisData;
  p3_previsao: PrevisaoData;
  p4_fluxo: FluxoData;
  ausencias: AusenciasData;
}
