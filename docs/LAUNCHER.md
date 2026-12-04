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
- **No máximo UM widget na tela inicial por padrão: o de Data**
  (relógio + data). Clima e Timer ficam no catálogo do Espaço Maze.
- **Oito atalhos de apps como de costume, grade 4×2** (nova opção
  "4 × 2", agora o padrão) + o dock com 4 ícones.
- Página 1 (arquivo principal): Calendário, Arquivos, Maze Store,
  Ajustes, Galeria, Clima, Mapas, Email. Página 2: Gravador, Relógio,
  Notas, Calculadora, Contatos, Música, Pacotes, Privacidade,
  Terminal. Dock: Telefone, Mensagens, Navegador, Câmera.
- **Ressalva:** a regra de "no máximo um widget" foi aplicada à
  página 1 (a tela inicial). Os widgets da página 2 (Foco,
  Privacidade, Notas) foram deixados como estavam — confirmar com o
  Lucas se a página 2 também deve ter no máximo um.

### 8.2 Remover um ícone de app — o espaço fica TOTALMENTE livre
- Ao remover (ocultar) um ícone de app, **a grade reflui e outros
  atalhos ocupam o lugar** — sem vão morto e sem posição guardada.
  (Verificado: ocultar Mapas leva a página 1 de 8 para 7 atalhos,
  refluídos; "Mostrar" restaura os 8.)
- **O vão que guarda posição continua valendo SÓ para widget
  removido** (§1, regra anterior, inalterada): o slot tem a altura
  exata do widget removido e os ícones abaixo não se movem; tocar
  no slot reabre o catálogo e recoloca o widget no mesmo lugar.
