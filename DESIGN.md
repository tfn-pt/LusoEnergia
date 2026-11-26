# DESIGN.md — sistema visual e experiência do dashboard

## Direção

Dashboard de investigação guiada para uma única habitação (`[2007-02-01, 2008-08-01)`): clareza imediata para um utilizador de primeira viagem, com rigor científico e linguagem acessível. A interface deve responder logo no topo ao objetivo do estudo — **detetar episódios de ausência a partir do consumo elétrico** — e guiar a exploração por etapas lógicas sem jargão técnico escondido.

## Sistema

- **Cores:** Fundo `#f3f6f2`; superfícies `#ffffff` com borda subtil `#dce4df`; tinta principal `#172d27`; tinta secundária `#4a6059`; verde de ação `#28775f`; laranja `#d97706` só para realce de séries/anomalias; vermelho `#dc2626` só para falhas de medição ou limites excedidos.
- **Tipografia:** Segoe UI para títulos, subtítulos e texto explicativo; Consolas para metadados, datas, unidades e números técnicos (`tabular-nums`).
- **Grelha:** Largura máxima `1440px`, margens iguais, espaçamento base de `8px`, cartões com raio `14px` e hierarquia clara entre contexto, ação e gráfico.
- **Interação:** Todos os controlos com estados `:hover`, `:active` e `:focus-visible`; `prefers-reduced-motion` respeitado; alvos de toque mínimos de `44px` em mobile.
- **Dados e Rigor:** O React apenas filtra, seleciona e desenha os JSON pré-calculados (sem estatística no cliente). Toda a interpretação visual deve respeitar os limites do estudo: usar *"compatível com ausência"*, *"estimado com ausências sintéticas"* e *"proxy pelo calendário"* (nunca afirmar *"causa"* ou *"prova"*).

## Arquitetura de Informação e Composição

- **1. Cabeçalho e Hero Focado na Pergunta Livre:**
  - Cabeçalho compacto com identidade `LusoEnergia`, janela temporal observada (`Fev 2007 – Jul 2008`) e estado dos dados.
  - Bloco de abertura (`h1`) centrado diretamente na **Pergunta Livre** (*"É possível detetar ausências numa habitação apenas pelo consumo elétrico?"*), acompanhado de um resumo em linguagem simples do que o painel mostra e um botão de ação rápida (*"Explorar Deteção de Ausências →"*) que leva diretamente ao separador principal da investigação.
- **2. Navegação Guiada por Etapas (4 vistas claras):**
  - Substituir rótulos abstratos por separadores descritivos com subtítulo curto de orientação (sem setas `↗` de link externo):
    1. **1. Dados e Qualidade** (*Fiabilidade das medições e falhas*)
    2. **2. Rotinas e Padrões** (*Ciclos diários, semanais e sazonais*)
    3. **3. Modelos de Previsão** (*Comportamento esperado vs. observado*)
    4. **4. Deteção de Ausências** (*Pergunta livre, hipóteses H1–H3 e fluxos*) — vista em destaque/principal da investigação.
- **3. Cartões e Gráficos Autoexplicativos:**
  - Um único `h1` no topo; secções em `h2` e cartões em `h3` sem saltos de hierarquia.
  - Cada cartão de KPI inclui: valor principal, unidade e **1 linha de contexto humano** (ex.: *"26,22 kWh/dia — média nos dias com leituras válidas"*).
  - Cada gráfico tem: título em forma de pergunta ou conclusão clara, **subtítulo de 1 frase a explicar como ler o gráfico**, rótulos humanizados nos filtros (ex.: *"Potência Ativa Global (kW)"* em vez de apenas `Global_active_power`), e espaço livre para a barra do Plotly.
  - Incluir um banner discreto de **Limites de Interpretação** na vista de Ausências (lembrando que ausências reais não estão etiquetadas e que o calendário escolar funciona como *proxy*).
- **4. Responsividade (`390px` a `1440px`):**
  - Em `390px`: coluna única, navegação em grelha `2x2` ou pill-tabs legíveis sem cortar texto no cabeçalho, controlos com altura mínima de `44px`, gráficos com altura adaptada e tabelas com scroll horizontal suave.

## Revisão obrigatória

Antes de alterar `dashboard/`, ler este ficheiro, aplicar `$taste-skill` (ignorando regras exclusivamente editoriais não aplicáveis a dashboards científicos) e `$web-design-guidelines`, e auditar em `playwright-cli` a `1440`, `1024`, `768` e `390px`. Guardar a prova e os resultados no `PROJECT.md` quando a alteração for concluída.sss