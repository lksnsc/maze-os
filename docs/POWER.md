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
| **5 toques** rápidos (dentro de ~2,2 s) | Tela de SOS (simulada) |

Feedback: anel de progresso ao redor do botão preenche de 0 a 5 s; o rótulo
muda com o tempo ("Segure para desligar" → "Solte para desligar · segure até
5 s para reiniciar"). Toque no fundo desfocado cancela. Sem gesto por 8 s, a
interface fecha e o aparelho trava sozinho.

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
**SIMULADA** — nenhuma ligação real é feita. "Ligar para 190 (simulação)"
inicia um cronômetro simulado; o mesmo botão encerra. "Cancelar" fecha o SOS
e trava o aparelho.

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
