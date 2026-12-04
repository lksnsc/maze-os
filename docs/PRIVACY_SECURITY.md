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

### 6. Boot e updates
- Verified Boot: bootloader → kernel → system, tudo assinado.
- `/system` read-only + dm-verity.
- Updates A/B assinados. Se o novo slot falhar no boot, volta sozinho.
- Rollback proibido para versão com vulnerabilidade conhecida (anti-rollback).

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
