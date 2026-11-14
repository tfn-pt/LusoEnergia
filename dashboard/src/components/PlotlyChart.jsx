import React from 'react';
import Plot from 'react-plotly.js';

export default function PlotlyChart({ dados, layout, descricao }) {
  return <div className="plot-frame" role="img" aria-label={descricao ?? 'Visualização de dados'}><Plot data={dados} layout={{ autosize: true, margin: { l: 64, r: 20, t: 30, b: 56 }, font: { family: 'Consolas, monospace', size: 10, color: '#718079' }, ...layout }} useResizeHandler style={{ width: '100%', height: '100%' }} config={{ responsive: true, displaylogo: false, displayModeBar: false }} /></div>;
}
