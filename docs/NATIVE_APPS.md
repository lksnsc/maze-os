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

## 3. Navegador — `studio.nsc.maze.browser`

- Estrutura mobile: abas, barra inferior, modo leitura, busca na página.
- **Suporte a extensões** Maze (`.mzp` de extensão, com permissões próprias
  e sandbox — extensão não vê o que outra aba faz sem permissão).
- Histórico e downloads locais, com limpeza por período e por site.
- **Ajustes de privacidade e segurança:** bloqueio de rastreadores,
  cookies de terceiros, fingerprinting, HTTPS obrigatório quando possível.
- Protocolos modernos: HTTP/2, HTTP/3 (QUIC), TLS 1.3, DNS criptografado.
- **Adblock integrado** (listas locais, atualizáveis, sem enviar navegação).
- **VPN integrada:** qualquer VPN Maze, com kill-switch e indicador na statusbar.
- Permissões: `network`, `storage_shared` (só para downloads, com escolha de pasta).
- Integração: Compartilhar, Downloads (Arquivos), Senhas (Crypto Vault).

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
- Integração: Downloads do Navegador, Compartilhar, Loja (instalar `.mzp`).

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

## Ícones — um por app, feito sob medida

Cada app tem o seu próprio ícone, em `ui/icons/apps/<app>.svg`,
desenhado sob medida para o Maze: original, contemporâneo e bonito,
ao mesmo tempo **reconhecível, associável e compreensível** — o usuário
bate o olho e sabe o que o app faz, sem ler o nome.

- Traço Maze: 2px, grade 24×24, cantos arredondados, sem preenchimento.
- Cada glifo usa uma forma distinta e uma metáfora direta:
  Telefone = monofone; Contatos = pessoa; Mensagens = balão;
  Navegador = globo; Câmera = corpo + lente; Calendário = página com data;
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
| Navegador | studio.nsc.maze.browser | network, storage_shared* |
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
