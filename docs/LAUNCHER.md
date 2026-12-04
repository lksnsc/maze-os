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
- **Tela inicial:** 3×4, 4×4, 4×5 (padrão), 4×6, 5×5, 5×6
  (colunas × linhas por página). Os apps se redistribuem pelas
  páginas pela capacidade da grade.
- **Tela de aplicativos (biblioteca):** 3×4, 4×5, 4×6 (padrão),
  5×6.
- **Pastas:** 3×3, 3×4 (padrão), 4×4, 4×5.
- Os tamanhos valem na hora; a grade da biblioteca só aplica com
  a aparência "Tela inicial e de aplicativos".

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

## 7. Widget de Clima (v23)

- Novo widget largo **Clima** na tela inicial (esferas
  translúcidas + temperatura + condição + mín./máx.), logo após o
  widget de relógio. Toque abre o app Clima.
- Remoção segue a regra de slots: o slot ocupa a altura exata do
  widget removido — os ícones não se movem.
- Detalhes do app em `WEATHER.md`.
- Faixa horária no widget (v24): 5 entradas com esferas + temperatura (referência de widgets `1000002982_14_5o97.jpg`).
