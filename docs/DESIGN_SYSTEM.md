# Maze OS — Design System v0.2 Flat & Vivo

Referência visual: imagem do sistema de design enviada pelo usuário em 2026-12-04
(Foundations, Elevation, Controls, Navigation, Data Display, Feedback).
**v0.2 (2026-12-04): modernização — full flat, sem bordas, todo animado.**

O v0.1 era neumórfico (camadas com sombra e borda). O v0.2 é **flat**:
superfícies sólidas, separação por tom de fundo, espaçamento e tipografia —
**nenhum elemento usa borda fina, sombra ou relevo.** E o sistema é **vivo**:
tudo se move com propósito, tudo responde, nada fica parado.

## 1. Harmonia visual — escala de cinza

### Claro — Branco Gelo
| Token | Valor | Uso |
|---|---|---|
| `--maze-bg` | #F7F8F8 | fundo da tela |
| `--maze-surface` | #FFFFFF | bloco principal |
| `--maze-surface-2` | #E9ECEC | bloco secundário / campo |
| `--maze-surface-3` | #DDE1E1 | bloco terciário / pressionado |
| `--maze-ink` | #17181A | texto principal |
| `--maze-ink-2` | #5B5E63 | texto secundário |
| `--maze-accent` | #17181A | ação primária (preto, não cor) |

### Escuro — Cinza Quase Preto
| Token | Valor | Uso |
|---|---|---|
| `--maze-bg` | #111214 | fundo da tela |
| `--maze-surface` | #1D1F21 | bloco principal |
| `--maze-surface-2` | #2A2D2F | bloco secundário / campo |
| `--maze-surface-3` | #3A3E41 | bloco terciário / pressionado |
| `--maze-ink` | #F2F3F3 | texto principal |
| `--maze-ink-2` | #A2A6AA | texto secundário |
| `--maze-accent` | #F2F3F3 | ação primária (branco gelo) |

### Cores semânticas
| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `--maze-red` | #D92D20 | #F87171 | erro |
| `--maze-blue` | #2563EB | #60A5FA | concluído |
| `--maze-green` | #15803D | #4ADE80 | aprovação |

Regras: **cinza é a base. Cor só é semântica, e só em três casos:**
vermelho para erros, azul para concluídos e verde para aprovações.
Cor nunca é decoração; sempre acompanha texto ou ícone. Contraste mínimo 4.5:1.

## 2. Foundations — flat, sem bordas

**Regra de ouro do v0.2: nenhum elemento tem borda, sombra ou relevo.**
Separação visual vem de três coisas, e só delas:
1. **Tom de fundo** — blocos sólidos em `--maze-surface`, `-2` e `-3`.
2. **Espaçamento** — 8 / 12 / 16 / 24px entre blocos.
3. **Tipografia** — tamanho e peso, nunca cor.

- **Base** — fundo `--maze-bg`, plano.
- **Bloco** — `--maze-surface`, plano, radius 24px.
- **Bloco secundário** — `--maze-surface-2`, plano. Campos, listas, trilhas.
- **Pressionado** — `--maze-surface-3`, plano. É o estado de toque:
  o botão não afunda com sombra, ele **muda de tom** e encolhe 4%.

### Níveis (substituem a elevação)
Não há sombra, então não há Level 1–5 de elevação. Há **níveis de tom**:
- Nível 0: `--maze-bg` (tela)
- Nível 1: `--maze-surface` (cards, apps)
- Nível 2: `--maze-surface-2` (dentro de um card)
- Nível 3: `--maze-surface-3` (pressionado / selecionado)

### Radius Scale
4px · 8px · 12px · 16px · 24px
- Campos e chips: 8–12px
- Cards: 16–24px
- Botões primários: pill (999px)
- Ícones de app: 24px (squircle Maze)

### Iconography Rules
- Tamanhos: 16px / 20px / 24px
- Stroke weight: 2px, sempre
- Estilo: linha, sem preenchimento — só `--maze-ink`
- Ícones de app: glifo 2px sobre bloco sólido, radius 24px

## 3. Tipografia — original, free / open license

- **Display: Space Grotesk** (OFL) — títulos, relógio, números grandes.
- **Text / UI: Inter** (OFL) — corpo, botões, listas, configurações.

Escala (base 16px): Display 40/32px · Título 20px · Corpo 16px ·
Secundário 13px · Label 11px uppercase. Nunca mais que dois pesos por tela.

## 4. Motion — o sistema está vivo

O Maze OS não é uma tela estática. **Tudo se move, tudo responde.**

### Princípios
1. **Segue o dedo.** Transições de gesto acompanham o dedo em tempo real
   e terminam com física de mola (`cubic-bezier(.32,.72,.35,1)`).
2. **Entrada em cascata.** Listas e grades entram com stagger de 35ms
   por item, de baixo para cima, 450ms. Nada aparece de repente.
3. **Resposta imediata.** Toque = mudança instantânea: escala 0.96,
   tom mais escuro, sem esperar a ação terminar.
4. **Vivo sem tocar.** O sistema demonstra que está vivo sozinho:
   relógio ao vivo, ponto pulsante de “sistema ativo”, bateria e música
   atualizando, equalizador animado, notificações entrando com slide.
5. **Movimento com significado.** Animar só o que comunica: entrada,
   saída, progresso, estado, confirmação. Nada de enfeite que atrasa.

### Tabela de movimento
| Animação | Duração | Curva | Uso |
|---|---|---|---|
| Entrada de item (fadeUp) | 450ms | mola | apps, widgets, listas |
| Transição de página | 350ms | mola | homescreen, apps |
| Abertura de app / gaveta | 350ms | mola | overlays |
| Press (escala + tom) | 120ms | linear | qualquer toque |
| Pulso vivo | 1.6s loop | ease-in-out | ponto de sistema ativo |
| Equalizador | 0.9s loop | ease-in-out | música tocando |
| Toast | 220ms entrada | mola | feedback |
| Shimmer | 1.4s loop | linear | carregando / skeleton |
| Contador / relógio | 1s | — | tempo ao vivo |

### Acessibilidade de movimento
`prefers-reduced-motion: reduce` desliga todas as animações e transições.
O sistema continua 100% funcional, só parado.

## 5. Controls (flat)

- **Primary Button** — pill sólida `--maze-accent`, texto invertido.
  Pressionado: vira `--maze-surface-3` + escala 0.96. Disabled: opacidade 40%.
- **Text Field** — fundo sólido `--maze-surface-2`, radius 12px, sem borda.
  Foco: fundo `--maze-surface-3` + barra de 2px `--maze-accent` embaixo.
  Erro: fundo com tom vermelho suave + texto `--maze-red` + ícone.
- **Checkbox / Radio** — 20px, fundo `--maze-surface-2`, marcado =
  preenchido `--maze-accent` com check em `--maze-on-accent`.
- **Switch** — pill sólida `--maze-surface-2`, ON = `--maze-accent`,
  polegar sólido, desliza 200ms.
- **Slider** — trilha `--maze-surface-2`, preenchimento `--maze-accent`,
  polegar sólido 24px.
- **Spacing entre controles:** 16px. Entre seções: 24px.

## 6. Navigation

Ver `docs/GESTURES.md` — navegação é por gesto, não por botão.
Componentes: Tabs (aba ativa = bloco sólido), Breadcrumbs, Pagination
(número atual = pill sólida), 4-Step Process, Home Indicator (barra pill
que pulsa levemente ao trocar de app — o sistema responde ao gesto).

## 7. Data Display

- **Cards** — bloco sólido `--maze-surface`, radius 24px, sem borda/sombra.
- **List Items** — fundo `--maze-surface-2` ou alternado, sem divisória:
  separação por espaçamento, não por linha.
- **Badges** — pill sólida, 11px uppercase. Erro/concluído/aprovado
  usam as cores semânticas.
- **Avatars** — círculo sólido `--maze-surface-2`, sem borda.
- **Tooltip** — bloco sólido `--maze-surface-3`, texto 13px, fade + slide.
- **Table Header** — compacta, ordenação com seta animada (gira 180ms).

## 8. Feedback (animado)

- **Modal Confirmation** — bloco sólido, radius 24px, entrada com
  escala 0.94 → 1 + fade. Delete = pill `--maze-red`.
- **Toast Stack** — bloco sólido, entra deslizando de cima, empilha.
- **Alert Banner** — bloco `--maze-surface-2` com ícone, texto e ação.
- **Linear Progress** — trilha sólida, preenchimento animado.
- **Spinner** — arco 2px girando, sem cor.
- **Skeleton Rows** — barras sólidas com shimmer animado.
- **Empty State** — ícone grande em linha fina, título, ação primária,
  com leve flutuação (respiração) do ícone.

## 9. Ícones originais Maze — statusbar e sistema

Todos os ícones do Maze OS são **originais, desenhados para o Maze** —
não são cópias de ícones do iOS, do Android ou de pacotes de ícones.
Traço único de **2px**, grade 24×24, sem preenchimento, cantos arredondados.

### Statusbar
Relógio (círculo + ponteiros em “L”) · Rede móvel (4 barras crescentes) ·
5G · Wi-Fi (3 arcos + ponto) · Bluetooth (dois triângulos espelhados em “M”) ·
Bateria (retângulo arredondado + preenchimento por nível).
Só aparece o que está ativo.

### Ícones estruturais
Busca (lupa) · Ajustes (engrenagem 8 dentes) · Voltar (“<”) · Fechar (“X”) ·
Privacidade (escudo com losango) · Lanterna · Não perturbe (lua) · Avião ·
Localização (pino) · Rotação · Economia (relâmpago).

Arquivos-fonte em `ui/icons/` (SVG individuais) e embutidos no protótipo.

## 10. Regras que não se quebram

1. **Full flat: zero bordas, zero sombras, zero relevo.** Separação só por
   tom, espaçamento e tipografia.
2. Cinza é a base. Cor só semântica: vermelho erros, azul concluídos,
   verde aprovações.
3. Contraste mínimo 4.5:1 para texto, nos dois temas.
4. Toque mínimo 44px.
5. **Todo o sistema é animado e dinâmico:** entradas em cascata,
   respostas imediatas ao toque, indicadores vivos, e `prefers-reduced-motion`
   como única exceção.
6. Todo gesto tem alternativa por toque (acessibilidade).
7. Tema claro/escuro segue o sistema, com troca manual em Configurações.

## 10. Identidade Maze — original, minimalista ao extremo

O Maze OS não imita Android, iOS, One UI, HarmonyOS ou HyperOS.
A identidade vem de três marcas próprias:

1. **O glifo labirinto** — marca-símbolo do sistema (traço 2px,
   grade 24×24, como todos os ícones Maze). Ele é o indicador Home:
   no lugar da pílula genérica de outros sistemas, o labirinto
   respira na base da tela. É a assinatura do Maze, visível em
   todas as telas.
2. **Flat tonal** — sem bordas, sem sombras, sem relevo. A única
   separação é tom, espaçamento e tipografia. Nada de vidro
   fosco, nada de neumorfismo, nada de cards elevados.
3. **Movimento vivo** — o sistema respira, pulsa e responde ao
   dedo em tempo real. O movimento é a outra metade da identidade.

### Regra do texto mínimo
Informação textual só onde for necessária — e nada mais:
- **Atalhos de sistema na gaveta: sem nome.** Só o ícone, maior
  (28px). O nome existe apenas como `aria-label`, invisível.
- **Recentes totalmente limpo:** só a barra de RAM, os apps
  abertos (ícone + um traço fino de memória, sem nome e sem MB)
  e os itens de sistema. Sem título, sem contadores, sem instruções.
- **Widgets sem rótulo de seção:** o conteúdo fala por si
  (hora, %, música, compromisso). Sem "Agora", "Bateria", "Música".
- **Botões de ação sem texto quando o ícone basta:** editar
  (lápis), fechar e limpar (✕), trocar tema (lua).
- **Títulos de seção só onde orientam** (ex.: "Notificações",
  que separa atalhos de notificações). Controles keep rótulo
  curto apenas quando o ícone não explica sozinho.
- Nomes de apps sob os ícones na homescreen são necessários
  (reconhecimento) e ficam. Texto de conteúdo — mensagens,
  notificações, contatos, compromissos — fica, porque é o conteúdo.

## 11. Reformulação v0.4 — Glass & Calm (2026-12-04)

Reformulação completa a partir de 10 referências enviadas pelo
usuário (`workspace/user/files/1000002834_2_gy5b.jpg` a
`1000002843_11_mzwn.jpg`): folhas de ícones de vidro (NucleoApp,
Week 01 e 04), grade de ícones cinza sólidos, barras de navegação
em pílula preta, estudo CALM/KIT, tela SOFT/DAY e wireframes
cinza (web/mobile/dashboard/reunião).

### Ícones de vidro (a nova linguagem)
- Glifos em **camadas translúcidas sobrepostas** — forma sólida +
  eco translúcido + ponto de luz — em preto/branco/cinza.
- Desenhados do zero para o Maze, **na linguagem do vidro**, não
  copiados das folhas de referência e sem nenhum glifo do
  Material Design/Android.
- Ícones de apps: 15 glifos de vidro (Telefone, Mensagens,
  Navegador, Câmera, Arquivos, Store, Música, Notas, Calendário,
  Gravador, Email, Relógio, Calculadora, Ajustes, Contatos).
- Ícones de UI (Wi-Fi, Bluetooth, bateria, statusbar): continuam
  em traço 2px — são controles, não ícones de app.
- Os glifos flutuam direto sobre o fundo, sem contêiner quadrado:
  nada de tile branco/preto atrás do ícone.

### Paleta calma (quente, sem sair do cinza)
- Claro: marfim `#F5F1EA`, superfícies `#FCFAF5` / `#EAE3D6`,
  tinta `#1D1B17`. Escuro: `#151210`, `#201B16` / `#2C261E`.
- Acento calmo sálvia `#6B7F6E` (claro) / `#8FA393` (escuro),
  usado em interruptores ligados.
- Cores semânticas mantidas: vermelho erro, azul concluído,
  verde aprovação. Sem planos de fundo — tom liso do sistema.

### Navegação em pílula
- Dock é uma **pílula** na cor da tinta (escura no claro, clara
  no escuro), com os ícones de vidro dentro e sem rótulos.
- Indicador Home continua sendo o glifo labirinto do Maze.
- Widgets em superfícies abertas, sem caixas. Controles em
  pílula, toggles calmos, raios maiores (28/20/12), respiro
  generoso. Texto só onde necessário (regra §10).

### Reversão da paleta (2026-12-04, decisão do usuário)
- A paleta quente (marfim/areia/sálvia) **não foi pedida** e foi
  revertida: o sistema volta à escala de cinza original do Maze
  — claro `#F7F8F8` / `#FFFFFF` / `#EDEFF0`, tinta `#17181A`;
  escuro `#111214` / `#1B1D1F` / `#26292C`, tinta `#F2F3F3`.
- Os ícones de vidro em camadas translúcidas ficam (são
  originais e em tons de cinza). Os raios maiores e o dock em
  pílula ficam. Os rótulos dos ícones do launcher voltam a
  aparecer sob os ícones (grade e biblioteca; dock sem rótulo).
- Regra: paleta nova só entra com pedido explícito do usuário.

## 12. Paleta segura — senhas e dados criptografados
- Senhas, PIN e dados criptografados usam uma paleta **mais
  neutra que o resto do sistema**, em cinzas frios, para indicar
  sensação de segurança: claro `#E9ECEF` / `#F7F8F9` /
  `#DDE1E5`, tinta `#1F2429`; escuro `#0D0F12` / `#15181C` /
  `#20242A`, tinta `#E8EAED`.
- Aplica-se ao pinpad, aos campos de senha e ao cartão de
  Privacidade em Ajustes — e ao teclado quando ele está
  digitando num campo de senha (com a faixa "Seguro").
- Sem cor de destaque nesses contextos: só cinza neutro e, no
  máximo, o verde semântico de aprovação (ex.: check do rosto
  reconhecido).

## 13. Statusbar — cluster + popovers (v22, 2026-12-04)
- Relógio e ícones de sistema vivem **agrupados num só bloco**
  no topo esquerdo (`gap` de 10 px entre relógio, rede, bluetooth
  e bateria; a ilha de sensores não aparece na statusbar
  principal). O botão de energia fica na borda direita.
- **Bateria:** tocar no ícone abre um popover no topo com a carga
  atual, o estado (carregando / na bateria) e o tempo estimado de
  duração (no v18, usa `dischargingTime` da Battery API quando
  disponível; senão, uma estimativa por nível de carga).
- **Rede:** tocar no ícone abre o mesmo popover com a rede
  conectada (Wi-Fi), o tipo, o sinal e a **velocidade média**
  (no v18, via `navigator.connection` quando disponível; senão
  "não disponível neste ambiente").
- O popover fecha pelo "×", por toque fora dele, ou sozinho após
  6 s. Os botões não abrem a gaveta (o toque não propaga).

## 14. Atualização manual (v22, 2026-12-04)
- Ajustes tem uma opção **"Verificar atualização"** (em App
  instalado (PWA) › Atualizações, no v18): verifica se há versão
  nova do service worker e, havendo, mostra o cartão "Nova versão"
  / aplica a atualização recarregando. O cartão automático de nova
  versão continua existindo; o botão é o caminho manual.
- No protótipo local a verificação é simulada contra o marcador
  de versão (`protoVersion` vs `protoLatestVersion`, este último
  ajustável por `window.__mazeSetLatestVersion(v)` para teste).

## 15. Fontes, auditoria de tema e toques (v23, 2026-12-04)

- **Carregamento de fontes:** Space Grotesk e Inter carregam do
  Google Fonts CDN, mas o arquivo principal agora também tem
  `@font-face` local (`ui/homescreen/fonts/`, woff2) e TODAS as
  declarações `font-family` têm fallback
  (`"Space Grotesk", "Inter", system-ui, sans-serif`). Antes, as
  declarações sem fallback caíam para a fonte serifada do navegador
  quando a webfont falhava — era a causa do relógio da tela de
  bloqueio, do widget de relógio, do timer de Foco e do título de
  autenticação aparecerem em serif no S20.
- **Auditoria de tema:** o arquivo local ainda tinha a paleta
  quente Glass & Calm ATIVA (`--bg #F4EFE8`, `--accent #6B7F6E`
  sálvia, sombras quentes) — a reversão para a escala de cinza
  documentada antes só existia na build hospedada. Revertido no
  arquivo local em v23: claro `#F7F8F8` / escuro `#111214`,
  `--accent` = tinta, `--soft-sh: none`, amarelo da câmera
  (`#F5C518`) trocado por `#F4F6F6`, sombras quentes removidas
  (dock, gaveta, folhas, selo de rosto). Zero ocorrências restantes
  de `#F4EFE8`, `#6B7F6E` e `#F5C518` no arquivo principal.
- **Statusbar (atualização do §13):** layout esquerda/direita —
  relógio + ícones de notificações de app À ESQUERDA; todos os
  outros ícones de sistema (rede, Bluetooth, bateria, energia) À
  DIREITA; grupos aproximados (gap 8 px, laterais 16 px), sem
  espalhar. A statusbar é `position: absolute; top: 0` e não
  comprime nem desloca o conteúdo em nenhuma tela.
- **Alvos de toque:** botões "−" de remover widget de 24–26 px para
  **28 px**; demais alvos mínimos mantidos em ≥ 28 px onde seguro.

## §16 — Toasts, paleta completa e iconografia animada (v24, 2026-12-04)

### Toasts (referência `workspace/user/files/1000002980_13_5fkn.jpg`)
- Padrão de **3 s**; posição **centro inferior, próxima ao rodapé**
  (acima do dock, `bottom: calc(96px + safe-area)`); cartão arredondado
  (16 px) com ícone num quadrado suave à esquerda, título em negrito,
  subtítulo cinza e **X à direita**.
- O **X remove o toast na hora**, passando por cima do cooldown de 3 s
  (o temporizador é cancelado).
- Tipos e cores (fundo pálido no claro / tonalidade escura no escuro):
  - **neutral** (cinza, ícone info) — notificação padrão.
  - **blue** (azul, sino) — concluído.
  - **green** (verde, duplo check) — aprovado.
  - **yellow** (amarelo, triângulo) — alerta. **Amarelo para alerta é
    novo no sistema.**
  - **red** (vermelho, proibido) — erro ou ignorado/recusado.
- Assinatura preservada: `toast(msg)` e `toast(msg, kind)` continuam
  funcionando; `toast(msg, kind, sub)` aceita subtítulo. No protótipo,
  `toast(m, true)` continua sendo erro.
- Ícones novos em traço 2 px / 24×24: `i-info`, `i-bell`,
  `i-check-double`, `i-ban` (o triângulo `i-alert` passou a ser o de
  alerta amarelo).

### Paleta completa (v24) — ver §17 (v25)
- Base cinza Maze + semânticas: erro vermelho, concluído azul, aprovado
  verde, **alerta amarelo**. Os hexes das semânticas mudaram na v25 —
  a paleta padrão completa está em **§17** (abaixo).
- **Acento vermelho** das referências de agenda/relógio: botão
  "+ Evento", chevrons da agenda, pontos de evento no calendário,
  toggles de alarme e contagens.

### Widgets (referência `1000002982_14_5o97.jpg`)
- Cartões brancos (claro) com texto preto/cinza: widget de **Relógio**
  com data gigante (dia em Space Grotesk 44 px + dia da semana/mês) e
  faixa da semana (hoje em destaque); widget de **Clima** com faixa
  horária (esferas + temperatura); **Pilha inteligente** com mini
  calendário + agenda de hoje (hora + título + ponto colorido); widget
  de **Agenda** com "Hoje · 3 eventos".

### Iconografia (referência `1000002986_18_zqew.jpg` + vídeo de animação)
- Padrão do sistema: **ícones originais Maze, traço 2 px, grade
  24×24**, estilo de linha (como a prancha de referência: setas,
  componentes, música, abstratos, objetos).
- Estado atual (auditoria v24): os ícones de apps do arquivo principal
  seguem a linguagem **vidro** (48×48, formas translúcidas, da
  reformulação Glass & Calm — veredicto do Lucas sobre o conjunto
  ainda pendente); os ícones de UI novos (toasts, morph) já seguem o
  padrão de linha 2 px / 24×24. O redesenho completo dos 51 ícones de
  apps para o estilo de linha é decisão pendente do Lucas — não foi
  feito nesta rodada para não descartar uma linguagem aprovada.
- Wireframes de referência (`1000002988_19_qqjk.jpg`): blocos cinza
  hierárquicos (cartão de cabeçalho, pílulas, cartão grande com toggle,
  barra inferior com círculo central) — já é a linguagem de layout do
  Maze; nenhuma mudança estrutural derivada.

### Ícones que morpham (animação entre estados)
- Padrão: SVG inline com os dois estados desenhados; a classe alterna
  opacidade/escala/rotação com física de mola (`.34,1.56,.64,1`,
  ~350 ms). `<use>` não morpha (o CSS não atravessa o shadow DOM),
  por isso o morph é sempre inline.
- Implementado: **sol↔lua** (botão de tema do protótipo; tile de tema
  da gaveta no arquivo principal, via `setTheme`) e **play↔pause**
  (player de Música no arquivo principal, com pop de escala/rotação;
  widget de Música e app de Música no protótipo).

## §17 — Paleta padrão do sistema (v25, 2026-12-04)

Tokens CSS do sistema, nos dois arquivos (`index.html` e
`ui/homescreen/index.html`). A base continua **cinza neutro, sem matiz
quente**; os cinzas ad hoc (`#F7F8F8`, `#E7EAEA`, `#111214`,
`#1D1F21`…) foram substituídos pelos tokens abaixo.

### Escala de cinza (referência `workspace/user/files/1000002993_0_m9ua.jpg`, Light e Dark, ambas AAA Pass)

| Passo | Light | Dark |
|---|---|---|
| Base | `#FFFFFF` | `#000000` |
| 50 | `#FAFAFA` | `#0A0A0A` |
| 100 | `#F5F5F5` | `#171717` |
| 200 | `#E5E5E5` | `#262626` |
| 300 | `#D4D4D4` | `#373737` |
| 400 | `#A3A3A3` | `#525252` |
| 500 | `#737373` | `#8A8A8A` |
| 600 | `#525252` | `#A3A3A3` |
| 700 | `#404040` | `#D4D4D4` |
| 800 | `#262626` | `#E5E5E5` |
| 900 | `#171717` | `#F5F5F5` |
| 950 | `#0A0A0A` | `#FAFAFA` |

Tokens: `--g-base`, `--g-50` … `--g-950` (o valor vira por tema).
Mapeamento das superfícies: `--bg` = Base, `--bg-deep` = 200 (claro) /
50 (escuro), `--surface` = 50 / 100, `--surface-2` = 100 / 200,
`--surface-3` = 200 / 300, `--surface-4` = 300 / 400; texto `--ink` =
950, `--ink-2` = 600 (claro) / 700 (escuro), `--ink-3` = 500.
No arquivo principal os três blocos `:root` (v0.2, v0.6, v0.7) usam os
mesmos tokens; o último (v0.7) continua vencendo para as variáveis que
redefine (`--accent`, `--dock-bg`, `--tile-dark`).

### Cores de sistema (referência `workspace/user/files/1000002995_2_ln3c.jpg`, prancha "Colors")

- **Corporate `#008FEC`** (primário, `--corp`) — é o azul do sistema.
- **XP `#9013FE`** (secundário, `--xp`).
- **Warning `#FC4D64`** (`--warn-sys`) — erro / recusado.
- **Success `#3BD041`** (`--ok-sys`) — aprovado.
- **Attention `#F5AD38`** (`--att-sys`) — alerta.
- Cada uma com alphas 100/80/64/40/24 (`--corp-80`, `--corp-64`,
  `--corp-40`, `--corp-24`, idem para `--xp-*`, `--warn-sys-*`,
  `--ok-sys-*`, `--att-sys-*`).
- Mapeamento semântico vigente se mantém: **azul = concluído**
  (`--blue: var(--corp)`), **verde = aprovado**
  (`--green: var(--ok-sys)`), **amarelo = alerta**
  (`--warn: var(--att-sys)`), **vermelho = erro/recusado**
  (`--red: var(--warn-sys)`), com fundos pálidos `--blue-bg`,
  `--green-bg`, `--warn-bg`, `--red-bg`.
- Gradiente: `--grad-xp-corp: linear-gradient(90deg, #9013FE, #008FEC)`.

### Layers (prancha "Colors")

- Dark: basement `#10131A`, background `#141B20`, first `#1A212D`,
  second `#1D2736`, third `#212D3F` (`--ly-basement`, `--ly-bg`,
  `--ly-1`, `--ly-2`, `--ly-3`). O cartão escuro dos widgets de Clima
  e Timer usa `--ly-basement` (`#10131A`).
- Light: basement `#B8B8CC`, background `#E6E8EF`, first `#F6F7FB`,
  second `#F8F8FB`, third `#FFFFFF`.

### Typography (prancha "Colors")

- Text light `#F6F7FB` (`--text-light`), Text dark `#080808`
  (`--text-dark`).

### Additional (prancha "Colors")

- Light Yellow `#F0F77F`, Dark Orange `#E88D01`, Redish `#D63F3F`,
  Pink `#C9317C`, Violet `#6227E0`, Dark Blue `#2264E3`, Light Blue
  `#21B4E0`, Aquamarine `#21E0B7`, Dark Green `#13B820`, Gray
  `#6E6464` (`--c-lyellow`, `--c-dorange`, `--c-redish`, `--c-pink`,
  `--c-violet`, `--c-dblue`, `--c-lblue`, `--c-aqua`, `--c-dgreen`,
  `--c-gray`).

### Ressalvas da adoção

- Hexes ad hoc restantes no arquivo principal vivem em superfícies
  deliberadas (heróis de condição do Clima, gradientes de papel de
  parede e da Galeria, viewfinder da Câmera) e NÃO são superfícies de
  tema — não foram tocados.
- `meta theme-color`: claro `#FFFFFF`, escuro `#000000`.

## §18 — Componentes (v25, 2026-12-04)

Referência `workspace/user/files/1000002994_1_weqt.jpg` (claro e escuro).
Classes `.mz-*`, nos dois arquivos, com estados **vazio, marcado,
foco, desabilitado**. Showcase vivo em **Ajustes › Componentes**
(arquivo principal e protótipo).

- **Checkbox** (`.mz-check`): caixa 22 px, raio 6 px, borda 2 px
  `--g-400`; marcado = fundo Corporate + check branco; foco =
  anel `--corp-40` + sombra `--corp-24`; desabilitado = fundo
  `--surface-3`, opacidade .55.
- **Toggle / switch** (`.switch`): trilha `--surface-3` desligado;
  **ligado = Corporate `#008FEC`** com knob branco (era pílula
  escura — mudou pela prancha); foco = anel `--corp-40`;
  desabilitado = opacidade .45. Variante `.switch.red` continua
  vermelha (alarmes); o switch da marca d'água da Câmera não mudou.
- **Rádio** (`.mz-radio`): círculo 22 px; marcado = borda Corporate +
  ponto central Corporate; mesmo foco/desabilitado do checkbox.
- **Indicadores** (`.mz-ind`): ponto 8 px + rótulo; cor via
  `--ind` (padrão Corporate).
- **Avatares** (`.mz-avatar`): círculo 32 px, iniciais em Space
  Grotesk, fundo via `--av` (padrão Corporate; XP, Pink etc. no
  showcase).
- **Links** (`.mz-link`): texto Corporate com sublinhado
  `--corp-40`; variante `.mz-link.pill` (pílula com borda
  `--corp-64`, como na prancha).
- **Erros** (`.mz-error`): texto `--red` sobre `--red-bg`, pílula
  8 px.
- **Badges / selos "Hello"** (`.mz-badge`): pílula com rostinho
  (símbolo `i-smile`) num círculo colorido + texto; variantes
  `.b-xp`, `.b-warn`, `.b-ok`, `.b-att`, `.b-pink`, `.b-orange`,
  `.b-redish` (fundo `--*-24` da cor).

## §19 — Modelos de widget (v25, 2026-12-04)

### Timer (referência `workspace/user/files/1000002991_3_k5z0.jpg`)

- Novo widget `timer` (folha de widgets no arquivo principal;
  removível/restaurável pelo slot, como os demais).
- **Chips acima do cartão:** 5 / 10 / 20 mins; selecionado = fundo
  teal escuro `#143C4B` + texto ciano `#21B4E0`.
- **Cartão escuro** (`#10131A`, raio 28 px): à esquerda, rótulo
  "Timer", tempo gigante em Space Grotesk e botão **Stop** (pílula
  `#262626`); à direita, quadrado teal `#1A4556` com **anel de
  progresso ciano** (`#21B4E0`, trilha `rgba(246,247,251,.14)`) e
  botão circular preto no centro com **pausa/play que morpha**
  (`.morph-pp`, mesmo padrão do player de Música).
- Funcional: chip define a duração e zera; centro inicia/pausa;
  Stop zera; ao concluir, toast azul "Timer concluído" (+ beep no
  arquivo principal). O widget de Foco (25 min) continua existindo —
  é outro widget (concentração).

### Clima (referência `workspace/user/files/1000002990_5_2m3x.jpg`)

- Widget reestilizado para o modelo, nos dois arquivos (o app de
  Clima e a faixa da tela de bloqueio não mudaram).
- **Cartão escuro** (`#10131A`, raio 28 px, texto `#F6F7FB`):
  esfera translúcida da condição + cidade (negrito) + condição em
  caixa alta; **temperatura gigante**; máx/mín empilhados com setas
  (máx = seta vermelha `#FC4D64`, mín = seta azul `#21B4E0`).
- **Separador tracejado** e **faixa de 6 dias** (esferas
  translúcidas, como na referência de ícones de clima): cada dia é
  uma pílula com nome, esfera e máx; **o dia de hoje fica com fundo
  Corporate** (dia selecionado do modelo).
- A faixa horária antiga (5 entradas) saiu do widget — os dados
  horários continuam no app de Clima. A verificação v24 foi
  atualizada para o novo modelo (faixa de 6 dias).
