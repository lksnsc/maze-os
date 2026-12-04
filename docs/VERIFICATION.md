# Verificação visual — Maze OS Homescreen (2026-12-04)

## O que foi verificado
- **Alvo:** protótipo local `ui/homescreen/index.html` (referência) + build
  hospedada `maze-os-homescreen` (slug; sem URL pública — não compartilhada).
- **Método:** Chromium headless (Playwright, Chrome 159) em `file://`,
  viewport 390×844 @2x (telefone), mais 720×1560 (QHD), 844×390
  (paisagem), 360×640 (tela curta) e tema escuro. Gestos reais por
  ponteiro (deslizes, toques) + capturas de tela lidas uma a uma.
  Varredura automática de overflow esquerda/direita em cada setor.
- **Setores percorridos:** tela de bloqueio (rosto + check), pinpad
  (PIN/senha/digital), homescreen, gaveta rápida e expandida, Recentes
  (incl. gestos nos cards), busca, biblioteca, Ajustes, câmera (controles,
  Retrato, foto), Galeria (Fotos/Álbuns/visualizador/Histórias/Menu),
  teclado nativo, tema escuro, QHD, paisagem, tela curta.

## Bugs encontrados e corrigidos no protótipo (verificados por screenshot)
1. `[hidden]` vencido por `display` em CSS — check do rosto nunca sumia
   (ficava sobre a tela de bloqueio e o PIN); visualizador da Galeria
   renderizava preto por cima da grade e interceptava todos os toques.
   Correção: `[hidden]{display:none!important}` global.
2. Toggles de Ajustes quebrados (regra `.switch` fundida com
   `::after`) — todos viravam bolinhas brancas empilhadas no canto
   superior esquerdo. Separados em `.switch` + `.switch::after`.
3. Barra de bateria fundida com o preenchimento — vivia cheia.
   Separados `.battery-bar` / `.battery-fill`.
4. Barra de dica sem estilo (regra fundida em `.msg.me`) — quebrava em
   2 linhas e era cortada na base. Regra própria, uma linha.
5. Gesto de voltar com sinal invertido (`dx<-40`) — a prévia aparecia,
   mas a ação nunca disparava. Corrigido para `dx>40`.
6. `inScroll` incluía `.page` e engolia os gestos da homescreen
   (troca de página, busca por deslize, voltar). `.page` removido.
7. Voltar e gestos dos cards do Recentes estavam atrás da proteção de
   rolagem — movidos para antes dela, com exigência de eixo dominante
   (horizontal p/ voltar, vertical p/ cards).
8. Guias de zona ligadas por padrão (caixas azuis tracejadas em todas
   as telas) — padrão desligado; controle em Ajustes continua.
9. Título duplicado na Galeria (cabeçalho do app + título interno).
   Título interno removido, ícones mantidos à direita.

## Resultado da última varredura (protótipo)
- Overflow esquerda/direita: **nenhum** em todos os setores e tamanhos.
- Face-check some após o tempo (display none); hint cabe na tela;
  toggles nas posições certas (52×30, dentro dos cartões); teclado
  digita de verdade; Recentes abre e o gesto no card fecha o app
  (RAM cai); voltar fecha Ajustes e a câmera (prévia aparece no
  arrastar); Galeria navegável por toques reais.

## Em aberto
- **Build hospedada:** correção despachada (edit + lista de bugs via
  send_input, agente 9f1241f7-820e-4193-b2e1-f97f86082e4c). Aguardando
  conclusão — verificar de novo quando o cartão chegar.
- **Fontes:** Space Grotesk/Inter vêm do Google Fonts (CDN). Sem
  internet o protótipo cai para a fonte do sistema (foi o que
  aconteceu no teste — `ERR_TUNNEL_CONNECTION_FAILED` no sandbox);
  no aparelho com internet elas carregam. Avaliar embutir as fontes
  (OFL) para o sistema ser 100% offline.
- **Teste real no aparelho:** gestos por toque no Android do usuário
  ainda pendentes (margens seguras, Recentes, voltar) — o teste
  automatizado usa ponteiro de mouse, não toque de verdade.
- Bandeja de controles da câmera: a pílula "Filtros" é cortada na
  borda direita por desenho (a bandeja rola na horizontal, como no
  iOS) — não é bug.
