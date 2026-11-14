# DESIGN.md — sistema visual do dashboard

## Direção

Dashboard editorial para uma única habitação: dados técnicos apresentados com calma, contraste e espaço. A interface deve parecer uma ferramenta de investigação, não um painel genérico.

## Sistema

- Fundo: `#f3f6f2`; superfícies: `#ffffff`; tinta: `#172d27`; verde de ação: `#28775f`; laranja só para realce de séries; vermelho só para falhas.
- Tipografia: Segoe UI para títulos e texto; Consolas para metadados, rótulos e números técnicos.
- Grelha: largura máxima 1440px, margens iguais, espaçamento de 8px, cartões com raio 14px.
- Interação: botões e controlos com estados hover, active e focus-visible; movimento reduzido respeitado.
- Dados: o React apenas filtra, seleciona e desenha os JSON pré-calculados. Estatística não vive no cliente.

## Composição

- Cabeçalho compacto, introdução com uma mensagem, navegação por quatro páginas e uma área de conteúdo por vez.
- Um título `h1`, depois títulos `h2` e `h3` sem saltos.
- Cada visual tem título contextual, eixos honestos e espaço para toolbar do Plotly.
- Em 390px: uma coluna, controlos com alvo mínimo de 44px, tabelas com scroll horizontal.

## Revisão obrigatória

Antes de alterar `dashboard/`, ler este ficheiro, aplicar `$taste-skill` e `$web-design-guidelines`, e auditar em `playwright-cli` a 1440, 1024, 768 e 390px. Guardar a prova no `PROJECT.md` quando a alteração for concluída.
