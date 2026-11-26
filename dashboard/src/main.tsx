import React from 'react';
import { createRoot } from 'react-dom/client';
import { HashRouter, Navigate, Route, Routes } from 'react-router-dom';
import Layout from './app/layout';
import HomePage from './app/page';
import DadosQualidadePage from './pages/dados-qualidade/page';
import RotinasPadroesPage from './pages/rotinas-padroes/page';
import ModelosPrevisaoPage from './pages/modelos-previsao/page';
import DetecaoAusenciasPage from './pages/detecao-ausencias/page';
import './styles.css';

const rootEl = document.getElementById('root');
if (!rootEl) throw new Error('Elemento #root não encontrado');

createRoot(rootEl).render(
  <React.StrictMode>
    <HashRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<HomePage />} />
          <Route path="dados-qualidade" element={<DadosQualidadePage />} />
          <Route path="rotinas-padroes" element={<RotinasPadroesPage />} />
          <Route path="modelos-previsao" element={<ModelosPrevisaoPage />} />
          <Route path="detecao-ausencias" element={<DetecaoAusenciasPage />} />
          <Route path="deteccao-ausencias" element={<Navigate to="/detecao-ausencias" replace />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </HashRouter>
  </React.StrictMode>
);
