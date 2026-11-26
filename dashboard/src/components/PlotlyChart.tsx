import Plot from 'react-plotly.js';
import type { Config, Data, Layout } from 'plotly.js';

interface PlotlyChartProps {
  dados: Data[];
  layout?: Partial<Layout>;
  descricao?: string;
  altura?: number;
}

export default function PlotlyChart({ dados, layout, descricao, altura = 340 }: PlotlyChartProps) {
  return (
    <div
      className="plot-frame"
      style={{ height: `${altura}px` }}
      role="img"
      aria-label={descricao ?? 'Visualização de dados'}
    >
      <Plot
        data={dados}
        layout={{
          autosize: true,
          margin: { l: 58, r: 20, t: 36, b: 52 },
          font: { family: "'Plus Jakarta Sans', 'Segoe UI', sans-serif", size: 12, color: '#424245' },
          paper_bgcolor: 'transparent',
          plot_bgcolor: 'transparent',
          hoverlabel: {
            bgcolor: '#172d27',
            bordercolor: '#172d27',
            font: { color: '#ffffff', size: 12, family: "'Plus Jakarta Sans', 'Segoe UI', sans-serif" },
          },
          xaxis: { gridcolor: 'rgba(0,0,0,0.06)', zerolinecolor: 'rgba(0,0,0,0.12)', ...layout?.xaxis },
          yaxis: { gridcolor: 'rgba(0,0,0,0.06)', zerolinecolor: 'rgba(0,0,0,0.12)', ...layout?.yaxis },
          ...layout,
        }}
        useResizeHandler
        style={{ width: '100%', height: '100%' }}
        config={{ responsive: true, displaylogo: false, displayModeBar: false } as Partial<Config>}
      />
    </div>
  );
}
