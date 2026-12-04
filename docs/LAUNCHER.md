# Maze OS — Launcher

Referências de inspiração (prints da One UI do Samsung do usuário):
`workspace/user/files/1796398847217_1_otoz.png` (modo de edição),
`workspace/user/files/1000002961_2_c2x3.jpg` (configurações da tela
inicial) e `workspace/user/files/1000002962_3_ww4q.png` (aparência).
**A One UI NÃO foi copiada** — inspiração apenas; o desenho é
original Maze (full flat, escala de cinza, ícones originais).

## 1. Remover widgets sem mover os ícones
- Ao remover um widget, um **slot do mesmo tamanho** ocupa o lugar
  dele (mesma largura: `span4` ou `span2`). Os ícones abaixo não
  se movem — nada de reflow/reorganização da grade.
- O slot mostra "+" e "Widget removido — toque para adicionar";
  tocar nele abre a folha de widgets. Restaurar pelo painel
  recoloca o widget exatamente no lugar do slot.
- Proteção: o tick de 1 s e a bateria tocam ids que vivem dentro
  de widgets removíveis (relógio, pilha, foco). Quando o widget é
  destacado do DOM, esses lookups voltam `null` — todos têm guard
  (`if (el)`) para não gerar `TypeError` a cada segundo.

## 2. Grade totalmente personalizável
- **Tela inicial:** **4×2 (padrão, v27)**, 3×4, 4×4, 4×5, 4×6, 5×5,
  5×6 (colunas × linhas por página).
- **Tela de aplicativos (biblioteca):** 3×4, 4×5, 4×6 (padrão),
  5×6.
- **Pastas:** 3×3, 3×4 (padrão), 4×4, 4×5.
- Os tamanhos valem na hora; a grade da biblioteca só aplica com
  a aparência "Tela inicial e de aplicativos".
- **Semântica por página (v27, arquivo principal):** as páginas são
  definidas pelas listas PAGE1 e PAGE2; a grade (`homeGrid`) controla
  as **colunas** e as linhas fluem naturalmente — o valor de linhas
  (`r`) não fatia mais as páginas (antes, `cap = c*r` cortava apps
  quando a capacidade era menor que 17 e jogava os 17 na página 1
  quando era 20). No protótipo a grade continua fatiando por
  capacidade (`cap = c*r`): com 4×2 a tela inicial mostra 8 apps e
  o resto fica na biblioteca.

## 3. Tocar num canto vazio abre o painel
- Um toque curto num canto vazio da tela inicial (não sobre
  ícone, widget, dock ou barra de páginas; sem arrastar e sem
  toque longo) abre a folha inferior do launcher, com desenho
  original Maze: **Adicionar widget**, **Criar pasta**, **Grade da
  tela inicial** (mostra o tamanho atual) e **Ajustes do launcher**.
- Toque longo num canto vazio entra no modo de edição (botões "−"
  nos widgets); tocar de novo num canto vazio sai do modo.

## 4. Pastas (sistema mínimo)
- Criar pasta pelo painel (nome em campo próprio, sem `prompt`).
  A pasta aparece como botão na tela inicial.
- A folha da pasta mostra os apps na grade de pastas, com
  **Adicionar apps** (lista dos apps disponíveis), remoção por
  app (botão "−") e **Excluir pasta** (os apps voltam para a tela
  inicial). Apps dentro de pastas somem da grade e da biblioteca.

## 5. Ajustes › Launcher
Seção própria em Ajustes, com:
- Tamanhos de grade (tela inicial, aplicativos, pastas).
- **Travar o layout** (padrão desligado): impede mover/remover
  itens — esconde os "−", bloqueia o toque longo e o modo de
  edição.
- **Selos nos ícones:** Com número / Sem número (padrão — só o
  ponto) / Desligado. No v18, usa o `badge` do app; no protótipo,
  a contagem vem das notificações não lidas por app.
- **Deslizar para baixo abre o painel de notificações** (padrão
  ligado): o deslize no meio da tela inicial abre a gaveta em
  vez da busca (a busca continua na pílula de busca).
- **Girar para modo paisagem** (padrão desligado): com ele
  desligado, a tela inicial fica travada em retrato
  (`.lock-portrait` centraliza uma coluna de 430 px em paisagem).
- **Adicionar novos apps à tela inicial** (padrão desligado):
  apps instalados na Maze Store entram na tela inicial (no v18,
  se ainda não estiverem lá; no protótipo, o app instalado volta
  da pasta/oculto para a grade).
- **Ocultar aplicativos:** lista com Ocultar/Mostrar por app.
  Ajustes nunca pode ser oculto.
- **Página de mídia na tela inicial** (padrão desligado): uma 3ª
  página com o widget "Mídia Maze" (notícias, música, vídeos) e
  atalhos de mídia; ganha o 3º ponto na barra de páginas.
- **Exibir o ícone de aplicativos** (padrão desligado): atalho
  para a Biblioteca de Apps na barra de páginas.
- **Aparência:** "Tela inicial e de aplicativos" (padrão — a
  biblioteca existe como tela separada) ou "Apenas a tela
  inicial" (sem tela de aplicativos: a biblioteca não abre e
  todos os apps ficam nas páginas; no protótipo, a grade inicial
  passa a mostrar todos os apps visíveis).

## 6. O que NÃO mudou
Boot (só o labirinto), energia, volume, tela cheia literal,
gestos (voltar, Recentes, gaveta), câmera, galeria, teclado e
tela de bloqueio estilo iOS continuam como documentado em
`POWER.md`, `GESTURES.md`, `NATIVE_APPS.md` e `LOCKSCREEN.md`.

## 7. Widget de Clima (v23, revisado na v27)

- Novo widget largo **Clima** na tela inicial (esferas
  translúcidas + temperatura + condição + mín./máx.), logo após o
  widget de relógio. Toque abre o app Clima.
- Remoção segue a regra de slots: o slot ocupa a altura exata do
  widget removido — os ícones não se movem.
- Detalhes do app em `WEATHER.md`.
- Faixa horária no widget (v24): 5 entradas com esferas + temperatura (referência de widgets `1000002982_14_5o97.jpg`).
- **Desde a v27 o Clima NÃO é mais widget padrão** — a tela inicial
  padrão tem só o widget de Data (§8); o Clima continua no catálogo
  do Espaço Maze para adicionar (medidas compactas em
  `DESIGN_SYSTEM.md` §20.1).

## 8. Layout padrão e remoção de ícones (v27, 2026-12-04)

Origem: print do S20 do usuário (`workspace/user/files/image_0_7_svtf.jpg`)
— três widgets enormes tomando a tela inteira e nenhum atalho na grade.

### 8.1 Layout padrão — 1 widget + 8 atalhos + dock
- **No máximo UM widget por página, nas DUAS páginas** (confirmado
  por Lucas, 2026-12-04): página 1 = Data (relógio + data);
  página 2 = Foco. Clima e Timer (página 1) e Privacidade e Notas
  (página 2) ficam no catálogo do Espaço Maze, de onde podem ser
  adicionados de volta — mesmo comportamento de antes.
- **Oito atalhos de apps como de costume, grade 4×2** (nova opção
  "4 × 2", agora o padrão) + o dock com 4 ícones.
- Página 1 (arquivo principal): Calendário, Arquivos, Maze Store,
  Ajustes, Galeria, Clima, Mapas, Email. Página 2: Gravador, Relógio,
  Notas, Calculadora, Contatos, Música, Pacotes, Privacidade,
  Terminal. Dock: Telefone, Mensagens, Navegador, Câmera.
- **Protótipo (`ui/homescreen/index.html`):** só há uma página
  inicial (a página 2 dele é a Mídia, com 1 cartão estático "Hoje
  no Maze") — a regra de 1 widget por página já vale lá; os widgets
  Foco/Privacidade/Notas não existem no protótipo.

### 8.2 Remover um ícone de app — o espaço fica TOTALMENTE livre
- Ao remover (ocultar) um ícone de app, **a grade reflui e outros
  atalhos ocupam o lugar** — sem vão morto e sem posição guardada.
  (Verificado: ocultar Mapas leva a página 1 de 8 para 7 atalhos,
  refluídos; "Mostrar" restaura os 8.)
- **O vão que guarda posição continua valendo SÓ para widget
  removido** (§1, regra anterior, inalterada): o slot tem a altura
  exata do widget removido e os ícones abaixo não se movem; tocar
  no slot reabre o catálogo e recoloca o widget no mesmo lugar.

## 9. Toque e arrastar na tela inicial (2026-12-04)

### 9.1 Bug do pressionar longo para editar — causa e correção

**Arquivo principal:** o timer de edição (560 ms) só disparava sobre
área vazia/widget — `isInteractive()` excluía botões, e o atalho é
um `<button>`. Segurar sobre um app não fazia nada e o toque abria
o app. **Correção:** segurar ~450 ms sobre um atalho da grade
levanta o ícone e entra em edição (o arrastar assume o gesto sobre
ícones); o clique que viria depois é suprimido, então o app não
abre. O pressionar longo em área vazia/widget continua entrando em
edição aos 560 ms, como antes.

**Protótipo:** o bug era outro — cada app tinha seu próprio timer
de 600 ms que só balançava AQUELE ícone por 900 ms e nunca entrava
em edição; o timer de página excluía `.app`. E, em edição, qualquer
toque saía da edição (inclusive tocar num app ou no "−"), então
remover um widget já saía da edição e tocar num app abria o app.
**Correção:** o timer por botão foi removido; o gesto passa pelo
controlador de arrastar (abaixo); em edição, só o toque em área
vazia sai da edição — tocar num app é a troca por toque e tocar no
"−" remove o widget sem sair.

### 9.2 Botões de remover/adicionar widget sem sobreposição

- **Arquivo principal (medido):** o "+" da barra de edição
  (18,50, 38×38) caía sobre o "−" do widget Relógio (26,56, 28×28).
  **Correção:** em modo de edição o conteúdo da tela inicial desce
  52 px (`.phone.editing .home { padding-top: calc(132px + …) }`;
  115 px no container de altura ≤ 560 px), então o primeiro widget
  fica 28 px abaixo da barra. A página rola, nada é perdido.
- **Protótipo (medido):** o "−" do widget Relógio (338,134, 28×28)
  caía sobre o botão de tema (320,150, 36×32) — e o "−" no canto
  superior direito também cobria o conteúdo da direita dos demais
  widgets (temperatura do Clima, anel do Timer). **Correção:** o "−"
  foi para o canto superior esquerdo e, em edição, o conteúdo do
  widget ganha recuo à esquerda (`#phone.editing .widget
  { padding-left: 38px }`), então nada fica sob o botão.

### 9.3 Arrastar atalho para reorganizar (forma principal)

- **Segurar ~450 ms** sobre um atalho da grade (páginas 1/2 no
  arquivo principal; grade inicial no protótipo — dock, pastas e
  biblioteca não arrastam) **sem mover mais de 10 px** levanta o
  ícone (escala 1.08, fantasma fixo que segue o dedo) e entra em
  edição, se já não estiver.
- **Ao arrastar**, a grade mostra o destino: um placeholder (cartão
  cinza, mesma medida do ícone) ocupa o lugar de destino e os outros
  ícones abrem espaço. O destino é calculado pela posição do dedo
  sobre os centros das células (ordem de leitura, linha a linha).
- **Ao soltar**, o ícone fica na posição escolhida (a ordem da grade
  é gravada: `PAGE1`/`PAGE2` no arquivo principal; `APPS` no
  protótipo, preservando a posição relativa dos apps ocultos e de
  pastas). **Soltar fora da grade ou no mesmo lugar devolve** o
  ícone à posição original.
- **Sem conflito entre os três gestos:** toque curto abre o app;
  segurar 450 ms levanta para arrastar (e entra em edição); segurar
  560 ms em área vazia/widget entra em edição. Mover mais de 10 px
  antes dos 450 ms cancela o levantar (é arrastar de página/toque).
  O arrastar não dispara a troca de página (o alvo é interativo e a
  troca de página já excluía alvos interativos) nem o gesto de
  voltar (só vale com o app aberto). Em edição, o gesto de voltar
  (borda esquerda) sai da edição.
- **Troca por toque (alternativa):** em edição, tocar num app
  seleciona (destaque) e tocar noutro da mesma página troca os dois
  de lugar. Tocar no mesmo app desseleciona. Sair da edição limpa a
  seleção.
- **Limites conhecidos:** o arrastar não cruza de página (soltar na
  outra página não é suportado — use a troca por toque depois de
  mudar de página); a página de Mídia do protótipo/arquivo principal
  não tem arrastar; ao levantar a partir da tela inicial normal, a
  entrada em edição desloca a grade 52 px de uma vez (o placeholder
  acompanha pela medição ao vivo, mas o salto é visível).
- **Verificação:** Playwright (`/tmp/maze-verify/test-touch.js`) —
  pressionar longo sobre um app entra em edição sem abrir o app;
  "+" e "−" sem sobreposição (posições medidas); arrastar e soltar
  em outra posição reorganiza os ícones; soltar fora da grade
  devolve; zero pageerrors. O que fica para teste manual no S20:
  a sensação do gesto com o dedo real (tempo de 450 ms, limiar de
  10 px, o salto de 52 px ao entrar em edição no meio do arrastar)
  e o arrastar em QHD.

### 9.4 Bug do timer de edição disparando ao abrir a gaveta devagar (protótipo, 2026-12-04)

- **Causa:** o timer de pressionar longo para entrar em edição
  (560 ms, área vazia da `#pages`) só era cancelado pelo `pointerup`
  da própria `#pages` — sem cancelamento ao mover e sem fallback
  em nível de documento. Abrir a gaveta expandida devagar (arrasto
  de ~600 ms a partir do topo) disparava o timer, e o `pointerup`
  caía sobre a gaveta já aberta, nunca chegando à `#pages`. Resultado:
  ao fechar a gaveta, a tela inicial estava em modo de edição
  (ícones balançando) sem o usuário ter pedido.
- **Correção:** o timer agora morre ao arrastar mais de 10 px
  (`pointermove` em nível de documento, fase de captura) e ao soltar
  ou cancelar o dedo em qualquer lugar (`pointerup`/`pointercancel`
  em nível de documento, captura). Um pressionar longo parado
  continua entrando em edição aos 560 ms. É o mesmo padrão do
  arquivo principal, que já cancelava ao mover (>9 px), ao soltar e
  ao cancelar no motor de gestos do telefone — por isso o arquivo
  principal não tinha o bug.
- **Verificação:** Playwright (`~/workspace/maze-verify/probe-proto-edit.js`)
  — `editingProto` permanece `false` após abrir a gaveta expandida,
  dispensar na gaveta, voltar, abrir apps, abrir o Recentes e
  dispensar cards; suíte `test-sb-recents.js` 36/36 PASS.

## 10. Distribuição da tela inicial por página (v28, 2026-12-04)

Origem: prints do S20 (1080×2400, 20:9) — widget e 8 atalhos só na
metade de cima, ~1750 px de vazio no meio, pagebar e dock lá embaixo.

- **A página ocupa 100dvh e distribui o conteúdo por toda a
  altura:** `.page` é coluna flex; `.widgets` fica fixo no topo e
  `.apps` cresce (`flex: 1 0 auto`) com as linhas distribuídas
  (`align-content: space-evenly`). Widget no topo, atalhos no meio,
  pagebar + dock no rodapé. O espaçamento entre as fileiras cresce
  para preencher — em telas altas (20:9, QHD+) o layout continua
  cheio, sem buraco. Vale para as páginas 1, 2 e de mídia.
- **Medido (arquivo principal):** gap abaixo dos atalhos de 1756 px
  → 12 px na página 1 e de 1739 px → 12 px na página 2, em
  1080×2400; de 334 px → 8 px e 310 px → 8 px em 390×844.
- **Protótipo (`ui/homescreen/index.html`):** mesma regra dentro da
  moldura do aparelho (`.page` flex + `.grid` com `flex: 1` e
  `align-content: space-evenly`). Medido: home p1 264 px → 8 px
  (1080×2400, moldura 430×932) e 196 px → 8 px (390×844); p2
  continua rolando (conteúdo longo) com gap 10 px.
- **Não muda:** 1 widget por página (§8.1), grade 4×2, dock,
  rótulos, gestos (troca de página, pressionar longo, arrastar) nem
  as margens seguras. Com conteúdo longo (muitos apps), a página
  volta a rolar do topo — a distribuição só atua quando há espaço
  livre. O cartão PWA, quando aparece, continua flutuando sobre a
  zona do pagebar/dock até ser dispensado (transitório, por desenho).
