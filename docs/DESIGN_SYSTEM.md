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
