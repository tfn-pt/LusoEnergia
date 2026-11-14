import React from 'react';
import Plot from 'react-plotly.js';

export default function PlotlyChart({ dados, layout }) {
  return <div className="plot-frame" role="img" aria-label={layout?.title?.text ?? 'Visualização de dados'}><Plot data={dados} layout={{ autosize: true, margin: { l: 54, r: 20, t: 30, b: 48 }, font: { family: 'Consolas, monospace', size: 10, color: '#718079' }, ...layout }} useResizeHandler style={{ width: '100%', height: '100%' }} config={{ responsive: true, displaylogo: false }} /></div>;
}
