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

---

## v18 — boot, energia, volume + fullscreen literal (2026-12-04)

- **Alvo:** fonte local `~/workspace/maze-os/index.html` + `sw.js`
  (meta `maze-version` 18, cache `maze-os-v18`, build "18 · Galaxy S20
  FHD+ (20:9)"). Artefato hospedado v17 não editável por este agente
  (sem ferramentas de inspect/edit) — a v18 precisa ser republicada
  a partir desta fonte.
- **Método:** Chromium headless via CDP (driver Node `/tmp/probe/
  drive.mjs`, servidor local porta 8901), viewports 360×800 @3x
  (Galaxy S20 CSS) e 390×844 @2x, claro e escuro
  (`prefers-color-scheme: dark`). Gestos reais por ponteiro
  (toque, segurar, arrastar) + `getBoundingClientRect` por setor +
  capturas lidas uma a uma. Capturas em `/tmp/probe/v18a-*/`,
  `v18b-*/`, `v18b3-*/`, `kb-*/`, `kb2-*/`, `diag-*/`.
- **O que a v18 traz:** boot só com o labirinto animado (traço se
  desenhando + losango pulsando, sem texto); spinner de desligamento
  (1,5 s) → tela preta (desligar) ou boot automático (reiniciar);
  interface de energia de UM botão respirando sobre fundo borrado —
  segurar 1 s desliga, 5 s reinicia, 5 toques abrem SOS simulado
  (190, sem ligação real); teclas laterais simuladas na statusbar
  (volume abre a central; energia: toque bloqueia, segurar abre o
  menu) + botão de energia na tela de bloqueio (segurar); atalhos
  Desligar/Volume na gaveta; Ajustes › "Desligar" como ÚLTIMO item;
  central de volume (0–100, Toque/Vibrar/Silencioso, DND, sincronia
  com Música/Ajustes/gaveta); auto-bloqueio em 6 s se o menu de
  energia abrir sem gesto. Ação do botão de energia dispara ao
  SOLTAR: 1–5 s = desligar, ≥5 s = reiniciar.
- **Fullscreen literal (correção do print S20):** raiz 100dvh,
  statusbar sobre o conteúdo, folgas de topo = altura da statusbar
  + 8 px, compressão da página 1 em telas ≤960 px de altura.
  Medido: 360×800 e 390×844 — gapTop 0 (era 14), pageOverflow 0
  (era 76), badge "3" do Email dentro do recorte (bottom 613/620
  vs clip 684/723), última linha de apps dentro, dock exato na
  base, overflow horizontal 0, em claro e escuro.

## Verificado na v18 (probe, por setor)
- Boot: labirinto desenhado, texto vazio (0 caracteres), some em
  ~3,7 s e cai na tela de bloqueio; replay após reiniciar e após
  recarregar (tela preta → boot → bloqueio).
- Desligar: segurar 1,6 s → spinner → tela preta (só volta
  reabrindo o PWA). Reiniciar: segurar 5,6 s → spinner → boot →
  bloqueio (fim a fim).
- Energia: abre pela gaveta, pela tecla lateral (segurar 600 ms),
  por Ajustes › Desligar e pelo botão da tela de bloqueio (código);
  anel preenche com o segurar (52–59% aos ~3 s) e o rótulo muda;
  toque no fundo fecha e bloqueia; 5 toques → SOS (190, "Ligar"
  mostra "simulação", "Encerrar" bloqueia).
- Teclas laterais: toque na energia bloqueia; toque no volume abre
  a central — inclusive COM app aberto (a statusbar foi elevada
  para z-index 46, acima da appview; exceção: câmera fullscreen
  esconde a statusbar, como na v17).
- Volume: abre pela gaveta e pela tecla; 70% → 40% pelo slider;
  Toque/Vibrar/Silencioso; DND liga e o atalho da gaveta acende
  junto (sincronia nos dois sentidos).
- Sem regressão: bloqueio (PIN 1234 desbloqueia), homescreen,
  câmera fullscreen (controles intactos, statusbar escondida),
  Galeria, Ajustes (build 18), teclado nativo — abre em Mensagens
  (4 linhas, 35 teclas, digita "a") e em modo seguro no campo de
  senha (4 linhas, classe `secure`).
- **Bug real encontrado e corrigido nesta sessão:** com um app
  aberto, a appview (z 44) cobria a statusbar (z 40) e as teclas
  laterais ficavam inalcançáveis — o probe B falhava
  deterministicamente nos passos 7–8 e passava em sequência curta
  (diagnóstico: `elementFromPoint` devolvia `.app-head`).
  Correção: `.statusbar { z-index: 46 }` +
  `.phone:has(.appview.cam-fs) .statusbar { visibility: hidden }`.
  Probe B completo passa nas duas resoluções após a correção.

## Em aberto (v18)
- **Toque real no aparelho:** segurar/toques do botão de energia,
  tempos de 1 s/5 s, auto-bloqueio de 6 s, segurar a tecla da tela
  de bloqueio e arrastar o slider de volume por toque — o probe
  usa ponteiro de mouse (CDP), não toque de verdade.
- **Face após o boot:** o scan é rearmado no fim do boot (código);
  a animação de check sobre a tela de bloqueio pós-boot não foi
  vista em captura.
- **Instalação PWA no aparelho:** fluxo instalar/atualizar a partir
  do link no S20 (o cartão de atualização apareceu no probe porque
  o SW v17 era o controlador — mecanismo previsto, não bug).
- **Fontes:** Google Fonts falha no sandbox (`ERR_FAILED`) — as
  capturas usam fonte de sistema; no aparelho com internet as
  fontes carregam (mesma ressalva da v17).
- **Ressalva do probe:** o teclado só abre quando o campo está
  visível na viewport (o campo de Mensagens estava fora da rolagem
  no probe B — artefato do teste, não do app); toast "Desbloqueado"
  duplicado no probe porque o teste desbloqueia por rosto E por
  PIN na mesma sessão (comportamento da v17, preservado).

## v18 — selo de rosto da tela de bloqueio (2026-12-04, print do S20)

- **Bug:** o selo de rosto reconhecido era um círculo de 104 px centralizado
  sobre a tela de bloqueio e cobria o card ("SEXTA" virava "EXTA", saudação e
  estatísticas tapadas). Corrigido nos dois arquivos (`index.html` v18 e
  `ui/homescreen/index.html`).
- **Correção:** selo compacto ancorado no topo, na faixa vazia do papel de
  parede — v18: selo 48 px (SVG 36 px) em `top: calc(116px + var(--sat))`;
  protótipo: selo 44 px em `top: calc(196px + safe-area)`. Animação de check
  mantida (anel que se desenha + check com mola + selo compacto). Some
  sozinho (v18: 2,1 s; protótipo: 1,9 s) e nunca aparece com o pinpad/senha
  aberto (v18: guarda em `recognizeFace` + esconde em `showAuth`, reaparece
  em `hideAuth`; protótipo: guarda em `showFaceCheck`, esconde em
  `openPinpad`, reaparece em `closePinpad`).
- **Bateria:** a linha `BATERIA : —` some quando o nível está indisponível;
  `renderBattery` redesenha o bloqueio ao resolver, então a linha aparece
  com o valor real assim que a API responde (antes, o valor podia nunca
  aparecer porque as estatísticas só eram desenhadas uma vez).
- **Verificação renderizada** (Playwright + Chromium headless, 390×844 e
  360×800 = CSS do S20): selo 48 px (v18) / 44 px (protótipo), zero
  sobreposição com card, data, relógio e estatísticas (medido por
  `getBoundingClientRect`); some sozinho (linha do tempo amostrada por 11 s
  sem reaparecer); com o pinpad aberto o rosto é reconhecido mas o selo não
  aparece; bateria sem API = sem linha, com API = `BATERIA : 100%`. Único
  erro de console: Google Fonts bloqueado pelo sandbox (ambiente, não o app).
- **Fica para teste manual no S20:** cadência real do reconhecimento, o selo
  em tema claro/escuro no aparelho e a linha da bateria com a HAL real.
