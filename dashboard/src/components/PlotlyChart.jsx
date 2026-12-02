import React, { useEffect, useState } from 'react';
import Plot from 'react-plotly.js';

export default function PlotlyChart({ dados, layout, descricao }) {
  const [dark, setDark] = useState(() => document.documentElement.dataset.theme === 'dark');

  useEffect(() => {
    const obs = new MutationObserver(() => {
      setDark(document.documentElement.dataset.theme === 'dark');
    });
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    return () => obs.disconnect();
  }, []);

  const corTexto = dark ? '#94a3b8' : '#475569';
  const corTitulo = dark ? '#f1f5f9' : '#0f172a';
  const corGrelha = dark ? '#1f2937' : '#e2e8f0';
  const xaxis = { gridcolor: corGrelha, zerolinecolor: corGrelha, ...(layout?.xaxis ?? {}) };
  const yaxis = { gridcolor: corGrelha, zerolinecolor: corGrelha, ...(layout?.yaxis ?? {}) };
  const title = layout?.title ? { font: { color: corTitulo }, ...layout.title } : undefined;

  return (
    <div className="plot-frame" role="img" aria-label={descricao ?? 'Visualização de dados'}>
      <Plot
        data={dados}
        layout={{
          autosize: true,
          margin: { l: 64, r: 20, t: 36, b: 56 },
          font: { family: 'Consolas, monospace', size: 10, color: corTexto },
          ...layout,
          ...(title ? { title } : {}),
          xaxis,
          yaxis,
        }}
        useResizeHandler
        style={{ width: '100%', height: '100%' }}
        config={{ responsive: true, displaylogo: false, displayModeBar: false }}
      />
    </div>
  );
}
