# Maze OS — Apps Nativos v0.1

Decisão do usuário (2026-12-04): a suíte Maze é **nativa e totalmente
integrada ao sistema** — nada de webview disfarçada de app, nada de app
que depende de nuvem para funcionar. Cada app é um pacote `.mzp`,
com manifesto, permissões declaradas e sandbox próprio.

Regra de integração: todo app fala com o sistema **só** via Maze SDK,
Maze IPC e serviços de sistema. Nenhum app acessa HAL, kernel ou outro
app diretamente. App que precisa de outro app pede ao sistema
(ex.: Telefone pede um contato ao Contatos via IPC, nunca lendo o banco).

Ícones: cada app tem ícone próprio, feito sob medida, em `ui/icons/apps/`.
Ver `docs/DESIGN_SYSTEM.md` §9 e a seção “Ícones” no fim deste documento.

## 1. Telefone — `studio.nsc.maze.phone`

- Discador completo: teclado, busca rápida, últimos números, favoritar.
- Atalho para **Contatos** dentro do discador.
- **Gerenciamento completo de contatos:** criar, editar, excluir,
  agrupar, importar/exportar local (vCard, só local), foto, aniversário,
  notas. Sem sincronização em nuvem por padrão.
- Chamadas via HAL de rádio. Histórico local, criptografado.
- Bloqueio de números e silenciamento de desconhecidos.
- Permissões: `phone`, `contacts`. Sem `network`.
- Integração: Contatos (IPC), Histórico, Modo privacidade (corta microfone).

## 2. Mensagens — `studio.nsc.maze.messages`

- **SMS** (via rádio), **RCS** (quando a operadora suportar, sem conta Google)
  e **chat ao vivo / socket** Maze (mensagens entre aparelhos Maze na mesma
  rede local ou via servidor Maze opt-in — nunca por padrão).
- Conversas, grupos, mídia local, reações, busca, arquivar, bloquear.
- Entrega e leitura só entre participantes; nada passa por analytics.
- Permissões: `sms`, `contacts`, `network` (só para RCS/chat, com aviso claro).
- Integração: Contatos, Notificações, Compartilhar de outros apps.

## 3. Navegador — `studio.nsc.maze.browser` — **REMOVIDO da suíte (2026-12-04)**

Decisão do Lucas (2026-12-04): **o Maze OS não tem navegador.**
Sem navegador, sem PWA, sem GitHub, sem Chrome dentro do SO — o SO
não tem canal web. O build PWA/GitHub Pages é só o protótipo de
desenvolvimento/teste, não parte do SO.

O que sai com ele: abas, extensões, adblock, VPN integrada e
downloads via navegador. Rede continua existindo no sistema (updates
do sistema, Maze Store, RCS/chat, Email), mas nenhum app de
navegação web faz parte da suíte. A numeração das seções seguintes
foi mantida para não quebrar referências.

Nota de regressão: a Fase 3 testou 14 apps incluindo o Navegador;
o gate de regressão (`tests/phase3-all.sh`) mantém o Navegador como
fixture de regressão até a suíte ser re-testada sem ele. O ponto de
extensão `blocklist` do exemplo de componentização era do Navegador
— ver a seção "Componentização e extensões".

## 4. Câmera — `studio.nsc.maze.camera`

- Modos: **foto, vídeo, retrato, macro e Pro**.
- **Fullscreen total, navegação estudada do iPhone (iOS 26):**
  visor ocupa a tela inteira, sem cabeçalho; modos em carrossel
  rolável acima do obturador (Foto e Vídeo em destaque, demais
  por deslize); pílulas de zoom 0,5×/1×/2×/5×; obturador branco
  (vermelho em Vídeo/Câmera Lenta); miniatura da última captura
  à esquerda (abre a Galeria) e alternar câmera à direita;
  toque no visor foca (quadro + AE/AF bloqueado no toque longo);
  deslize ↔ no visor troca o modo; deslize ↑ ou o botão de
  controles abre a bandeja de ajustes (Flash, Live, Temporizador,
  Proporção, Filtros, Exposição, Grade); rajada no toque longo
  do obturador; vídeo rápido ao arrastar o obturador. Fechar é
  pelo gesto de voltar. Identidade Maze: cinza e branco, sem
  copiar os glifos da Apple.
- Formatos: JPEG, HEIF, RAW (Pro), MP4 / HEVC para vídeo. Troca de formato
  no app, sem sair da câmera.
- **Watermarks do sistema:** marca Maze opcional (modelo, data, local só
  com permissão de localização ativa — nunca embutida sem aviso).
- **Ajuste fino de foco, zoom e abertura da lente** no modo Pro,
  com foco manual, ISO, velocidade, balanço de branco e histograma.
- Captura via HAL de câmera + ISP do SoC. Nada sobe para nuvem.
- Permissões: `camera`, `microphone` (só vídeo), `location_precise` (só se o usuário ligar o watermark com local).
- Integração: Galeria/Arquivos, Compartilhar, Modo privacidade (indicador sempre visível quando a câmera está em uso).

## 5. Calendário — `studio.nsc.maze.calendar`

- Completo: dia, semana, mês, agenda; eventos, lembretes, repetição,
  convidados locais, feriados (pacote local, sem conta).
- Criação por voz/texto, arrastar para mover, busca.
- Tudo local por padrão. Sincronização só opt-in, com servidor escolhido pelo usuário.
- Permissões: nenhuma por padrão (só `notifications` para lembretes).
- Integração: Notificações, Widgets (próximo compromisso), Relógio (alarmes).
- **Redesenho v24 (referências `1000002983_15_agn6.jpg` e `1000002984_16_872f.jpg`):** grade mensal com navegação ‹ › (mês atual + anteriores/próximos), hoje em destaque, pontos vermelhos nos dias com eventos; agenda com **dias gigantes verticais** (número em Space Grotesk 38 px) + "Próximo compromisso" + horário + título + chevron vermelho; botão **"+ Evento" vermelho** (foca o formulário); novo evento entra na agenda e marca o ponto na grade.

## 6. Bloco de notas — `studio.nsc.maze.notes`

- Completo: notas, listas, desenhos simples, áudio anexado, busca em texto,
  pastas, fixar, lixeira com restauração.
- Tudo local e criptografado. Exportação local (texto/markdown).
- Permissões: nenhuma por padrão; `microphone` só ao gravar áudio na nota.
- Integração: Compartilhar (recebe texto de qualquer app), Widgets.

## 7. Gravador de voz — `studio.nsc.maze.recorder`

- Completo: gravar, pausar, retomar, marcar trechos, renomear, cortar,
  compartilhar local, transcrição **no aparelho** (quando o modelo local existir).
- Formatos: WAV, AAC, OPUS. Qualidade configurável.
- Indicador de gravação sempre visível; nada grava em segundo plano sem aviso.
- Permissões: `microphone`, `storage_shared` (só para exportar).
- Integração: Notas (anexar gravação), Arquivos.

## 8. Gerenciador de arquivos — `studio.nsc.maze.files`

- Navegação completa, busca, seleção múltipla, mover/copiar/renomear,
  pastas, favoritos, armazenamento interno + OTG.
- **Suporte a ZIP e RAR:** abrir, extrair e criar ZIP; extrair RAR
  (criação de RAR só se houver codec livre disponível — nunca com
  código fechado sem isolar e documentar).
- Verificação de pacotes `.mzp` (mostra manifesto, permissões e hash).
- Permissões: `storage_shared`.
- Integração: Downloads, Compartilhar, Loja (instalar `.mzp`).

## 9. Maze Store — `studio.nsc.maze.store` (protótipo)

- Protótipo na v0.1: catálogo local, busca, detalhes do app
  (manifesto, permissões e por quê, hash, assinatura).
- Só instala `.mzp` assinado e verificado. Sem instalação silenciosa,
  sem update silencioso, sem conta obrigatória.
- Futuro: repositório Maze assinado, updates com rollback.
- Permissões: `network` (só para o catálogo, com aviso).
- Integração: Instalador do sistema, Arquivos (verificação).

## 10. Player de música — `studio.nsc.maze.music`

- Nativo e completo: biblioteca local, playlists, álbuns, artistas,
  fila, aleatório, repetição, letras locais, widgets e controles na gaveta.
- **Equalizador completo:** pré-ajustes + 10 bandas manuais, graves/agudos,
  normalização e sem compressão forçada.
- Formatos: MP3, AAC, FLAC, OPUS, WAV. Nada de streaming obrigatório.
- Permissões: `storage_shared` (só para a biblioteca local).
- Integração: Widgets, Gaveta de atalhos, Notificações (controles).

## 11. Relógio — `studio.nsc.maze.clock`

- **Alarme, cronômetro, temporizador, modo sono e hora mundial.**
- Alarme com repetição, som local, vibração, adiar. Modo sono com
  rotina (escurecer tela, silenciar notificações, exceto alarmes).
- Hora mundial com cidades offline (banco local).
- Permissões: `notifications` (alarmes/lembretes).
- Integração: Calendário, Modo sono do sistema, Widgets.
- **Redesenho v24 (referência `1000002985_17_wz8k.jpg`):** relógio gigante com **anel de progresso do dia** (arco vermelho, 168 px) + data + "Próximo alarme · em X h Y min"; alarmes com **toggles vermelhos**; **novo alarme por rodas** (horas 00–23 / minutos 00–59, scroll-snap, "Alarme em X h Y min", Melodia, Volume, Fade in, Vibração); **Contagens** (dias até o Ano Novo, calculado); temporizador e cronômetro mantidos.

## 12. Email — `studio.nsc.maze.mail`

- Completo: IMAP/SMTP, pastas, busca, anexos, rascunhos, assinaturas,
  filtros locais, modo offline, múltiplas contas.
- Sem conta Maze obrigatória — qualquer provedor IMAP/SMTP do usuário.
- Download de imagens remoto bloqueado por padrão (anti-rastreamento).
- Permissões: `network`, `contacts` (só para autocompletar, com aviso).
- Integração: Contatos, Arquivos (anexos), Notificações.

## 13. Calculadora — `studio.nsc.maze.calculator`

- Completa: tradicional em retrato, científica em paisagem
  (mesma base da Calculadora Muse: sin/cos/tan, log, √, fatorial, π, e,
  memória M, histórico, prévia ao vivo).
- Conversor de unidades local, sem rede.
- Permissões: **nenhuma**.
- Integração: nenhuma dependência — app isolado, 0 permissões.

## 14. Configurações — `studio.nsc.maze.settings`

- Suíte completa do sistema, separada em **setores** de fácil entendimento,
  cada um com **título, ícone e subtítulo básico** explicando o que faz:
  Rede, Bluetooth, Tela, Som, Privacidade, Segurança, Bateria, Apps,
  Armazenamento, Acessibilidade, Sistema, Sobre.
- Todo ajuste é do usuário: nada muda sozinho, nada é “recomendado” sem explicar.
- Permissões: nenhuma (é app de sistema, com acesso mediado pelos serviços).
- Integração: todos os serviços de sistema. É o único app que altera
  configurações globais — e cada mudança é registrada no histórico do sistema.

### Sons do sistema (Ajustes › Sons do sistema, v27, 2026-12-04)

Referência de inspiração (não copiada): tela "Sons e vibração" da
One UI (`workspace/user/files/1796411116325_13_dhq9.jpeg`). Desenho
original Maze: tokens padrão, Space Grotesk + Inter, componentes
`.mz-*`, flat, ícones 2px/24×24.

- **Perfil de som** no topo (Som / Vibrar / Silenciar, 3 cartões com
  ícone + rádio, selecionado em Corporate) + toggle "Vibrar enquanto
  toca". O perfil é o mesmo `volState.mode` da central de volume:
  muda na suíte, muda na central, na statusbar (slot de som/vibrar
  da grade) e no atalho da gaveta — tudo sincronizado.
- **Seletores de som** (Toque / Som de notificação / Som de alarme /
  Som do sistema): cada um abre um seletor com os sons + o tom do
  sistema + Silencioso; tocar num som toca a prévia de verdade e
  marca a seleção. Padrões: Toque = Tile, Notificação = Duotone,
  Alarme = Alarm, Sistema = Toque de interface.
- **Sons reais do usuário (OGG Vorbis, q5):** `ui/sounds/` —
  `tile.ogg` (Tile, toque padrão, 30 s), `duotone.ogg` (Duotone,
  notificação padrão, 2,4 s), `incoming.ogg` (Incoming, 1 s),
  `upscalling.ogg` (Upscalling, 2 s), `alarm.ogg` (Alarm, alarme
  padrão, 9,5 s). **OGG é binário e NÃO passa no push por snapshot
  para o GitHub Pages** — os 5 arquivos precisam de upload manual
  pelo Lucas via web UI do GitHub (como os PNGs dos ícones) para
  tocarem no PWA publicado; localmente já tocam. Os MP3s originais
  continuam em `~/workspace/user/files/`.
- **Tons do sistema** (`/system/media/audio`, gerados no build por
  `tools/gen-system-sounds.py` — senoides determinísticas com
  envelope): Maze 880 Hz/1,0 s, Sinal 1320 Hz/0,3 s, Alarme Maze
  660 Hz/0,8 s, Toque de interface 1760 Hz/0,1 s. No PWA são
  sintetizados com WebAudio na mesma especificação (os WAVs não
  existem como arquivos no PWA).
- **Volumes separados:** sons do sistema (80%), mídia (espelha o
  volume real do sistema), alarme (90%), notificação (70%) e toque
  (80%). A prévia de cada som respeita o volume da sua categoria.
- **Vibração:** padrão da chamada (Chamada básica, Batimento, Pulso
  duplo, Onda, Pulso curto, Silencioso) e da notificação, com prévia
  por `navigator.vibrate`; vibração do sistema (resposta tátil) e
  intensidade da vibração (escala os padrões).
- **Não perturbar completo:** ligar/desligar (sincronizado com a
  central de volume, com o atalho da gaveta e com o interruptor
  "Não perturbe" da tela principal de Ajustes — todos usam
  `setVolumeDnd`), agendamento (início/fim + Todos os dias / Dias
  úteis / Fins de semana), exceções (chamadas e mensagens de
  contatos permitidos, alarmes sempre tocam) e o que fica silenciado.
- **Equalizador:** 5 bandas (60 Hz, 230 Hz, 910 Hz, 3,6 kHz, 14 kHz,
  −12 a +12 dB) + presets (Normal, Graves, Agudos, Voz, Ao vivo) +
  Reforço de graves (+6 dB abaixo de 120 Hz), Som 3D (Haas, 12 ms)
  e Normalização de volume (compressor). Cadeia WebAudio real
  (`createEqChain`/`applyEqToChain`): vale para as prévias de som
  e para o app Música (a cadeia é inserida antes do ganho mestre;
  `window.__mazeSetEq` aplica mudanças ao vivo).
- **Som do aplicativo separado:** toggle + app (Música) + saída
  (Alto-falante / Fones Bluetooth); sem fones conectados, o som sai
  pelo alto-falante. **Alertar ao pegar o telefone:** toggle
  (vibra ao pegar o aparelho com notificações não lidas). Seção
  "Procurando outra coisa?" com atalho para o Não perturbar.
- **Teclado:** os campos de horário do agendamento são
  `type="time"` e NÃO abrem o teclado Maze de texto — o handler
  `focusin`/`focusout` do teclado exclui `time|date|datetime-local|
  month|week|color|number` (só texto abre o teclado).

## Ícones — um por app, feito sob medida

Cada app tem o seu próprio ícone, em `ui/icons/apps/<app>.svg`,
desenhado sob medida para o Maze: original, contemporâneo e bonito,
ao mesmo tempo **reconhecível, associável e compreensível** — o usuário
bate o olho e sabe o que o app faz, sem ler o nome.

- Traço Maze: 2px, grade 24×24, cantos arredondados, sem preenchimento.
- Cada glifo usa uma forma distinta e uma metáfora direta:
  Telefone = monofone; Contatos = pessoa; Mensagens = balão;
  Câmera = corpo + lente; Calendário = página com data;
  Notas = bloco + lápis; Gravador = microfone; Arquivos = pasta;
  Loja = sacola Maze; Música = nota; Relógio = mostrador;
  Email = envelope; Calculadora = teclas; Ajustes = engrenagem;
  Launcher = grade Maze com losango.
- O Launcher renderiza o glifo sobre a superfície raised, radius 24px.
  Nada de ícone genérico, nada de emoji, nada copiado de outro sistema.

## Tabela — apps, ids e permissões

| App | id `.mzp` | Permissões padrão |
|---|---|---|
| Telefone | studio.nsc.maze.phone | phone, contacts |
| Contatos | studio.nsc.maze.contacts | contacts |
| Mensagens | studio.nsc.maze.messages | sms, contacts, network* |
| Câmera | studio.nsc.maze.camera | camera, microphone* |
| Galeria | studio.nsc.maze.gallery | (lê mídia local) |
| Calendário | studio.nsc.maze.calendar | notifications |
| Bloco de notas | studio.nsc.maze.notes | — |
| Gravador de voz | studio.nsc.maze.recorder | microphone, storage_shared* |
| Arquivos | studio.nsc.maze.files | storage_shared |
| Maze Store | studio.nsc.maze.store | network* |
| Música | studio.nsc.maze.music | storage_shared |
| Relógio | studio.nsc.maze.clock | notifications |
| Email | studio.nsc.maze.mail | network, contacts* |
| Calculadora | studio.nsc.maze.calculator | — |
| Configurações | studio.nsc.maze.settings | — (sistema) |
| Atualização do sistema | studio.nsc.maze.sysupdate | network, storage_shared* |

\* só para a função marcada, com aviso ao usuário, revogável a qualquer momento.

## Galeria — `studio.nsc.maze.gallery` (adicionado 2026-12-04)

Navegação estudada da Galeria Samsung One UI 7, redesenhada na
linguagem do Maze (cinza, sem copiar os ícones da Samsung):

- **Fotos:** grade colada agrupada por data (Hoje, Ontem, Esta
  semana…), mais recentes primeiro; carrossel de Histórias no
  topo; busca por nome, lugar ou pessoa; densidade da grade
  3/4/5 colunas; agrupar semelhantes; apresentação de slides.
- **Álbuns:** Câmera, Favoritos, Capturas, Downloads, WhatsApp,
  Lixeira — com capa e contagem de itens.
- **Histórias:** coleções geradas por evento, em apresentação
  com barra de progresso e avanço automático (3 s por foto);
  toque nas laterais navega.
- **Menu:** Lixeira (30 dias, com restaurar e esvaziar),
  sincronização na nuvem **desligada por padrão e por
  privacidade**, Sobre.
- **Visualizador:** foto em tela cheia; deslize ↔ troca de foto;
  toque esconde/mostra os controles; ações embaixo (Favorito,
  Editar, Informações, Compartilhar, Excluir); edição com
  filtros (Original, Vívido, P&B, Quente) e rotação; informações
  (nome, data, tamanho, resolução).
- **Integração com a Câmera:** a miniatura da câmera abre a
  Galeria; fotos e vídeos capturados entram na grade.
- Tudo local por padrão. Nada sobe para nuvem.

## Atualização do sistema — `studio.nsc.maze.sysupdate` (adicionado 2026-12-04)

App de sistema instalado que gerencia o **canal de atualização de
firmware** — o único caminho de update do Maze OS. Nada de PWA,
GitHub, Chrome ou navegador no caminho de atualização nem dentro
do SO.

- **Verificar:** consulta o canal de atualização NSC (versão
  disponível, notas, tamanho) e avisa quando há update.
- **Baixar e preparar:** baixa o pacote de firmware e o deixa
  pronto em `/user/updates/` (pacotes ficam lá até a instalação;
  `/user/updates` nunca é visível a apps).
- **A INSTALAÇÃO NÃO ACONTECE NO APP:** instalar é só no Maze
  Recovery, na tela "Aplicar atualização" (lista de pacotes em
  `/user/updates/`, escolher qual instalar, verificação de
  assinatura NSC Ed25519 + anti-rollback por contador de versão,
  aplicação A/B com rollback automático se o novo slot falhar no
  boot). Ver `docs/RECOVERY.md`.
- O app nunca aplica update sozinho, nunca reinicia sozinho e
  nunca instala pacote sem assinatura NSC válida.
- Permissões: `network` (só para o canal de atualização),
  `storage_shared` (só para `/user/updates/`).
- Integração: Maze Recovery (instalação), Maze Security
  (verificação de assinatura + anti-rollback + auditoria).
- **Protótipo de interface (v28, 2026-12-04):** o app está no launcher
  (página 1) e no dock, no lugar do Navegador (ícone `i-flip`; RAM 120 MB
  no arquivo principal / 150 MB no protótipo). Tela com versão atual,
  nova versão, tamanho (86 MB, simulado), status do download (barra +
  % + MB) e botão "Reiniciar para instalar" (habilitado aos 100%) — que
  reinicia para o Maze Recovery (simulação: "Aplicar atualização" lista
  `maze-os-v<N>.ota` de /user/updates/, "Assinado pela NSC Studios ·
  verificado", progresso e "Reiniciar sistema" de volta ao boot).
  Abertura também por Ajustes › Atualização do sistema (botão "Abrir o
  app"). No protótipo o download é simulado e a versão não avança de
  fato após aplicar; no aparelho o Recovery grava o novo sistema e a
  versão avança.

## Teclado nativo Maze (componente do sistema, 2026-12-04)

- QWERTY pt-BR 100% funcional em todos os campos do sistema:
  aparece ao focar qualquer campo de texto; digita de verdade
  (inserção na posição do cursor, apagar, Enter, espaço).
- Camadas ABC / 123 / símbolos; Shift (um toque) e Caps;
  acentos por toque longo (á, à, â, ã, é, ê, ç, ñ…); som de
  tecla opcional.
- **Modo seguro:** em campos de senha e dados criptografados o
  teclado assume uma paleta totalmente neutra (cinzas frios),
  sem sugestões, com a faixa "Seguro". Sugestões e correção na
  nuvem: sempre desligadas — nada do que é digitado sai do
  aparelho.
- Ajustes › Teclado: ligar/desligar o teclado do sistema e o
  som das teclas. O gesto de voltar fecha o teclado antes de
  fechar o app.

## Clima — `studio.nsc.maze.weather` (adicionado 2026-12-04, v23)

App de sistema + widget + faixa na tela de bloqueio. 100% dinâmico:
12 condições com tema visual e efeitos animados próprios
(sol/verão, tempestade, neve, noite, crepúsculo, madrugada, raiar
do dia, desvanecer), seletor de condição para demonstração, itens
técnicos (sensação, vento, pressão, umidade, visibilidade, UV,
precipitação, nascer/pôr do sol, calendário lunar). Apresentação
inicial (ref. Noida) e detalhes (ref. Hagen); ícones de esferas
translúcidas (ref. 1000002978) nos widgets e na tela de bloqueio;
tipografia Maze (Space Grotesk + Inter) nas duas telas.

Fonte de dados real: OpenWeatherMap **via proxy Cloudflare Worker**
(`services/weather-proxy/`), com a chave como segredo do servidor —
**nunca no cliente** (ver `WEATHER.md`). Sem proxy configurado,
demonstração local com a condição selecionável.

Permissões: 0 (localização fixa em Taubaté, SP, na demonstração;
rede só para o proxy, quando configurado).

## Gaveta de notificações e atalhos (componente do sistema, 2026-12-04)

- **Gaveta rápida:** deslize simples ↓ do topo — 1 linha com 5
  atalhos alteráveis pelo usuário. **Gaveta expandida:** segurar e
  arrastar ↓ — 2 linhas × 5 atalhos com rolagem horizontal por
  todos os atalhos + notificações embaixo com rolagem vertical.
  Arrastar da metade superior para cima abre a central completa;
  arrastar do rodapé para cima fecha a gaveta.
- **Atalhos sem nome:** só o ícone (2px, 24×24); o rótulo pequeno
  sob o ícone mostra o ESTADO (Ligado/Desligado, Som/Vibrar/
  Silencioso, Abrir) e o nome existe só como `aria-label`.
- **Atalho som/vibrar/silêncio (v27):** toque alterna o perfil em
  ciclo Som → Vibrar → Silenciar → Som; o ícone mostra o modo
  atual (`i-volume` / `i-vibrate` / `i-mute`) e o estado "on" vale
  para Som e Vibrar (Silencioso = desligado). Mesmo estado de
  Ajustes › Sons do sistema (`volState.mode`): muda no atalho,
  muda na suíte, na central de volume e no slot de som/vibrar da
  statusbar — tudo via `setVolumeMode` + `syncTiles`.
- **Atalho Não perturbe (v27):** `i-moon`, toque liga/desliga;
  o toggle da gaveta usa `setVolumeDnd`, então sincroniza com a
  suíte completa de Não perturbar (agendamento, exceções), com a
  central de volume, com o interruptor da tela principal de
  Ajustes e com o slot da lua na statusbar.
- **Tocar e segurar** qualquer um dos dois abre Ajustes › Sons do
  sistema (long-press ~550 ms; soltar ou arrastar cancela — o
  arrastar da gaveta expandida continua funcionando; o toque
  simples não dispara junto).
- **Linha principal padrão (v27):** Wi-Fi, Bluetooth, Som, Não
  perturbe, Tema escuro. Modo avião e Lanterna saíram da linha
  principal padrão (continuam na gaveta expandida e voltam por
  "Editar atalhos" — limite de 5 atalhos na linha, com aviso).
  "Editar atalhos" lista todos os 20 atalhos com Adicionar/Remover.
- **Notificações:** chegam na gaveta e na tela de bloqueio; ler
  (tocar) remove das duas; "Limpar" esvazia a gaveta.

## Componentização e extensões (Fase 3, adendo)

Todos os apps são componentes `.mzp` (ver `docs/COMPONENTS.md`).
Um app pode declarar **pontos de extensão** que outros pacotes
preenchem. O exemplo canônico da Fase 3 era o Navegador (ponto
`blocklist`, extensão `studio.nsc.maze.ext.adblock` com 3 hosts) —
com a remoção do Navegador da suíte (2026-12-04), esse hospedeiro
está aposentado; o mecanismo continua e o próximo app a declarar
um ponto de extensão será documentado aqui. A extensão é só dados
(não executa código) e é instalada por `maze-component`; remover a
extensão libera o host na hora. Apps novos que declararem pontos de
extensão seguem o mesmo padrão: o hospedeiro lê
`/data/components/registry` e os arquivos da extensão em
`/data/components/<id>/`.

## Apps de sistema vs. apps de usuário

- **Apps de sistema** (os 16 desta suíte + launcher): instalados
  de `/system/apps/` pelo instalador invisível, vivem em
  `/data/apps/<id>/`, uid 1101–1199. (A Fase 3 testou 14 apps,
  incluindo o Navegador — removido da suíte em 2026-12-04; a
  contagem atual inclui Galeria, Contatos e Atualização do
  sistema, adicionados depois.)
- **Apps de usuário** (Maze Store ou fonte externa): baixados para
  `/user/downloads/` e instalados pelo mesmo instalador, vivem em
  `/user/apps/<id>/`, uid 1201–1299. O sandbox acha o home nas
  duas raízes.
- O armazenamento compartilhado (`/user/documents`, `/user/media`,
  `/user/downloads`) só é visível com a permissão `storage_shared`
  (Arquivos, Câmera, Música, Gravador, Atualização do sistema); sem ela, o app
  só vê o próprio diretório. `/user/updates` e `/user/backups`
  nunca são visíveis a apps.

## Maze Store — selo NSC Studios e quarentena (interface, 2026-12-04)

Ver o detalhamento em `docs/PRIVACY_SECURITY.md` (seção "Segurança
a nível de sistema"). Resumo do comportamento na interface:

- Todo app da Store exibe **"Assinado pela NSC Studios"** (destaque
  e catálogo, nos dois arquivos).
- Pacote sem assinatura ("Origem desconhecida") só entra em
  **quarentena**: 7 dias com contagem, dados em `/sandbox`, zero
  privilégios. Exige apps desconhecidos LIGADO (Ajustes › Segurança)
  + janela do Controle Administrativo; o instalador mostra os termos
  antes de confirmar. A quarentena aparece na Store, em Pacotes
  (arquivo principal) e em Ajustes › Segurança.
- **Não existe assinatura pelo sistema** (correção do Lucas,
  2026-12-04): ao expirar, app + dados do `/sandbox` são destruídos,
  sem exceção. Para virar app normal, o pacote precisa da assinatura
  da NSC Studios após aprovação do código-fonte (trabalho do Lucas,
  com ferramentas próprias — a interface só informa o caminho).
