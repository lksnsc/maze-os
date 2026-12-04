# Maze OS — Privacidade e Segurança

## Princípio

Privacidade não é um modo. É o padrão.
Se um recurso precisa vazar dado para funcionar, ele não entra na v1.0
ou entra desligado por padrão.

## Modelo de ameaças

Protegemos contra:
- App malicioso ou curioso
- Rede Wi-Fi / móvel hostil
- Aparelho perdido ou roubado
- Update adulterado
- Rastreamento por publicidade e analytics

Não prometemos proteger, na v1.0, contra:
- Ataque físico com laboratório e extração de chip
- Backdoor intencional no hardware do SoC
- Usuário que instala pacote não assinado por vontade própria

## Regras

### 1. Negado por padrão
Toda permissão começa negada. O usuário concede por uso, com tempo
limitado, e pode revogar a qualquer momento. Revogar mata o acesso na hora.

Permissões Maze (v1):
`camera`, `microphone`, `location_precise`, `location_approx`,
`contacts`, `sms`, `phone`, `storage_shared`, `network`, `sensors`, `notifications`, `vault`

`vault` (Fase 2): acesso ao Crypto Vault via `maze.crypto.v1` —
o app só guarda/lê segredos pelo serviço, nunca toca em `/vault`
direto.

Não existe permissão “para sempre” na instalação. Só por uso.

### 2. Sandbox por app
Cada app roda em:
- namespace próprio (PID, NET, MNT, IPC)
- seccomp com lista mínima de syscalls
- política LSM (SELinux/AppArmor)
- diretório privado criptografado, sem acesso ao diretório de outro app
- sem acesso a `/dev` direto, sem root, sem ptrace em outros apps

### 3. Sem telemetria, sem conta
- Zero envio de dados para NSC Studios ou terceiros.
- Zero ID de publicidade, zero analytics.
- Sem conta obrigatória. Sem login para usar o telefone.
- Logs ficam no aparelho, com rotação e apagamento pelo usuário.

### 4. Rede sob controle
- Firewall no sistema: todo tráfego passa por ele.
- Bloqueio por app, por padrão. App sem permissão `network` não tem rede.
- DNS com opção de DNS criptografado (DoT/DoH) escolhido pelo usuário.
- VPN permitida para qualquer app de VPN Maze.
- Modo avião de verdade: desliga rádios, não só esconde o ícone.

### 5. Criptografia
- `/data` criptografado por padrão (FBE — file-based encryption).
- Chaves no Crypto Vault, com desbloqueio por PIN/senha/biometria local.
- Sem backup em nuvem por padrão. Backup local criptografado, opt-in.

### 6. Boot e updates — cadeia de confiança (modelo correto, 2026-12-04)
- **O bootloader do fabricante fica DESBLOQUEADO.** Não há como travar
  o bootloader de volta com OS próprio: travar de novo exige firmware
  assinado com as chaves do fabricante. A única exceção relevante é o
  Pixel, que permite travar com chave AVB própria (como faz o
  GrapheneOS); Samsung e a maioria, não. A cadeia de confiança do Maze
  **NÃO depende** de "bootloader travado + secure boot com chaves NSC".
- **A verificação começa no estágio Maze:** o bootloader Maze e o Maze
  Recovery verificam as assinaturas NSC de tudo que boota (kernel,
  initramfs, system) e de tudo que é flasheado (flash só via Maze
  Recovery, só pacotes assinados). O Maze Recovery teve o esboço
  aprovado em 2026-12-04 (implementação liberada); ver
  `docs/RECOVERY.md`.
- **A proteção real é detecção + selamento:** se a cadeia for quebrada
  (outro recovery, outra imagem), o Maze Security mantém o `/secure`
  selado, os dados não abrem e a adulteração fica auditada.
- Impedir fisicamente o flash só seria possível com hardware próprio
  (chaves NSC gravadas) ou num aparelho que permita travar com chave
  própria (Pixel).
- **A tela de segurança do sistema mostra o estado REAL** (ex.:
  "Bootloader: Desbloqueado · Cadeia Maze: verificada") — nunca um
  "Travado" que não existe.
- `/system` read-only + dm-verity onde existir.
- Updates A/B assinados (Ed25519, só pacotes NSC). Se o novo slot falhar no boot, volta sozinho.
- Rollback proibido para versão com vulnerabilidade conhecida (anti-rollback por contador de versão).

### 7. Loja e instalação
- Só instala `.mzp` assinado e verificado.
- Sem instalação silenciosa, sem update silencioso.
- O usuário vê exatamente quais permissões o app pede e por quê, em português claro.

### 8. Transparência
- Indicador sempre visível quando câmera ou microfone estão em uso.
- Histórico de acessos: qual app acessou o quê, quando.
- “Modo privacidade” rápido: corta câmera, microfone e localização para todos os apps de uma vez.

## Implementado na Fase 2 (2026-12-04)

O que acima era desenho, aqui é o que já roda no emulador — provas
em `docs/EMULATOR_TEST.md` ("Fase 2 — sistema mínimo").

- **Negado por padrão, de verdade:** `maze-permd`
  (`maze.permission.v1`) nega tudo que não foi concedido
  explicitamente; grant/revoke só por uid 0; revogar mata o acesso
  na hora; toda decisão é auditada (`/data/permissions/audit.log`).
- **Sandbox por app, de verdade:** `maze-sandbox` — user namespace
  (app = uid 0 dentro, uid próprio fora), mount namespace
  (`/vault`, políticas e apps alheios cobertos e invisíveis),
  network namespace (sem interfaces), IPC e PID namespaces. Testado:
  leitura de `/vault` e de outro app bloqueadas, rede direta
  bloqueada, segredo da vítima intacto, violações auditadas.
  Ainda NÃO implementado: seccomp com lista mínima de syscalls e
  política LSM — o bloqueio atual é DAC + namespaces (documentado
  como caminho de produção no código).
- **Cofre criptografado, de verdade:** `maze-vaultd`
  (`maze.crypto.v1`) — AES-256-CTR + HMAC-SHA256 + PBKDF2 (4096
  iterações), blob `MZV1` com modo 0600 por uid. Testado: sem a
  frase certa o conteúdo é ininteligível; com a frase errada o
  acesso é recusado. Ainda sem keystore de hardware e sem FBE por
  arquivo (o kernel tem `FS_ENCRYPTION=y`).
- **Rede sob controle, de verdade:** `maze-netd`
  (`maze.network.v1`) — regra por app e destino; sem regra o
  tráfego é bloqueado e registrado. Ainda no nível do serviço
  (o daemon é o porteiro); netfilter/nftables por app é o caminho
  de produção (`CONFIG_NETFILTER=y` já está no kernel).
- **SDK para apps:** Maze SDK v0.1 (`platform/sdk/`) — IPC,
  permissões, cofre e rede por uma API só; o app nunca toca em
  arquivos de política, sockets diretos ou `/vault`.
- **Socket IPC público, com autorização no daemon:** os sockets
  `/tmp/maze-ipc/*.sock` são 0666 para qualquer app conectar; a
  segurança está na autenticação por SO_PEERCRED e nos métodos de
  administração restritos a uid 0 — não no modo do arquivo.

## Partição /secure e acesso do desenvolvedor (Fase 3, adendo)

### O modelo

Toda a informação de segurança mora em `/secure` (tmpfs 0700,
root-only, montada só pelo init — ver `docs/PARTITIONS.md`):
hash da senha-mestre, chave-mestra do Vault, templates
biométricos, certificados e as chaves de assinatura dos pacotes.
Nenhuma permissão do Permission Manager concede acesso a `/secure`
— nem `vault`, nem `storage_shared`, nem nenhuma outra. O sandbox
cobre `/secure` com um diretório vazio e o DAC (0700 do root)
nega mesmo que o app desmonte a cobertura. Qualquer tentativa de
acesso é auditada (`/data/permissions/audit.log` via
`maze_sdk_perm_audit`).

### O desenvolvedor é a ÚNICA exceção — e é explícita

O desenvolvedor (Lucas) é a única exceção, e é uma exceção
explícita, não um desvio permanente: o acesso irrestrito para
construir interfaces e dependências exige (a) desbloqueio explícito
pelo desenvolvedor, (b) a senha-mestre (**NADA passa por cima
dela** — nem PIN, nem digital, nem rosto, nem recuperação, nem
"esqueci a senha", nem reset) e (c) registro em auditoria de cada
acesso. Nenhum app, serviço ou parte remota pode acionar esse
desbloqueio; ele não fica ligado por padrão e é revogável.

Implementação (`platform/security/maze_secure.c`, ferramenta
`maze-secure`):

- A senha-mestre **nunca é guardada** — só o hash PBKDF2 (4096
  iterações, sal de 16 bytes) em `/secure/master.hash`.
- Os segredos vivem cifrados em `/secure/<nome>.enc` (AES-256-CTR
  + HMAC-SHA256, chave = PBKDF2 da senha-mestre); o HMAC é
  conferido antes de decifrar.
- A sessão de desbloqueio expira (padrão 900 s, configurável) e é
  revogável (`maze-secure lock`).
- Cada operação (setup, unlock certo/errado, lock, leitura,
  escrita) é registrada em `/secure/audit.log`.
- Em produção a senha vem do teclado seguro, nunca de argv
  (o argumento existe só para o emulador/teste).

### O que é serviço e o que é plano

- **Implementado:** `/secure` montado pelo init (0700), estrutura
  (`biometrics/`, `certs/`, `audit.log`), `maze-secure`
  (setup/unlock/lock/status/write/read/audit), o probe sandboxed
  que prova a negação, e a auditoria. Tudo testado no emulador
  (`maze.phase3=secure`).
- **Controle Administrativo (UAC Maze, interface — 2026-12-04):** a
  janela única de autorização (`__mazeAdminControl` no arquivo
  principal, `adminControl` no protótipo) é o ponto de entrada de
  interface do desbloqueio de desenvolvedor (ação "Desbloquear
  /secure"): janela suspensa centrada, ambiente inteiro desfocado,
  senha-mestre no campo seguro (teclado seguro em paleta neutra), 3
  erros bloqueiam por 15 s. O desbloqueio em si continua sendo a
  ferramenta `maze-secure` da camada de sistema — a janela é só o
  portão; não há botão de /secure no protótipo web.
- **Plano (hardware):** dm-crypt/FBE real da partição `/secure`
  (a chave vive fora do aparelho); templates biométricos reais em
  `/secure/biometrics/` (hoje o diretório existe vazio); o
  keystore de hardware substitui o Vault no nível do serviço.

## Segurança a nível de sistema — rota do kernel, níveis, apps desconhecidos, Locais confiáveis, assinatura da Store (interface, 2026-12-04)

### Rota de segurança do kernel (simulação no protótipo web)

A decisão de elevação é do kernel — no protótipo web ela é simulada
pelo módulo `__mazeSecRoute` (nos dois arquivos), com tokens de
elevação com expiração (60 s, reutilizados por tipo de ação),
log de auditoria e timers de atraso. O código deixa claro que no
emulador a rota real é do kernel. A janela do Controle Administrativo
passa a indicar que a elevação é gerenciada pelo kernel
("Elevação gerenciada pelo kernel."). As ações sensíveis passam por
`requestSensitiveChange` (elevação + fase 2) e `applySensitiveChange`
(atraso de local confiável). O módulo expõe `_testExpire` só para
simulação de expiração nos testes — não existe na rota real.

### Ajustes › Segurança — níveis de autenticação

Três níveis, com descrição em tela; trocar de nível exige a janela
do Controle Administrativo com a senha-mestre:

- **Controle de acesso** — sempre exigir permissão para qualquer
  ajuste sensível.
- **Padrão** (padrão do sistema) — só para pagamentos/compras,
  senhas, biometria e desenvolvimento.
- **Desativado** — nenhuma janela de controle. Ao escolher:
  tela de aviso com cooldown de 10 segundos (botão de confirmação
  travado com contagem visível + texto do risco) e, depois de ativo,
  os outros dois níveis ficam **BLOQUEADOS** — só a formatação do
  aparelho (restauração de fábrica, em Ajustes › Segurança, com
  confirmação em dois toques) os reativa, e isso está escrito na
  tela. A restauração devolve o nível Padrão, apps desconhecidos
  DESLIGADO e limpa locais, pendências e quarentena.

### Permitir apps desconhecidos

Toggle em Ajustes › Segurança, padrão **DESLIGADO**. Ligar exige a
janela do Controle Administrativo. Desligar é imediato, sem portão.
Com ele DESLIGADO, instalar um `.mzp` sem assinatura é recusado com
toast de erro ("Ative 'Permitir apps desconhecidos'..."). Com ele
LIGADO, a instalação passa pela janela do Controle Administrativo e
o instalador mostra a quarentena antes de confirmar.

### Locais confiáveis (nível de kernel)

Lista em Ajustes › Segurança (adicionar casa/trabalho/outro com
nome; o local atual é escolhido num seletor). Fora de um local
confiável, qualquer alteração sensível (contas, senhas, biometria,
desenvolvimento, instalação de apps não reconhecidos, troca de
nível, apps desconhecidos) entra num **atraso de 1 hora**: a
alteração é solicitada, fica pendente com contagem regressiva de
1 h e só é aplicada após a confirmação ao fim do prazo (o botão
de confirmação só habilita quando o prazo vence; dá para cancelar
antes). Dentro de um local confiável não há atraso — só a janela
do Controle Administrativo conforme o nível. O estado simulado é
`currentPlace` (`none` = fora de qualquer local confiável).

### Maze Store — selo NSC Studios e quarentena (sem assinatura pelo sistema)

- Todo app da Maze Store exibe o selo **"Assinado pela NSC Studios"**
  (assinatura de código obrigatória; só a NSC Studios concede).
  O cartão em destaque e cada linha do catálogo mostram o selo; o
  protótipo mostra o mesmo selo por card.
- App instalado por fora (sem assinatura): status de **quarentena**
  visível — validade de **7 dias com contagem regressiva**, dados em
  `/sandbox`, **zero privilégios** (não acessa dados, não grava fora
  do `/sandbox`, não altera opções sensíveis, não modifica o
  sistema). A quarentena aparece na Store, em Pacotes (arquivo
  principal) e em Ajustes › Segurança, com botão "Remover agora".
- **Correção (Lucas, 2026-12-04): NÃO existe assinatura pelo
  sistema.** Não há nenhuma opção de "o Maze OS assina o app" ou
  "assinar pelo sistema" em lugar nenhum (Store, Pacotes,
  Segurança). Ao expirar os 7 dias, o app e os dados do `/sandbox`
  são **DESTRUÍDOS, sem exceção e sem alternativa dentro do
  sistema**. O cartão da quarentena explica o caminho correto: para
  sair da quarentena e virar app normal, o pacote precisa da
  assinatura de código da **NSC Studios**, concedida só após a
  aprovação do código-fonte — aprovação que o Lucas faz com
  ferramentas próprias e diretrizes de desenvolvimento e
  distribuição (esse trabalho é dele, não desta build: a interface
  só informa o caminho, não cria nenhum fluxo falso de aprovação).
- Instalar um `.mzp` sem assinatura exige apps desconhecidos LIGADO
  + a janela do Controle Administrativo; o instalador mostra a
  quarentena (7 dias, `/sandbox`, zero privilégios) antes de
  confirmar. A expiração destrói app + dados com toast amarelo
  ("App em quarentena expirado — app e dados do /sandbox
  destruídos").

## Maze Recovery — central de segurança e canal de atualização (2026-12-04)

Desenho completo em `docs/RECOVERY.md` (esboço aprovado em
2026-12-04; implementação liberada). Resumo do que vale para a
segurança:

### Central de Segurança (tela Segurança do Recovery)

A tela Segurança do Recovery é a **central completa do Maze
Security**: permitir instalação de apps desconhecidos (padrão
DESLIGADO), validação do sistema (com "Verificar novamente"),
nível de autenticação (Controle de acesso / Padrão / Desativado),
opções de travamento (PIN + senha), modo de isolamento, ativação
do tempo de espera de 1 h (fora de local confiável), locais
confiáveis, alteração da senha-mestre (fluxo de 3 passos com
cooldown de 5 s) e permissões de segurança. **Tudo passa pela
autorização do Maze Security (senha-mestre) e fica auditado.**

### Canal de atualização de firmware

- O app de sistema **"Atualização do sistema"**
  (`studio.nsc.maze.sysupdate`) verifica, baixa e prepara as
  atualizações (pacotes em `/user/updates/`).
- A **INSTALAÇÃO acontece só no Recovery**, na tela "Aplicar
  atualização" (lista de pacotes, verificação de assinatura NSC
  Ed25519 + anti-rollback por contador de versão, A/B).
- Nada de PWA, GitHub, Chrome ou navegador no caminho de
  atualização nem dentro do SO.

### Cadeia de confiança (reafirmado aqui)

- O bootloader do fabricante fica **DESBLOQUEADO** — não há como
  travar de volta com OS próprio (só Pixel permite travar com
  chave AVB própria). A verificação começa no estágio Maze
  (bootloader Maze + Maze Recovery verificam as assinaturas NSC).
- A proteção real é **detecção + selamento**: cadeia quebrada →
  `/secure` selado, dados não abrem, adulteração auditada.
- A tela de segurança mostra o estado REAL (ex.: "Bootloader:
  Desbloqueado · Cadeia Maze: verificada").

### Navegador removido (2026-12-04)

O Maze OS **não tem navegador**: sem navegador, PWA, GitHub ou
Chrome dentro do SO — o SO não tem canal web. O build PWA/GitHub
Pages é só o protótipo de desenvolvimento/teste, não parte do SO.
Ver `docs/NATIVE_APPS.md` §3.
