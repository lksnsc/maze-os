# Maze OS — Navegação Full Gesture v0.1

Estilo iOS: sem botões de voltar / home / recentes na tela.
A navegação é o gesto. O Home Indicator (barra pill na base) é o único
elemento permanente, e ele é um gesto, não um botão.

## 1. Mapa de gestos

| Gesto | Onde | Ação |
|---|---|---|
| Swipe para cima (curto) | Borda inferior, em qualquer app | Voltar à homescreen |
| Swipe para cima | Navbar (dock + indicador) | Recentes — todos os apps abertos |
| Swipe para cima | Card de app, na tela Recentes | Fecha aquele app e libera a RAM dele |
| Swipe para baixo | Tela Recentes | Volta ao app atual (alterna Recentes ↔ app) |
| Swipe para cima + segurar | Borda inferior | App Switcher (alternativa ao gesto da navbar) |
| Swipe para baixo | Topo da tela (status bar) | Central de Controle |
| Swipe para baixo | Meio da homescreen | Busca (apps, contatos, ajustes) |
| Swipe para a esquerda | Banda interna da borda esquerda (§8) | Voltar (tela anterior), otimizado — ver §2.1 |
| Swipe para a direita | Borda direita | Avançar (quando houver) |
| Swipe para a esquerda | Borda inferior (na Home Indicator) | Próximo app recente |
| Swipe para a direita | Borda inferior (na Home Indicator) | App recente anterior |
| Swipe para a esquerda | Homescreen | Próxima página |
| Swipe para a direita | Homescreen | Página anterior |
| Swipe para cima | Na Central de Controle / Busca | Fechar e voltar |
| Toque | Home Indicator | Nada — indicador não é botão |
| Toque longo | Ícone de app | Menu rápido + modo edição |
| Toque longo | Widget | Redimensionar / remover / configurar |

## 2. Otimização — para cima / baixo / esquerda / direita

### Para cima (Home) e navbar (Recentes)
- Zona de ativação Home: 24px da borda inferior, largura total — em app aberto.
- **Navbar (dock + indicador, ~170px da base): swipe para cima abre os
  Recentes — todos os apps abertos — direto, sem precisar segurar.**
  É o gesto principal de multitarefa. Swipe para cima + segurar continua
  funcionando como alternativa.
- Limiar: 60px de deslocamento ou velocidade > 0.5 px/ms.
- Se soltar antes do limiar, o app volta com animação de mola (sem fechar).
- Feedback: o app encolhe seguindo o dedo, em tempo real. Sem atraso.

### 2.1 Voltar otimizado (borda esquerda)
- Zona de ativação maior: **36px da borda esquerda** (era 24px).
- Limiar menor: **40px de deslocamento** (era 60px), ou gesto rápido
  (< 300ms com 30px) — voltar responde ao toque leve, sem precisar
  arrastar até o meio da tela.
- **Prévia durante o gesto:** ao arrastar a partir da borda, uma
  pílula com seta aparece na borda esquerda e acompanha o dedo,
  mostrando que o voltar está armado. Soltar antes do limiar cancela.
- A tela anterior desliza junto com o dedo; soltar depois de 40% fecha a tela.
- Funciona em apps, na Busca e no Switcher — sempre volta um nível.
- **O voltar só navega:** tela após tela, até o início/launcher.
  Ele nunca fecha apps nem alterna entre eles — fechar é papel do
  gesto de arrastar para cima no Recentes (§2.2).

### 2.2 Recentes — só gestos, sem botão de fechar
- Não há botão de fechar nos cards e nem “Fechar tudo”.
- **Tela totalmente limpa:** só a barra de RAM, os apps abertos
  e os itens de sistema. Os cards mostram apenas o ícone do app
  e um traço fino de memória — sem nome, sem MB, sem título,
  sem contadores e sem instruções.
- **Swipe para cima no card:** fecha aquele app. A RAM dele é liberada
  na hora e a linha de RAM cai no mesmo instante.
  - **Dispensar o ÚLTIMO app volta imediatamente à tela inicial**
    (2026-12-04): ao fechar o último card, o Recentes fecha sozinho e
    a homescreen aparece na hora — sem ficar numa tela de Recentes
    vazia.
- **Swipe para baixo:** alterna para o app atual — o app que estava
  aberto no momento. Se o gesto começar sobre um card, volta para
  aquele app; se começar no vazio, volta para o app mais recente.
  É o gesto que alterna entre Recentes e o app em uso.
- **Toque numa ÁREA VAZIA do Recentes volta ao app atual**
  (2026-12-04): mesmo destino do gesto de deslizar para baixo —
  o app em primeiro plano. Se não houver app atual, volta à
  tela inicial.
- Toque no card também volta ao app. O voltar (borda esquerda) no
  Recentes leva à homescreen, sem fechar nada.

### 2.3 Tela de bloqueio
- **Swipe para cima:** abre o pinpad / desbloqueio.
- **Swipe para baixo no pinpad:** volta ao cartão da tela de bloqueio.
- Nenhum outro gesto funciona com a tela bloqueada. Ver
  [LOCKSCREEN.md](LOCKSCREEN.md).

### Para baixo (Controle + Busca)
- A partir do topo: Central de Controle (Wi-Fi, Bluetooth, brilho, modo privacidade).
- A partir do meio da homescreen: Busca.
- Distinção: gesto iniciado nos 40px do topo = Controle; abaixo disso, na homescreen = Busca.
- Fechar: swipe para cima em qualquer ponto, ou toque fora.

### Para esquerda / direita (Voltar / Avançar / Páginas)
- Voltar: gesto iniciado nos 24px da borda esquerda, em qualquer app.
  A tela anterior desliza junto com o dedo; soltar depois de 40% fecha a tela.
- Avançar: mesmo na borda direita, só se houver tela à frente.
- Na homescreen, esquerda/direita trocam de página. Na Home Indicator,
  esquerda/direita trocam de app recente sem abrir o Switcher.
- Conflito resolvido por origem: borda = navegação do sistema;
  meio da tela = conteúdo do app (ex.: carrossel). O app nunca rouba o gesto de borda.

### App Switcher
- Swipe para cima + segurar 300ms, ou swipe para cima e parar no meio.
- Cards lado a lado, fechar app com swipe para cima no card.
- Toque no card volta ao app. Swipe para baixo fecha o Switcher.

## 3. Regras de implementação

1. **Um gesto, uma ação.** O mesmo gesto não faz duas coisas em contextos diferentes, exceto Home Indicator (troca de app) vs. borda inferior (home) — distinguidos pela origem.
2. **Segue o dedo.** Toda transição acompanha o dedo em tempo real, com física de mola ao soltar. Nada de animação fixa que ignora o gesto.
3. **Sem beco sem saída.** Toda tela aberta por gesto fecha por gesto. Toda tela tem um caminho de volta.
4. **Acessibilidade.** Todo gesto tem alternativa: toque longo abre menu com a mesma ação em texto, e Configurações > Acessibilidade permite trocar gesto por botão.
5. **Sem conflito com widgets.** Widget responde a toque e toque longo; swipe sobre widget pertence à página (troca de página), não ao widget — exceto widgets com rolagem interna declarada (ex.: lista), que capturam o swipe vertical.

## 4. Homescreen — comportamento

- Páginas com swipe esquerda/direita, indicador de página (pontos) acima do dock.
- Dock fixo: 4 apps. Toque abre, swipe para cima no dock abre a gaveta de apps.
- Widgets dinâmicos (ver DESIGN_SYSTEM.md §8 e ui/homescreen): relógio, bateria, música, agenda.
  Widget nunca é estático: relógio atualiza a cada segundo, bateria lê o sistema,
  música mostra o que está tocando, agenda mostra o próximo compromisso.
- Toque longo em área vazia entra no modo edição (ícones balançam, widgets mostram alças).

## 5. O que testar no protótipo

- [ ] Swipe para cima fecha app e volta à homescreen
- [ ] Swipe para cima + segurar abre o Switcher
- [ ] Swipe para baixo do topo abre a gaveta de atalhos
- [ ] Swipe para baixo no meio da homescreen abre a Busca
- [ ] Swipe da borda esquerda volta
- [ ] Swipe na Home Indicator troca de app recente
- [ ] Swipe esquerda/direita troca de página da homescreen
- [ ] Toque longo abre menu / modo edição
- [ ] Widgets atualizam sem recarregar a tela
- [ ] Troca claro/escuro não quebra nenhum gesto

## 6. Gaveta de atalhos e notificações

A gaveta é um só painel, aberto de cima para baixo, com duas metades:
**atalhos em cima, notificações embaixo.** Não há Central de Controle
separada — os atalhos vivem na metade superior da gaveta.

### Abrir — dois jeitos, dois estados

| Gesto | Resultado |
|---|---|
| **Gesto simples para baixo** (swipe rápido a partir do topo) | Gaveta rápida: **1 linha com os 5 atalhos principais**, sem notificações |
| **Segurar e arrastar para baixo** (gesto lento, com o dedo grudado, a partir do topo) | Gaveta expandida: **2 linhas de 5 atalhos na metade superior** + **central de notificações completa na metade inferior** |

Distinção: gesto rápido (< 400ms) e curto = simples. Gesto lento
(> 450ms) ou longo (> 180px de arrasto) = segurar e arrastar.
A gaveta acompanha o dedo durante o arrasto — ela desce junto, não aparece de repente.

### Os 5 atalhos principais — alteráveis pelo usuário

- Os 5 da linha rápida são escolhidos pelo usuário, em
  **Editar atalhos** dentro da gaveta.
- No modo edição, tocar num atalho troca ele pelo próximo da lista
  de atalhos disponíveis (Wi-Fi, Bluetooth, Dados móveis, Lanterna,
  Não perturbe, Modo privacidade, Avião, Rotação, Economia, Localização).
- A escolha é do usuário e persiste. O sistema nunca reordena sozinho.
- A gaveta expandida mostra os 5 principais primeiro e depois os demais,
  em páginas de 10 (2 linhas × 5).

### Rolar dentro da gaveta expandida

| Onde o dedo está | Arrastar faz |
|---|---|
| **Metade superior** (atalhos) | Rola **horizontalmente** entre todas as páginas de atalhos |
| **Metade inferior** (notificações) | Rola **verticalmente** em todas as notificações |

O gesto é decidido pela metade onde começou: começou em cima, rola atalhos;
começou embaixo, rola notificações. Um não rouba o gesto do outro.

### Central de notificações completa

- **Arrastar e segurar o dedo a partir da metade superior para cima:**
  a gaveta vira a central de notificações completa — os atalhos recolhem
  e as notificações ocupam a tela toda, com rolagem vertical.
- Voltar: arrastar para baixo a partir do topo da central reabre os atalhos.

### Fechar

- **Arrastar o dedo do rodapé para cima:** fecha toda a gaveta, de qualquer estado.
  O rodapé é a barra de arrasto na base da gaveta, com o texto
  “Arraste para cima para fechar”.
- Também fecha: swipe para cima em qualquer ponto da gaveta rápida,
  ou toque fora da gaveta.
- Fechar nunca descarta notificações — elas continuam na central até o
  usuário limpar ou abrir cada uma.

## 7. Linha de RAM — consumo ao vivo, só no Recentes

- A linha de RAM **só aparece na tela de Apps Recentes** (não
  na homescreen): barra de preenchimento + texto
  (`2,4 GB / 8 GB · 30%`), no topo da tela de Recentes.
- Cor semântica: verde até 60%, azul de 60% a 85%, vermelho acima de 85%.
- A barra anima a cada mudança (350ms, curva de mola) — o usuário vê
  o consumo subir ao abrir apps e cair ao fechar.
- **Alívio imediato:** ao fechar um ou mais apps no Recentes
  (arrastar o card para cima), a memória é liberada **na hora** —
  o app sai da lista e a linha de RAM cai no mesmo instante.
- Regra do sistema: voltar para a homescreen ou trocar de app **não**
  fecha o app — ele continua em memória (e na RAM). Só fechar no
  Recentes libera. Isso é o comportamento esperado, e a linha de RAM
  deixa isso visível.

## 8. Margens seguras — testar no Android sem interferência

Problema: no Android, os gestos do sistema (voltar da borda e
Home/Recentes da base) disputam as mesmas bordas que os gestos do
Maze OS, e o sistema sempre vence na borda física. Para testar a
interface sem essa interferência, os gestos do Maze ativam dentro
de uma **margem interna** — uma banda afastada da borda do aparelho.

Presets (Ajustes › Margens seguras):

| Preset | Voltar | Recentes / Home |
|---|---|---|
| **Android** (padrão) | banda de 44px começando 28px da borda esquerda | navbar acima de 48px da base |
| iOS | banda de 44px começando 12px da borda esquerda | navbar acima de 34px da base |
| Desligado | borda esquerda, 36px (comportamento original) | navbar até a base |

- **Voltar:** com margens ligadas, o gesto começa dentro da banda
  (ex.: 28–72px da borda no Android) — fora do alcance do gesto de
  voltar do Android. A prévia com seta aparece dentro da banda.
- **Recentes:** o swipe para cima começa na navbar **acima** da
  margem inferior (ex.: acima de 48px da base no Android) — fora
  da zona do gesto Home do Android.
- **Guias visuais:** com as margens ligadas, duas zonas tracejadas
  azuis marcam as bandas ativas na tela (dá para desligar em
  Ajustes › Margens seguras › Mostrar zonas).
- No aparelho final com Maze OS nativo, as margens não existem —
  os gestos usam a borda física. Elas são só uma ferramenta de
  teste enquanto o sistema roda dentro do Android.
