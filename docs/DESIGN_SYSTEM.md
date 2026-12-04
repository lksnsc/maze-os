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
Privacidade (escudo com losango) · Lanterna · Silêncio (lua) · Avião ·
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

## 13. Statusbar — grade única à direita + grupo da esquerda (v27, 2026-12-04)

Especificação final (substitui o §13 original e a atualização do §15).
A statusbar é `position: absolute; top: 0` e não comprime nem desloca
o conteúdo em nenhuma tela.

- **Esquerda — relógio + notificações de app, num só grupo compacto:**
  ponto vivo + relógio + ícones de notificações de app, sem caixinha
  separada em volta de cada ícone, espaçamento uniforme (3 px).
  - Ícones de notificação **na MESMA ALTURA do relógio** (2026-12-04,
    regra nova — a regra antiga, "30% menores", está REVOGADA).
    O glifo do ícone mede 1em, igual à altura da linha do relógio.
  - **Máximo 3 ícones visíveis** (apps distintos). Havendo mais de 3,
    aparece **"..."** (três pontos discretos, mesmo estilo) depois do
    terceiro — é só um indicador, não um quarto ícone. Tocar na área
    abre a gaveta/central de notificações com todas elas.
  - **Sincronização instantânea (2026-12-04):** ao dispensar uma
    notificação na gaveta, o ícone some da statusbar NA HORA — sem
    recarregar, sem trocar de tela. O caminho de dispensa chama a
    renderização da statusbar de forma síncrona.
  - **Cartão de instalação do PWA:** fica escondido enquanto qualquer
    overlay ou app estiver aberto (regra `:has()` no CSS) — ele não
    pode interceptar gestos do Recentes nem de outros overlays.
- **Direita — grade única de ícones de sistema, alinhamento perfeito
  à direita:** mesma medida (grade 24×24, traço 2 px), mesma linha de
  base, espaçamento uniforme (5 px), **bateria na extrema direita**.
  Ordem da esquerda para a direita na tela: outros, VPN, NFC, alarme,
  som/vibrar, bluetooth, wi-fi, rede móvel, bateria.
  (Da direita para a esquerda: bateria, rede móvel, wi-fi, bluetooth,
  som/vibrar, alarme, NFC, VPN, outros.)
  - Ícones condicionais só aparecem quando ativos/relevantes
    (bluetooth só quando ligado, NFC/VPN/alarme/som só quando ativos);
    a grade se mantém alinhada à direita e a bateria continua na
    extrema direita.
  - **Fora da statusbar:** a seta ">" solta e o botão de energia.
    Energia continua na tela de bloqueio, na gaveta e em Ajustes;
    volume continua no atalho "Volume" da gaveta.
  - O ícone de som/vibrar FICA, na posição indicada (some quando o
    modo é toque; vibrar = ícone de vibração, silencioso = mudo).
- **Símbolos novos** (traço 2 px, 24×24, sem preenchimento): `i-alarm`
  (relógio com sinos), `i-nfc`, `i-vpn`, `i-vibrate`, `i-mute`.
  **Bluetooth redesenhado** (v27): a runa antiga lia como ">" a 16 px;
  a nova tem espinha vertical + dois lobos + barra horizontal
  (`M17 8v32M17 8l16 16-16 16M33 24H17`, camada fantasma deslocada),
  conferida por screenshot ampliado — lê como Bluetooth.
- **Comportamentos preservados:** tocar na bateria abre o popover
  (carga, estado, tempo estimado — Battery API quando disponível);
  tocar na rede abre o mesmo popover (rede, banda, sinal, velocidade
  média — simulada no protótipo); tocar no relógio ou no Bluetooth
  abre a gaveta; bateria mostra o nível real; o popover fecha pelo
  "×", por toque fora dele ou sozinho após 6 s.
- **Estado:** `sbExtras = { nfc, vpn, alarme }` (alarme lê os alarmes
  ligados do app Relógio; NFC ainda não tem toggle de UI — o slot
  está ligado para quando o recurso existir). VPN/alarme refletem o
  último toggle, não são persistidos.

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
- **Statusbar (atualização do §13):** ver §13 (v27) — a especificação
  final substitui esta: grade única à direita com a ordem exata e a
  bateria na extrema direita; sem a seta ">" e sem o botão de energia.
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
  "+ Evento", chevrons da agenda, pontos de evento no calendário e
  toggles de alarme **viraram o primário Corporate na v27** (ver §20)
  — vermelho fica só para erro/recusado, como manda o mapeamento.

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
  `--ly-1`, `--ly-2`, `--ly-3`). **Os widgets de Clima e Timer NÃO
  usam mais `--ly-basement` desde a v27** — usam a superfície cinza
  padrão (`var(--surface)`, ver §20); as camadas escuras seguem
  válidas para outros fundos escuros deliberados.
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
foco, desabilitado**. Showcase vivo em **Ajustes › Componentes** até
2026-12-04 — **removido em 2026-12-04** por decisão do Lucas (a prancha
sai dos Ajustes; as classes `.mz-*` continuam como componentes do
design system, usadas por toda a interface).

- **Checkbox** (`.mz-check`): caixa 22 px, raio 6 px, borda 2 px
  `--g-400`; marcado = fundo Corporate + check branco; foco =
  anel `--corp-40` + sombra `--corp-24`; desabilitado = fundo
  `--surface-3`, opacidade .55.
- **Toggle / switch** (`.switch`): trilha `--surface-3` desligado;
  **ligado = Corporate `#008FEC`** com knob branco (era pílula
  escura — mudou pela prancha); foco = anel `--corp-40`;
  desabilitado = opacidade .45. **A variante `.switch.red` foi
  removida na v27** (ver §20): os toggles de alarme do Relógio
  usam o toggle padrão Corporate; o switch da marca d'água da
  Câmera já era o padrão.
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

## §19 — Modelos de widget (v25, revisado na v27, 2026-12-04)

**A v27 substitui o cartão escuro `#10131A` pela superfície cinza
padrão em TODOS os widgets (ver §20).** Os modelos abaixo valem com
as superfícies e medidas compactas da v27; o que a v25 descrevia
como "cartão escuro" agora é `var(--surface)` (claro `#FAFAFA` /
escuro `#262626`), com texto `var(--ink)`.

### Timer (referência `workspace/user/files/1000002991_3_k5z0.jpg`)

- Novo widget `timer` (folha de widgets no arquivo principal;
  removível/restaurável pelo slot, como os demais).
- **Chips acima do cartão:** 5 / 10 / 20 mins; selecionado = fundo
  `--blue-bg` + texto `--blue` (era teal escuro `#143C4B` + ciano
  `#21B4E0` — convergiu para o token do sistema).
- **Cartão em superfície cinza** (raio 20 px, v27): à esquerda, rótulo
  "Timer", tempo em Space Grotesk 28 px e botão **Stop** (pílula
  `var(--surface-3)`); à direita, quadrado `var(--surface-2)` com
  **anel de progresso azul-claro** (`--c-lblue`, trilha
  `var(--surface-3)`, 72 px) e botão circular no centro com
  **pausa/play que morpha** (`.morph-pp`, mesmo padrão do player
  de Música).
- Funcional: chip define a duração e zera; centro inicia/pausa;
  Stop zera; ao concluir, toast azul "Timer concluído" (+ beep no
  arquivo principal). O widget de Foco (25 min) continua existindo —
  é outro widget (concentração).

### Clima (referência `workspace/user/files/1000002990_5_2m3x.jpg`)

- Widget reestilizado para o modelo, nos dois arquivos (o app de
  Clima e a faixa da tela de bloqueio não mudaram).
- **Cartão em superfície cinza** (raio 20 px, v27): esfera translúcida
  da condição + cidade (negrito) + condição em caixa alta;
  **temperatura** em Space Grotesk 28 px; máx/mín empilhados com
  setas (máx = seta **âmbar** `--att-sys` — quente, NÃO vermelho;
  mín = seta **azul-claro** `--c-lblue`).
- **Separador tracejado** e **faixa de 6 dias** (esferas
  translúcidas, como na referência de ícones de clima): cada dia é
  uma pílula com nome, esfera e máx; **o dia de hoje fica com fundo
  Corporate** (dia selecionado do modelo).
- A faixa horária antiga (5 entradas) saiu do widget — os dados
  horários continuam no app de Clima. A verificação v24 foi
  atualizada para o novo modelo (faixa de 6 dias).

## §20 — Escala dos widgets, layout padrão e padronização total (v27, 2026-12-04)

Origem: print do S20 do usuário (`workspace/user/files/image_0_7_svtf.jpg`,
15:26) — três widgets pretos enormes empilhados tomando a tela inteira,
sem nenhum atalho na grade (só o dock), e a statusbar com os ícones
espalhados. A v27 corrige a escala, o layout padrão, a statusbar e
converge todo o design para os tokens únicos. Vale nos dois arquivos
(`index.html` e `ui/homescreen/index.html`).

### 20.1 Escala dos widgets — cartões compactos em cinza

**Regra:** cada widget é um cartão compacto que cabe junto com a grade
de atalhos, sem empurrar nada para fora da tela. Superfície cinza da
paleta padrão — claro `#F5F5F5`/`#FAFAFA`, escuro `#171717`/`#262626`
(`var(--surface)` / `var(--surface-2)`) — **nunca mais cartão preto
`#10131A` tomando a tela**. Cor só como destaque em elementos pequenos:
o ícone do sol, o dia selecionado, o anel de progresso, o chip
selecionado — nunca em blocos grandes.

Medidas compactas (arquivo principal):
- `.widgets`: gap 14 → 10 px, margin-bottom 18 → 12 px.
- `.widget`: padding 14×16 → 10×14 px, min-height 96 → 64 px.
- **Data (relógio):** hora `clamp(26px, 7.5cqw, 34px)` (era até 62 px),
  segundos 19 → 13 px; dia `44 → 26 px`, rótulo `13 → 11 px`;
  faixa da semana com gap 3 px e o dia atual em **Corporate** (era
  tile escuro). A linha `.date` ("Sexta-Feira, 4 De Dezembro") foi
  ocultada — redundante, a data já está no datenum.
- **Clima:** ícone 46 → 28 px, temperatura 46 → 28 px, cidade 16 →
  14 px, máx/mín 12 → 11 px; faixa de 6 dias com pílulas de 5 px de
  padding e esferas de 18 px; altura final ~126 px (era a tela toda).
- **Timer:** chips 13 → 12 px (padding 6×12 px, altura 28 px); tempo
  44 → 28 px; anel 132 → 72 px; botão Stop 14 → 12,5 px; altura final
  ~143 px.
- **Pilha inteligente, Agenda, Foco, Privacidade, Notas, Pacotes:**
  mesma redução proporcional (paddings 10×14 px, fontes 11–13 px,
  textarea de notas 62 → 44 px de altura, dia da agenda 38 → 28 px).

### 20.2 Layout padrão do launcher

- **No máximo UM widget por padrão: o de Data** (relógio + data).
  Clima e Timer continuam no catálogo do Espaço Maze para adicionar.
- **Oito atalhos de apps como de costume, grade 4×2** (nova opção
  "4 × 2", agora o padrão) + o dock com 4 ícones.
- **Remover um ícone de app deixa o espaço TOTALMENTE livre:** a
  grade reflui e outros atalhos ocupam o lugar — sem vão morto, sem
  posição guardada. (Detalhes e semântica por página em
  `docs/LAUNCHER.md` §8.)
- **O vão que guarda posição continua valendo SÓ para widget
  removido** (regra anterior, inalterada): o slot tem a altura exata
  do widget removido; tocar nele reabre o catálogo.
- Ressalva: na página 1 vale "no máximo um widget". Os widgets da
  página 2 (Foco, Privacidade, Notas) foram deixados como estavam —
  a regra do usuário e a queixa do print eram sobre a página 1;
  confirmar com o Lucas se a página 2 também deve ter no máximo um.

### 20.3 Statusbar final

Ver §13 (especificação completa): esquerda = relógio + até 3 ícones
de notificação na mesma altura do relógio + "..." quando houver mais;
direita = grade única com a ordem exata e a bateria na extrema direita;
fora da statusbar a seta ">" e o botão de energia.

### 20.4 Padronização total — convergências da v27

- **Token novo `--on-accent: #fff`** (texto/ícone sobre Corporate,
  XP e semânticas). Todos os `color: #fff` sobre superfícies de
  acento/semântica viraram `var(--on-accent)` (20 usos).
- **Botões primários:** `.btn.primary` e `.mini-btn.primary` agora
  são **Corporate** (`var(--corp)`) com texto `var(--on-accent)`
  (antes usavam `var(--tile-dark)`).
- **Relógio:** os 6 toggles `class="switch red"` viraram o toggle
  padrão Corporate; a variante CSS `.switch.red` foi **removida**.
  O anel do relógio (`.clock-ring.ring-fg`) passou de vermelho para
  Corporate.
- **Calendário:** chevrons de agenda (`var(--red)` → `var(--corp)`,
  22 → 18 px), pontos de evento (`.ev-dot`, vermelho → Corporate),
  botão "Adicionar evento" (`btn danger` → `btn primary`).
- **Agenda:** o ponto vermelho da aula das 19:00 virou âmbar
  (`.sa-dot.amber` = `--att-sys`, atenção, não erro).
- **Notificações:** pontos ganharam `.n-dot.amber` e `.n-dot.gray`
  (o cinza era invisível antes); chamada perdida passou de `dot:
  "red"` para `"amber"`; pacote recusado continua vermelho
  (recusado = erro, pelo mapeamento).
- **Toasts:** as tintas claras/escuras ad hoc viraram os tokens
  `--surface-2` / `--blue-bg` / `--green-bg` / `--warn-bg` /
  `--red-bg`; sombra `0 8px 24px rgba(0,0,0,.14)` removida
  (regra flat; `--soft-sh` já era `none`).
- **Teclado seguro:** cinzas ad hoc viraram tokens de cinza
  (container, faixa, teclas, teclas de função).
- **Hexes:** 504 → 447 ocorrências, 142 → 123 distintos no arquivo
  principal. Os restantes são definições de token ou exceções
  justificadas (ver §20.6).

### 20.5 Lista de conformidade por app/área (v27)

| Área / app | O que estava divergente | O que convergiu |
|---|---|---|
| Widgets (Data, Clima, Timer, Pilha, Agenda, Foco, Notas, Pacotes, Privacidade) | Cartões pretos `#10131A` gigantes, tipografia gigante, anel 132 px | Cartões compactos em `var(--surface)`, medidas da §20.1, cor só em acentos pequenos |
| Launcher (grade, biblioteca, Espaço Maze) | 9 apps na página 1 + 3 widgets enormes, sem atalhos visíveis | Padrão 4×2: 1 widget + 8 atalhos + dock; remoção de ícone reflui; remoção de widget guarda o vão |
| Statusbar | Ícones em caixinhas separadas, ">" solta, alto-falante e energia espalhados, BT lendo como ">" | Grade única à direita (§13), notificações na altura do relógio máx. 3 + "...", BT redesenhado |
| Relógio | Toggles rosa (`.switch.red`), anel vermelho | Toggle padrão Corporate; anel Corporate |
| Calendário | Botão "Adicionar evento" vermelho, chevrons vermelhos, pontos de evento vermelhos | Todos Corporate; vermelho só para erro |
| Agenda | Ponto vermelho em compromisso | Âmbar (`--att-sys`) |
| Telefone, Mensagens, Navegador, Câmera, Notas, Gravador, Arquivos, Maze Store, Música, Email, Calculadora, Ajustes | Usavam os tokens padrão; sem divergência de cor encontrada | Mantidos; componentes `.mz-*` nos dois temas |
| Câmera (viewfinder) | — | Exceção justificada (§20.6): viewfinder escuro fixo |
| Clima (app e heróis) | — | Exceção justificada (§20.6): heróis de condição |
| Galeria | — | Exceção justificada (§20.6): tratamentos de foto |
| Tela de bloqueio | — | Mantida exatamente como estava; só os elementos flat já aplicados |
| Gaveta, Recentes, biblioteca | — | Sem divergência de tema encontrada; ícones 2 px / 24×24 |
| Toasts, popovers, teclado, energia, volume | Tintas ad hoc, sombra no toast, cinzas ad hoc no teclado seguro | Tokens de superfície/semântica; sombra removida |
| Componentes `.mz-*` | `.switch.red` era variação local | Removida; todos os toggles são o padrão Corporate |

### 20.6 Exceções deliberadas justificadas (o padrão é zero exceções)

- **Papel de parede da tela de bloqueio** — gradiente
  (`#EBE0CB`, `#DCC9A8`, `#B79E78`, `#7E6B52`, `#241F16`): arte do
  papel de parede, não superfície de tema.
- **Viewfinder da Câmera** — gradiente e superfícies escuras fixas
  (`#C9CDD0`, `#767C80`, `#232628`, `#43484C`, `#565D61`, `#17181A`,
  `#141414`, `#000`, `#fff` do obturador/bandeja/rótulos, véu do
  flash): o visor é sempre escuro, nos dois temas.
- **Heróis de condição do Clima** (`#F5B84C`, `#E8843C`, `#8A7AB8`,
  `#B8A8D8`, `#7A5A8A`, `#C97A8A`, `#F2A88A`, `#F5D6B8`, `#C96A3C`,
  `#5B6B7A`, herói de neve `#E8EBEB`, herói noturno
  `#111214`/`#23262B`/`#0A0B0C`) e o cartão de detalhes noturno
  (`#111214`, `#EEF1F2`, `#9AA0A3`, `#C4C8C8` — variante escura
  fixa): cada condição tem sua arte; o noturno é escuro fixo.
- **Gradientes da Galeria** (`#E7EAEA`, `#C4C8C8`, `#282A2D`,
  `#17181A`, `#0A0B0C`, `#FFFFFF`): tratamentos de foto.
- **Seletor de papel de parede** — array `grads` (`#3a3f42`,
  `#121315`, `#e8eaea`, `#9aa0a3`, `#767c80`, `#565d61`): opções
  fixas de papel de parede escolhidas pelo usuário.
- **Efeitos do Clima** — chuva `#7FA8E8`, neve `#F4F6F6`: partículas
  climáticas, não superfícies de tema.
- **Cartão de notificação da tela de bloqueio** — superfície clara
  fixa (`rgba(247,248,248,.92)`, texto `#1D1F21`): legibilidade sobre
  o papel de parede, nos dois temas.
- **Opções de cor do relógio da tela de bloqueio** (`#F7F8F8` claro /
  `#767C80` cinza / `#241F16` escuro): opções fixas escolhidas pelo
  usuário.
- **Vermelho mantido (justificado):** RAM crítica, remover de pasta,
  `.btn.danger` (destrutivo), `.chip.red`, `.mz-error`, estados de
  erro do PIN/bloqueio, selos de contagem dos apps (convenção de
  contagem, não estado de erro), indicador "● Gravando…" (convenção
  universal de REC), selo SOS, ponto de pacote recusado e a legenda
  de Pacotes ("Vermelho — erro / assinatura inválida").
- **Sombras restantes:** só o quadro `.phone` do desktop (fora da UI
  do telefone) e o quadro da tela de bloqueio — ambos justificados;
  `--soft-sh` é `none` nas três definições.
- **Demais hexes restantes:** definições dos próprios tokens,
  preenchimentos `#fff` dentro de glifos SVG, `meta theme-color`
  (`#FFFFFF`/`#000000`), comentários/documentação e o fundo do body
  do desktop (`#DDE0E0`/`#060707`, fora do telefone).

### 20.7 Divergências do protótipo (`ui/homescreen/index.html`, v27)

Verificação do protótipo: 33/33 checks Playwright, zero pageerrors.
Diferenças em relação ao arquivo principal, com justificativa:

- **Bug de inicialização corrigido no protótipo:** a chamada
  `renderShortcuts(); renderNotifs();` vivia dentro de
  `openDrawer()` — `syncSbExtras()` nunca rodava no load, então os
  slots condicionais da statusbar só existiam depois de abrir a
  gaveta. Correção: `syncSbExtras()` chamado na inicialização.
  (Bug só do protótipo; o principal já sincronizava no load.)
- **Sem catálogo de widgets:** o protótipo não tem catálogo;
  `#lp-widgets` só mostra um toast de dica. Widgets ocultos por
  padrão (`wx`, `timer`, `batt`, `music`, `cal`) só voltam
  removendo a classe `gone` no HTML — não há caminho de UI para
  readicionar. Limitação documentada, não inventado catálogo.
- **`--on-accent` do protótipo inverte por tema,** diferente do
  principal (que usa `#fff` fixo). Texto sobre Corporate usa `#fff`
  direto no protótipo.
- **`hideApps` oculta o app também da biblioteca** (semântica
  pré-existente de "ocultar app", não de "remover da home"); o
  refluxo da home em si foi verificado.
- **N/A no protótipo:** widgets Foco/Privacidade/Notas/Pacotes,
  `.stack-card`, `.ev-dot`, `.btn.primary`, `.mini-btn.primary`,
  elemento `.date` no relógio; VPN/NFC sem estado (slots ocultos
  via `sbExtras`, prontos para uso futuro).
- **Observação pré-existente (não alterada):** o ícone do Navegador
  no dock renderiza como um círculo branco (detalhe do glifo usa
  `var(--bg)` branco sobre branco no dock).
- **Suíte de sons — divergências do protótipo (v27, 2026-12-04):**
  o principal usa `volState.mode` / `scState.dnd` /
  `setVolumeMode` / `setVolumeDnd`; o protótipo usa seu estado
  real (`volMode`, `SHORTCUTS dnd.on`, `setSoundProfile` /
  `setDndProto`) — mesmo comportamento, sem importar estruturas
  que não existem aqui. O atalho de som usa o ícone `i-vol`
  (o `i-volume` do principal não existe no protótipo). Linha
  principal da gaveta: `['wifi','bluetooth','soundmode','dnd',
  'data']` — o protótipo não tem atalho de tema; Lanterna saiu
  para a expandida e Dados ficou. Teclado: nenhuma mudança
  necessária — o `focusin` do protótipo já só casa
  `text/password/search/textarea`, então `type="time"` nunca
  abre o teclado. EQ → Música: o player do protótipo é
  simulado, então a integração é sincronização de estado
  (os sliders do Música refletem e escrevem em `soundState`),
  sem processamento de áudio real — o EQ tem efeito audível de
  fato só nas prévias da suíte. Verificação do protótipo:
  56/56 checks Playwright, zero pageerrors de JS (só 404
  `/favicon.ico`, pré-existente).

## §21 — Ambiente sonoro, gaveta e OGG (v27→v28, 2026-12-04)

### 21.1 Suíte de som — Ambiente sonoro (Ajustes › Ambiente sonoro, v28)

Ver `docs/NATIVE_APPS.md` §14 (especificação funcional completa).
Pontos de design system:

- **Componentes novos:** `.snd-prof` (3 cartões de perfil com
  ícone + rótulo + ponto de rádio `.snd-dot`; selecionado =
  ícone e ponto em Corporate), `.snd-pick` (linha do seletor com
  botão de prévia `.snd-play` e rádio `.snd-radio`; selecionado =
  rádio em Corporate; tocando = botão de prévia em Corporate com
  texto `var(--on-accent)`), `.snd-eq-band` (banda do equalizador:
  rótulo + slider + valor em dB), `.snd-time` (dois campos
  `type="time"`), `.snd-note` (texto de apoio 12,5 px,
  `var(--ink-3)`).
- **Símbolo novo:** `i-eq` (equalizador: 3 linhas verticais com
  bolas, traço 2 px, 24×24, sem preenchimento).
- **Tokens:** só tokens padrão — superfícies `var(--surface)` /
  `var(--surface-2)`, texto `var(--ink)` / `var(--ink-2)` /
  `var(--ink-3)`, Corporate para seleção, `var(--on-accent)` sobre
  Corporate. Zero hex ad hoc.
- **Estado único:** `soundState` (trilha, níveis, pulso, cena,
  EQ, áudio por app, aviso ao levantar) + `volState.mode` para o
  modo de som. A suíte, a central de som, a statusbar e a gaveta
  leem e escrevem o mesmo estado — nunca cópias.
- **Teclado:** campos `type="time"` não abrem o teclado Maze de
  texto (exclusão `time|date|datetime-local|month|week|color|
  number` no `focusin`/`focusout` do teclado).

### 21.2 Sons em OGG Vorbis

- Os 5 sons da suíte são **OGG Vorbis (q5)**, nomes simples em
  `ui/sounds/`: `tile.ogg` (30 s), `duotone.ogg` (2,4 s),
  `incoming.ogg` (1 s), `upscalling.ogg` (2 s), `alarm.ogg`
  (9,5 s). Durações exibidas nos seletores, conferidas por
  `ffprobe`.
- **Zero referências a .mp3** no cliente (`index.html`, `sw.js`) e
  nenhum .mp3 em `ui/sounds/`. Os MP3s originais continuam em
  `~/workspace/user/files/` (fora do projeto).
- O Service Worker precacheia os 5 OGGs (`CACHE = "maze-os-v27"`);
  como são binários, **não passam no push por snapshot** — upload
  manual pelo Lucas via web UI do GitHub (como os PNGs dos ícones).

### 21.3 Atalhos de som e Silêncio na gaveta

- **Cicloador de perfil:** def `soundmode` (tipo próprio, não
  `toggle`); `cycleSoundMode()` percorre Som → Vibrar → Silenciar
  → Som via `setVolumeMode`; `syncTiles()` troca o ícone
  (`#i-volume` / `#i-vibrate` / `#i-mute`), o rótulo do estado e o
  `aria-label` ("Som: Vibrar") a cada mudança — inclusive quando o
  perfil muda dentro da suíte (`setVolumeMode` chama `syncTiles`).
- **Silêncio:** o atalho usa `setVolumeDnd` (não atribuição direta),
  então o toggle da gaveta sincroniza com a suíte, a central de
  som, o interruptor da tela principal de Ajustes e o slot da
  lua na statusbar.
- **Long-press (~550 ms)** nos dois atalhos abre Ajustes › Ambiente
  sonoro (`openSoundSettings()`, mesmo padrão de
  `openLauncherSettings()`); soltar ou arrastar cancela; o toque
  simples é suprimido via `scSuppressClick` quando o long-press
  dispara.
- **Linha principal padrão:** Wi-Fi, Bluetooth, Som, Silêncio,
  Tema escuro (Modo avião e Lanterna saíram do padrão — continuam
  na expandida e voltam por "Editar atalhos").

### 21.4 Redesenho Maze da suíte (v28, 2026-12-04) — fim da taxonomia One UI

A suíte anterior copiava a taxonomia "Sons e vibração" da One UI
(mesmos nomes de seção, mesma ordem, mesmos links "Alterar" e o
rodapé "Procurando outra coisa?"). Foi redesenhada do zero com
vocabulário próprio Maze. **Nada foi removido — só organização,
nomes e visual mudaram.** Todos os element IDs, o estado
(`soundState`, `volState.mode` / `scState.dnd` no principal;
`soundState`, `volMode` no protótipo) e a lógica JS (handlers,
prévias OGG, EQ WebAudio) estão intactos.

- **Nome da suíte:** **Ambiente sonoro** (Ajustes › Ambiente
  sonoro). A linha da suíte em Ajustes e o botão de voltar do
  seletor usam o mesmo nome; o long-press dos atalhos de som e
  Silêncio da gaveta abre a suíte.
- **5 grupos, nesta ordem:**
  - **Trilha** — os 4 seletores de som (Toque, Notificação, Alarme,
    Sistema), cada um com prévia sonora (OGGs + tons do sistema
    sintetizados). Link do seletor: "Trocar".
  - **Palco** — os 5 sliders de nível (Sistema, Mídia, Alarme,
    Notificação, Toque) + **Áudio por app** (o som de mídia de um
    app sai por outro aparelho; seletor de saída Alto-falante /
    Fones Bluetooth).
  - **Pulso** — modo de som (Som / Vibrar / Silenciar) + Pulso ao
    tocar + padrões de pulso da chamada e da notificação + Pulso
    da interface + Força do pulso + Aviso ao levantar.
  - **Cena** — Silêncio (liga/desliga) + Horário automático +
    horário de início/fim + dias (Todos os dias / Dias úteis /
    Fins de semana) + Quem atravessa a cena (Chamadas de
    favoritos, Mensagens de favoritos, Alarmes sempre tocam) +
    nota do que fica silenciado.
  - **Afinação** — equalizador de 5 bandas (60 Hz, 230 Hz, 910 Hz,
    3,6 kHz, 14 kHz) + presets (Normal, Graves, Agudos, Voz, Ao
    vivo) + Reforço de graves, Som 3D e Normalização de nível.
- **Central de som** (ex-"Central de volume"): título **Nível de
  som**, slider "Nível do sistema", atalho da gaveta "Nível de
  som", linha "Nível de mídia" em Ajustes (card **Áudio**).
- **Regra de nomes originais Maze:** a suíte usa só vocabulário
  próprio (trilha, palco, pulso, cena, afinação, silêncio,
  nível). Nomes de seção, item ou rótulo de outro sistema são
  vetados — não se traduz o nome alheio, cria-se um nome Maze.
- **Nomes vetados (grep = 0 ocorrências de texto visível nos dois
  arquivos):** "Perfil de som", "Sons", "Volume", "Vibração",
  "Não perturbar", "Não perturbe", "Qualidade sonora e efeitos",
  "Som do aplicativo separado", "Procurando outra coisa?",
  "Sons do sistema", "Som e vibração", "Volume de mídia",
  "Central de volume", "Alterar" (como link de seletor).
  Identificadores internos de JS (`setVolumeMode`,
  `setVolumeDnd`, `#set-open-sound`, `volState`, `soundState`,
  `VIB_PATTERNS`, `sndDnd*`, `sndVol*`, `sndEq*`) **podem**
  ficar — só o texto visível é vetado.
- **Visual:** componentes `.mz-*` / `.snd-*` existentes, flat
  total, escala de cinza, acento Corporate (`#008FEC`) na
  seleção — nada do estilo de cartão da One UI.
- **Verificação (v28):** `node --check` OK nos 3 blocos
  `<script>`; Playwright headless (390×844 e 1080×2400, nos dois
  arquivos, via HTTP local): 74/76 checks PASS diretos + 2
  confirmados em probe de acompanhamento (troca de modo no
  arquivo principal); 0 pageerrors; prévia OGG requisitada
  (`duotone.ogg`); sliders, toggles, presets de EQ e Silêncio
  funcionais. Capturas em
  `~/workspace/maze-verify/shots-sound/`.

## 22. v30 — Toasts só por prioridade, Controle Administrativo, energia refinada e 1 widget por página

### 22.1 Toast é recurso de sistema: só dispara por prioridade

Toast NÃO é confirmação de rotina. Ele só aparece em quatro casos:

- **(a) Erros e falhas** — a ação não aconteceu e o usuário precisa saber
  (ex.: expressão inválida, assinatura inválida, campo obrigatório vazio,
  modo avião bloqueando Wi-Fi/Bluetooth, layout travado).
- **(b) Eventos de segurança** — falha de autenticação, bloqueio por
  tentativas, senha-mestre/PIN/senha alterados, biometria cadastrada ou
  removida, emergência acionada.
- **(c) Alertas que exigem atenção** — bateria baixa, armazenamento
  cheio, atualização disponível, limite atingido (ex.: linha principal
  da gaveta cheia), timer/temporizador concluído (o aparelho chamando
  o usuário, não o contrário).
- **(d) Conclusão de operações longas ou críticas** — atualização do
  sistema instalada, backup concluído.

**Nunca** há toast para ação rotineira: desbloqueio, foto/vídeo tirados,
ajuste aplicado, modo de som/Silêncio alterado, widget ou atalho
adicionado/removido, volume alterado, app aberto/fechado/alternado,
mensagem enviada, contato salvo — o sucesso rotineiro é silencioso e a
própria interface mostra o estado (linha de status, botão, lista).
Formato inalterado: 3 s, centro inferior, X fecha na hora; azul =
concluído, verde = aprovado, amarelo = alerta, vermelho = erro/recusado.

Aplicado nos dois arquivos (`index.html` e `ui/homescreen/index.html`):
145 toasts de rotina removidos (64 no principal, 81 no protótipo) e 66
de prioridade mantidos (33 em cada). As remoções foram auditadas uma a
uma por mensagem; os casos especiais (toast como corpo de `if` sem
chaves ou de arrow function) viraram bloco vazio `{}` para não deixar
condicional pendurado — o ramo do modo avião no arquivo principal foi
removido por completo (o toggle e a sincronização acontecem fora dele).
`node --check` OK nos 3 blocos de script e re-auditoria sem
condicionais pendurados restantes.

### 22.2 Controle Administrativo (janela única de autorização)

Toda ação administrativa ou de segurança passa por UMA janela suspensa
— conceito inspirado no UAC, desenho 100% Maze (flat, tokens padrão,
Space Grotesk + Inter, ícones 2 px/24×24):

- Ao tentar a ação, a janela surge centrada e o ambiente inteiro fica
  desfocado (backdrop blur + escurecimento, o mesmo ambiente do menu
  de energia).
- A janela nomeia o que está sendo autorizado ("Alterar Biometria",
  "Alterar bloqueio de tela", "Confirmar pagamento", "Desbloquear
  /secure") e pede a senha vigente: a Senha-mestre quando definida;
  sem ela, a senha alfanumérica (regra atual mantida). Campo seguro,
  com o teclado seguro em paleta neutra.
- Senha certa → a janela fecha e a ação executa. Cancelar → fecha e a
  ação é abortada. Senha errada → erro dentro da própria janela, sem
  fechar; cada abertura da janela tem seu próprio contador (3 erros
  bloqueiam novas tentativas por 15 s, com a contagem regressiva
  mostrada na mensagem de erro dentro da janela).
- Portões migrados: Ajustes › Biometria, Ajustes › Bloqueio de tela e
  portão de pagamentos. Implementação: `window.__mazeAdminControl`
  (arquivo principal) / `adminControl` (protótipo), com
  `__mazeVerifyMaster` / `verifyMasterPassword` como wrapper do
  pagamento (sem senha-mestre definida não há portão de pagamento — a
  compra segue direta, como antes). A vista inline de senha em Ajustes
  (`#setGateView` / `#set-gate-view`) foi aposentada. O desbloqueio de
  desenvolvedor do /secure usa a mesma janela como ponto de entrada de
  interface (ação "Desbloquear /secure"); o desbloqueio em si continua
  sendo a ferramenta de sistema `maze-secure` da Fase 3 (ver
  `docs/PRIVACY_SECURITY.md`) — não há botão de /secure neste
  protótipo.

### 22.3 Interface de energia — cores do botão e fechamento

- Botão **preto** em repouso (segurar 1 s desliga). Segurando além de
  1 s, o botão faz transição **suave de preto para verde** conforme o
  gesto se aproxima do reinício (5 s), junto com o anel de progresso:
  interpolação `#0A0A0A → #3BD041` (verde do sistema) entre 1 s e 5 s.
- **5 toques** ativam a emergência: o botão fica **vermelho**
  (`#FC4D64`, visível por 600 ms) e abre o SOS com contagem de
  **5 s** até discar o 190 (simulação) — o botão Encerrar/Cancelar
  interrompe a contagem e cancela, voltando à tela de bloqueio com o
  esmaecimento de 3 s. Ao fim da contagem a chamada simulada disca
  sozinha; o botão volta a permitir encerrar/rediscar.
- Voltar à tela de bloqueio: soltar o botão antes de 1 s conta um
  toque da sequência de emergência; se o 5º toque não vier dentro da
  janela (1,5 s no principal, 2,2 s no protótipo), a sequência é
  abandonada e a janela fecha com **cooldown de 3 s** e esmaecimento
  suave (a tela de bloqueio já aparece por baixo e o menu se dissolve
  sobre ela; `prefers-reduced-motion` encurta o fade). **Tocar em área
  vazia fecha imediatamente**, sem cooldown e sem esmaecimento. A
  inatividade (6 s no principal, 8 s no protótipo) fecha com o
  esmaecimento de 3 s.

### 22.4 Launcher — no máximo 1 widget por página, nas duas páginas

A regra vale para as DUAS páginas: página 1 abre com o widget de
relógio/data; página 2 abre com o widget de **Foco** como seu único
widget padrão. Privacidade, Notas e os demais ficam no catálogo do
Espaço Maze, de onde podem ser adicionados de volta (mesmo
comportamento dos widgets Clima e Timer na página 1). A grade de
atalhos da página 2 continua como está (9 apps + dock) e os widgets
seguem compactos e em cinza. No protótipo a regra já valia (só há uma
página inicial; a página 2 dele é a Mídia, com 1 cartão estático).

## §23 — Ajuste de tela cheia em todo o sistema (v28, 2026-12-04)

Origem: prints do S20 do usuário (1080×2400, 20:9) — a tela inicial
não preenchia a altura (widget + 8 atalhos só na metade de cima,
~1750 px de vazio no meio) — e o pedido estendido: "TODO O SISTEMA
ajustado perfeitamente à minha tela. Não quero mais ver folga em
lugar nenhum."

Regra geral: **cada tela ocupa 100dvh e distribui o conteúdo por
toda a altura**. Onde o conteúdo é curto, o espaçamento cresce para
preencher (coluna flex com distribuição / grade com linhas
flexíveis); onde é longo, a rolagem interna continua funcionando —
os valores de distribuição voltam a empilhar do topo quando o
conteúdo transborda (medido no Chromium do harness: o primeiro item
continua no topo e a rolagem alcança tudo; nada é cortado). A
statusbar continua SOBRE o conteúdo, sem reservar espaço, e os
gestos não mudam. Arquivos: `index.html` e `ui/homescreen/index.html`
(bloco "AJUSTE DE TELA CHEIA" no fim do `<style>` de cada um).

O que muda por tipo de tela (arquivo principal):

- **Tela inicial (páginas 1, 2 e mídia):** `.page` vira coluna
  flex; `.apps` cresce (`flex: 1 0 auto`) e as linhas se distribuem
  (`align-content: space-evenly`) — widget no topo, atalhos no meio,
  pagebar + dock no rodapé. Medido: gap abaixo dos atalhos de
  1756 px → 12 px em 1080×2400; 334 px → 8 px em 390×844 (págs. 1 e 2).
- **Telas de app (`.app-body`, inclui Ajustes e todas as seções,
  ex. Ambiente sonoro):** coluna flex com `justify-content:
  space-between` — primeiro bloco no topo, último no rodapé.
  Medido: Relógio 1678 px → 44 px; Calculadora 1635 px → 58 px;
  Calendário 1474 px → 58 px (1080×2400). Listas longas (Ajustes,
  Ambiente sonoro) continuam rolando; rolagem até o fim verificada.
- **Calculadora e Telefone:** a grade principal cresce
  (`.calc-grid` / `.dial-grid` com `flex: 1` + `align-content:
  space-evenly`) — o teclado preenche a tela como num app real.
- **Biblioteca:** as duas categorias crescem e distribuem os
  atalhos dentro do próprio cartão. Medido: 1647 px → 96 px
  (1080×2400; o resto é o padding inferior de 90 px do rodapé).
- **Gaveta expandida/completa:** as notificações se distribuem
  pela altura livre (`.notif-list` com `justify-content:
  space-between`). A gaveta rápida continua sendo um cartão
  compacto no topo, por desenho. (Regra aplicada; a comprovação
  renderizada da gaveta expandida no arquivo principal ficou
  pendente — o gesto sintético do harness não abriu a gaveta na
  rodada de verificação; ver `docs/VERIFICATION.md`.)
- **Busca:** os resultados preenchem a altura livre e se
  distribuem por ela (`.search-results` com `flex: 1` +
  `space-between`).
- **Recentes:** os cartões crescem com a altura da tela
  (`.recents-track`: `min(480px, 66cqh)` → `min(680px, 72cqh)`).
  Medido com 0 apps: faixa 608 px (390×844) e 680 px (1080×2400).
  O layout continua centralizado por desenho; em 1080×2400 ainda
  resta vazio simétrico acima/abaixo do carrossel (~800 px) —
  PARCIAL, a decidir com o usuário se quer cartões ainda maiores.
- **Autenticação da tela de bloqueio (PIN/senha):** `.lock-auth`
  distribui (`space-evenly`) — cabeçalho no topo, teclado no meio,
  cancelar no rodapé. Medido em 1080×2400: cabeça 531–643,
  teclado 1158–1318, cancelar 1833–1869.

O que NÃO muda (por desenho, documentado aqui para não reabrir):

- **Tela de bloqueio:** estrutura intacta — o papel de parede
  cobre a tela inteira e relógio/cartões/atalhos ficam ancorados em
  cima e embaixo (referência iOS aprovada). Medido: gap 14 px nas
  duas resoluções. O "vazio" do meio é o papel de parede, não folga.
- **Modais centralizados** (menu de energia, central de som, UAC,
  sheets, Espaço Maze): o fundo desfocado preenche a tela e o
  cartão fica centrado por desenho. Central de som verificada
  aberta (painel 1025–1375 em 1080×2400).
- **Protótipo (`ui/homescreen/index.html`):** mesma regra dentro da
  moldura do aparelho (100dvh em telas ≤520 px; 932 px na moldura de
  desktop). Páginas com `.grid` flexível, `#appview .body` com
  `space-between`, gaveta com notificações distribuídas e switcher
  (Recentes) com cartões de 360 px (antes 220 px). Medido: home p1
  264 px → 8 px; gaveta com gap 0; notificações com gap 8 px.

Observação registrada na verificação (não é bug): o elemento
"TECLADO SEGURO" (`#kbSecureBar`, `display: flex` no DOM) existe
logo após o desbloqueio, mas o teclado inteiro está fora da tela
(`translateY(106%)`, `aria-hidden="true"`, topo 2405 px num
aparelho de 2400 px) — nada dele é visível. Não redesenhar por
conta disso.

## §24 — Atualização do sistema e fim da identidade PWA (v28, 2026-12-04)

- **Navegador removido do protótipo** (decisão do Lucas, 2026-12-04):
  sai do launcher, do dock, da biblioteca, da busca, da tela do app e
  dos ícones — nos dois arquivos. Os símbolos `i-globe` (arquivo
  principal) e `i-browser` (protótipo) foram removidos; a linha da VPN
  em Ajustes passou a usar `i-shield`. O SO não tem navegador nem canal
  web.
- **Prancha Componentes removida dos Ajustes** (2026-12-04): o cartão
  "Componentes" e o handler do toggle de demonstração saíram dos dois
  arquivos. As classes `.mz-*` continuam (§18).
- **Novo app "Atualização do sistema"** (ver `docs/NATIVE_APPS.md`):
  ocupa o lugar do Navegador na página 1 e no dock. Tela com versão
  atual, nova versão, tamanho, status do download e botão "Reiniciar
  para instalar" → Maze Recovery → "Aplicar atualização" (pacotes de
  `/user/updates/`) → "Reiniciar sistema". Simulação no protótipo:
  download simulado, versão não avança de fato.
- **Identidade PWA removida dos textos visíveis:** nada de "PWA",
  "aplicativo web", "instalar aplicativo", "adicionar à tela inicial",
  cartão de instalação ou qualquer texto que apresente isto como web
  app. A experiência se apresenta simplesmente como o Maze OS. O
  mecanismo de atualização continua funcionando (verificação de versão,
  cartão de nova versão, botão "Verificar atualização" em Ajustes ›
  Atualização do sistema e no app). `manifest.webmanifest` e `sw.js`
  NÃO foram tocados — são o canal de desenvolvimento/teste, não parte
  do SO.
