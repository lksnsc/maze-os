# Energia — Boot, desligamento e central de volume

Protótipo local: `ui/homescreen/index.html`. A mesma especificação vale para a
build hospedada; as duas devem convergir.

## 1. Boot — APENAS O LABIRINTO, NADA MAIS

Decisão do Lucas (2026-12-04): a tela de boot mostra **somente o labirinto
animado** e transiciona para a tela de bloqueio. **SEM** wordmark "MAZE OS",
**SEM** texto, **SEM** subtítulo, **SEM** versão, **SEM** rodinha. (Isso
substitui o briefing anterior, que pedia o "MAZE OS" surgindo.)

- O traço do labirinto se desenha (`stroke-dashoffset`, 3 paredes aninhadas
  no traço original Maze, 1,4 s com atraso em cascata de 0,18 s).
- O losango central surge aos 0,9 s e pulsa (escala 1 → 1,3, 1,2 s, infinito).
- Duração total ~2,6 s + fade de 0,5 s → tela de bloqueio. Toca a cada
  carregamento da página e a cada reiniciar.
- Paleta cinza Maze (`#F7F8F8` / `#111214`), flat, zero sombras.
- `prefers-reduced-motion`: o labirinto aparece já desenhado, sem animação.

## 2. Animação de desligamento

Ao confirmar desligar ou reiniciar: fundo do tema com **APENAS uma rodinha de
loading** — anel com motivo do labirinto (traço tracejado girando, 1 volta/s),
~1,5 s. Depois:

- **Desligar:** tela preta (aparelho desligado). Toque na tela preta simula o
  botão de energia: toca o boot e cai na tela de bloqueio.
- **Reiniciar:** após a rodinha, o boot toca automaticamente e cai na tela de
  bloqueio.

## 3. Interface de energia — UM ÚNICO botão animado

Um só botão, com pulso, centralizado no meio da tela, sobre a homescreen
desfocada (blur 18 px, fundo escuro translúcido — referência de ambiente: o
menu de energia da Samsung, sem copiar o layout de 3 botões dele).

| Gesto no botão | Ação |
|---|---|
| Segurar **1 s** e soltar | Desligar |
| Segurar **5 s** (dispara sozinho aos 5 s) | Reiniciar |
| **5 toques** rápidos (dentro de ~2,2 s) | Botão vermelho + tela de SOS com contagem de 5 s até discar o 190 (simulação) |

Feedback: anel de progresso ao redor do botão preenche de 0 a 5 s; o rótulo
muda com o tempo ("Segure para desligar" → "Solte para desligar · segure até
5 s para reiniciar"). **Cores do botão (2026-12-04, ref.
`workspace/user/files/1000003044_14_iipi.png`): preto `#0A0A0A` em
repouso (desligar); de 1 s a 5 s segurando, transição suave de preto
para verde `#3BD041` (verde do sistema) conforme o gesto indica um
possível reinício; vermelho `#FC4D64` ao ativar a emergência (5 toques,
visível por 600 ms antes de abrir o SOS).** O glifo de energia é branco
nos três estados. Divergência documentada: no protótipo o reinício
dispara sozinho aos 5 s segurando; no arquivo principal, ao soltar
depois de 5 s — o resultado é o mesmo (reinício após 5 s de hold).

### Fechamento da janela — voltar à tela de bloqueio

- **Tocar em área vazia fecha IMEDIATAMENTE** (sem cooldown de 3 s,
  sem esperar o esmaecimento) e volta à tela de bloqueio. (Correção
  do Lucas, 2026-12-04.)
- **Soltar o botão antes de completar a ação:** soltar antes de 1 s
  conta um toque da sequência de emergência; se o 5º toque não vier
  dentro da janela (1,5 s no principal, 2,2 s no protótipo), a
  sequência é abandonada e a janela fecha com **cooldown de 3 s** e
  esmaecimento suave para a tela de bloqueio (a tela de bloqueio já
  aparece por baixo — z 95 < 190 no principal, z 80 < 110 no
  protótipo — e o menu se dissolve sobre ela).
- **Interromper a contagem de emergência:** o botão Encerrar
  (principal) / Cancelar (protótipo) durante a contagem de 5 s fecha
  o SOS com o mesmo esmaecimento de 3 s e volta à tela de bloqueio.
- **Inatividade** (6 s no principal, 8 s no protótipo, sem gesto)
  fecha com o esmaecimento de 3 s e trava sozinho.
- `prefers-reduced-motion` encurta o esmaecimento (o fade vira
  instantâneo); desligar/reiniciar continuam pelo fluxo da rodinha
  (§2), sem o fade de 3 s.

### Entradas

- **Gaveta:** atalho "Energia" (ícone de energia, sem nome, como os demais) e
  botão "Desligar" ao lado de "Bloquear". O atalho aparece nas páginas da
  gaveta expandida.
- **Ajustes › "Desligar":** ÚLTIMA opção da tela de Ajustes (card "Energia").
- **Botão power (affordance na statusbar, à direita da bateria):** toque
  rápido trava imediatamente para a tela de bloqueio; segurar (~0,6 s) abre
  a interface de energia.

### SOS (simulação)

5 toques abrem a tela SOS (vermelho, "SOS · Emergência"). A chamada é
**SIMULADA** — nenhuma ligação real é feita. Ao abrir, começa uma
**contagem de 5 s antes da discagem** ("Ligando para 190 em 5 s — toque
em Encerrar para cancelar"); durante a contagem o botão de ligar fica
desabilitado e dá para interromper e cancelar. Ao fim da contagem a
chamada simulada disca sozinha (cronômetro de duração no protótipo;
status "Ligando para 190…" no principal) e o botão volta a permitir
encerrar/rediscar. "Encerrar"/"Cancelar" fecha o SOS com esmaecimento
de 3 s e trava o aparelho (volta à tela de bloqueio). No principal o
teclado do SOS permite editar o número antes da discagem; a contagem
disca o número exibido na hora.

## 4. Central de volume

Painel inferior (sheet) com:

- Barra de volume arrastável, 0–100 (padrão 70%).
- Toque / Vibrar / Silêncio (segmentado).
- Não perturbar (interruptor, sincronizado com o atalho da gaveta).
- Entrada: atalho "Volume" na gaveta (páginas da gaveta expandida).

## 5. Mapeamento ligar / desligar / reiniciar (simulação)

| Ação no aparelho real | Simulação no protótipo / PWA |
|---|---|
| Ligar | Abrir a página / PWA → boot → tela de bloqueio |
| Desligar | Interface de energia → segurar 1 s → rodinha → tela preta (fechar a página equivale a desligar) |
| Reiniciar | Interface de energia → segurar 5 s → rodinha → boot automático → tela de bloqueio |

## 6. Segurança (preservado)

PIN **1234**, senha **"maze"**, rosto sempre ativo e digital abaixo do
teclado de PIN/senha continuam como estão. 3 tentativas erradas bloqueiam por
15 s. Nada muda no fluxo de desbloqueio.

## 7. Fullscreen literal (regra global, 2026-12-04)

Vale para **todas** as telas (boot, bloqueio, homescreen, recentes, gaveta,
câmera, galeria, ajustes, energia, volume):

- A raiz do app preenche 100% do viewport (`100dvh`; `html`/`body`/raiz com
  100% de altura).
- A statusbar fica **SOBRE** o conteúdo (absoluta, `z-index` acima das
  páginas, abaixo de apps/gaveta/bloqueio), sem reservar espaço de layout e
  sem empurrar a interface para baixo.
- Safe-area só como padding **dentro da própria statusbar**; o conteúdo
  começa exatamente abaixo dela (padding-top da página = altura da statusbar
  + 2 px), sem espaçador superior.
- O layout (widgets, grade, dock) cabe exatamente na altura real do viewport:
  dock, indicador e dica de gestos sempre totalmente visíveis, sem corte
  embaixo e sem overflow horizontal.
- Correção aplicada junto: o container `.phone` nunca rola (`overflow:clip`
  + trava de `scrollTop`/`scrollLeft`) — um `scrollIntoView` dentro de um
  app rolava o container inteiro e deslocava a homescreen para cima,
  empurrando até o botão de energia da statusbar para fora da tela.

Verificado por renderização em 390×844, 360×800 (viewport CSS real do Galaxy
S20) e 1080×2400: vão topo→relógio 2 px, dock/dica dentro do viewport, zero
overflow horizontal, `phone.scrollTop` sempre 0, zero erros de console. Em
1080×2400 CSS o protótipo mostra sua moldura de telefone de desktop
(430×932, por desenho); no S20 de verdade o viewport CSS é 360×800 e a tela
é cheia de borda a borda.

## Botão de desligar redesenhado (v23, 2026-12-04)

- Tamanho reduzido em 50%: **74 px** no `index.html` principal
  (era 148 px) e **68 px** no protótipo local (era 136 px); anel de
  progresso reescalonado na mesma proporção (circunferência 220,
  raio 35 no protótipo; equivalente no principal).
- Disco flat imerso no tema (`var(--surface)` / `var(--ink)`, sem
  cor fixa), glifo de energia menor (26 px / 22 px).
- **Cores por estado (2026-12-04):** botão **preto** `#0A0A0A` com
  glifo branco em repouso; transição suave preto → verde `#3BD041`
  entre 1 s e 5 s de hold (reinício); **vermelho** `#FC4D64` ao
  ativar a emergência (5 toques). Anel de progresso com trilha
  translúcida clara e preenchimento branco sobre o preto.
- Texto recomposto em três linhas, menos genérico:
  - título: "Segure para desligar";
  - "1 s — desliga · 5 s — reinicia";
  - em tom mais fraco: "5 toques — emergência · 190".
- Comportamento inalterado: 1 s desliga, 5 s reinicia, 5 toques
  abrem o SOS (simulação, sem ligação real).
