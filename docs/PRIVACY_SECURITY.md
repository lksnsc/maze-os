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
`contacts`, `sms`, `phone`, `storage_shared`, `network`, `sensors`, `notifications`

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
