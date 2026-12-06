# Reconstrução do Maze em camadas

> **Data:** 2026-12-05. **Status:** plano — nenhuma implementação nova neste documento.
> **Referência:** montagem em 6 camadas do AOSP (`~/workspace/user/files/arquitetura_t_cnica_do_aosp_0_dddp.md`).
> O AOSP é referência de **montagem**, não base de código: o Maze usa a mesma
> hierarquia, mas sem Binder, sem ART, sem GMS, com IPC próprio e apps `.mzp`.
> **Nome novo deste plano:** o runtime próprio do Maze se chama **Shadow Runtime**.
> O nome está livre no projeto (o único "shadow" existente é o KASAN, memória
> do kernel, sem relação com isto).

## Como ler este plano

Cada camada depende **só** da camada imediatamente abaixo. Nada pula camada:
um app não fala com o kernel, não acessa hardware direto e não lê dados de
outro app. Se uma camada quebra, a de cima não compensa — o erro aparece onde
está, e é ali que se corrige.

Para cada camada este plano diz: **o que é** (em linguagem simples), **o que
já existe** (arquivos reais), **o que falta**, **de que depende**, **quando
está pronta** e **onde você mexe** para corrigir ou atualizar.

## O desenho em uma página

```
┌─────────────────────────────────────────────────┐
│ C6  Framework + APIs + Apps                     │  SDK Maze · UI Toolkit
│     API pública · System API · apps padrão      │  apps .mzp · apps privilegiados
├─────────────────────────────────────────────────┤
│ C5  Serviços de sistema                         │  permissões · cofre · rede
│     (rodam SOBRE o Shadow Runtime)              │  update · loja · notificações
├─────────────────────────────────────────────────┤
│ C4  Shadow Runtime  ★ NOVO                      │  carrega .mzp · executa nativo
│     (no lugar do ART — sem JVM, sem Android)    │  sandbox · IPC · ciclo de vida
├─────────────────────────────────────────────────┤
│ C3  HAL Maze                                    │  plugins por SoC + virtio
├─────────────────────────────────────────────────┤
│ C2  Base nativa                                 │  maze-init · daemons · libs
├─────────────────────────────────────────────────┤
│ C1  Kernel Maze (Linux 6.12.117 ARM64, C)       │
└─────────────────────────────────────────────────┘
```

---

## C1 — Kernel Maze

**O que é:** o chão do sistema. Gerencia processos, memória RAM, CPU,
energia, drivers e segurança de baixo nível. Tudo acima dele depende dele;
nada acima dele o substitui.

**O que já existe:** Linux 6.12.117 (fonte Debian assinada via apt),
`kernel/configs/maze_defconfig`, build #8 instalada em `out/Image-maze`
(12.241.408 bytes). Boot no QEMU com initramfs, 0 panic/error/fail
(Fases 1–3 completas e verificadas em log).

**O que falta:** **congelar a baseline** — regressão completa + prova de
reprodutibilidade ainda não rodaram sobre a build #8. Sem isso, nada acima
é estável de verdade, porque a fundação ainda pode mudar.

**Depende de:** nada (é a primeira camada). **Ordem:** primeiro — é a
prioridade que o Lucas já definiu ("kernel primeiro").

**Quando está pronta:** regressão Fases 1–3 com 0 panic/error/fail +
build reprodutível (dois builds, mesmo SHA) + `docs/KERNEL_STABLE.md`
§2/§6 preenchidos e baseline marcada CONGELADA.

**Onde você mexe:** `kernel/configs/maze_defconfig`, `kernel/linux/`
(fonte Debian), `build/build-kernel.sh`, `build/build-emulator-image.sh`,
`tests/kernel-stability.sh`.

**Regra:** kernel é **C puro** — sem Rust no kernel, sem Kotlin nem perto.
Mudança de kernel só entra por update assinado, nunca por app.

---

## C2 — Base nativa (daemons e bibliotecas)

**O que é:** o primeiro andar do userspace. Processos de fundo e
bibliotecas em C/Rust que o resto do sistema usa: quem sobe o sistema,
quem guarda chaves, quem registra o que acontece, quem vigia bateria e
armazenamento.

**O que já existe:**
- `platform/init/maze_init.c` — maze-init v0.6.0 (PID 1): monta
  `/system` e `/vendor` só-leitura, `/data`, `/cache`, `/vault`,
  `/secure`, `/user`; sobe os serviços em ordem; supervisiona com
  restart limitado; é dono do estado de energia.
- `platform/security/` — `maze_permctl.c`, `maze_permd.c` (Permission
  Manager), `maze_vaultd.c` (Crypto Vault), `maze_sandbox.c`,
  `maze_secure.c`, `maze_crypto.c` (+ `test_crypto.c`).
- `system/bin/maze-anim-player` (+ `system/components/maze-anim-player`,
  pacotes `.mza` em `out/boot.mza` / `out/shutdown.mza`) — animações de
  boot e shutdown (formato `.mza`, `docs/ANIMATION_FORMAT.md`,
  `tools/mza.py`): só o labirinto, sem texto; o player verifica hashes +
  assinatura Ed25519 ANTES de reproduzir (adulterado → saída 3, sem
  assinatura → saída 5). Pertencem à base nativa (C2), não ao framework:
  a animação de boot toca antes de existir compositor, e a de shutdown
  toca depois que ele já parou. Os pacotes vivem em `/system` e só mudam
  por atualização A/B assinada. No emulador o player imprime os frames;
  no hardware renderiza o SVG no framebuffer (lacuna honesta).
- `platform/network/maze_netd.c` — rede (hoje: só IPs literais, sem DNS).
- `platform/ipc/maze_ipc.c` — IPC Maze (sockets Unix, `SO_PEERCRED`).
- Logs em `/data/logs/` (0700).

**O que falta:** consolidar os daemons como serviços próprios com
versão e teste individual (hoje vários são scripts/serviços de nível de
serviço); monitoramento de armazenamento e bateria no nível de daemon
(equivalentes a `storaged`/`healthd`); `logd` próprio completo; DNS
é lacuna total (ver `docs/FIRMWARE.md` §12.13); bibliotecas de mídia
e banco de dados a completar.

**Depende de:** C1 congelado (não se constrói base firme sobre kernel
que ainda muda).

**Quando está pronta:** cada daemon sobe sozinho no boot, falha
contida sem travar o boot, e passa no seu teste de emulador com log.

**Onde você mexe:** `platform/init/`, `platform/security/`,
`platform/network/`, `platform/ipc/`.

**Regra:** crítico e privilegiado é **C e Rust** — sem GC, sem runtime
pesado. Rust entra nos serviços novos em userspace onde segurança de
memória paga o esforço.

---

## C3 — HAL Maze

**O que é:** o tradutor entre o sistema e o hardware. Cada peça de
hardware (tela, áudio, câmera, sensores, Wi-Fi, Bluetooth, NFC, USB)
tem um contrato fixo; cada SoC (Qualcomm, Exynos, MediaTek, Kirin,
UNISOC) entrega um plugin que cumpre esse contrato. O sistema nunca
fala com o driver direto — só com o contrato.

**O que já existe:** HAL v1 (`platform/hal/include/maze_hal.h`),
plugin `virtio` para o emulador (`platform/hal/virtio/`), plugins por
SoC esboçados (`platform/hal/soc/`). **C3 (Floor 4 step 4.5) DONE
2026-12-06:** hooks de segurança da HAL
(`platform/hal/include/maze_hal_security.h` +
`platform/hal/security/maze_hal_security.c`): biometria
(enrol/match/delete), NFC pagamento/identidade e secure element
consultam a rota do kernel a cada chamada e o kernel decide — o HAL
nunca decide local, nunca expõe `/secure`, nunca guarda uma
concessão; negado sem grant, com grant negado/expirado, com
`/secure` selado (marcador `/secure/.sealed`) e sem rota (fail
closed); tudo auditado (`hal-allow`/`hal-deny` no audit encadeado
do C2). Plugin virtio com os 10 hook points; `maze-hal-sec-test`
(55/55 no guest, `maze.security=c3`) + host; C1 re-gate PASS e
Fase 3 19 PASS. Contrato em `docs/HAL.md` § Security hooks (C3).

**O que falta (lacunas totais hoje):** câmera (`maze_hal_camera.h`
não existe), sensores (`maze_hal_sensors.h` não existe), NFC (nem
contrato existe), USB host/OTG/MTP. Áudio, display e rede estão
parciais. Cada modelo real ganha um BSP próprio (drivers + config
testados naquele hardware) — sem BSP, sem promessa de "funciona".

**Depende de:** C1 + C2 (o HAL roda sobre o kernel e usa a base nativa).

**Quando está pronta:** cada contrato tem teste no emulador
(virtio) e, no hardware, um BSP verificado por modelo.

**Onde você mexe:** `platform/hal/`, `docs/SOC_SUPPORT.md`,
`docs/DRIVERS.md`.

**Regra:** driver é pacote `.mzp` assinado (`.ko` + firmware + plugin
HAL + manifesto com SoC e modelo compatíveis). Assinatura → SoC/modelo
→ dependências → carga em estágio → self-test → só ativa se passar.
Falha = recusa + rollback. Nada carrega de `/data` ou de app.

---

## C4 — Shadow Runtime ★ (novo — no lugar do ART)

**O que é:** o motor que roda os apps. No AOSP esse lugar é o ART
(máquina virtual que executa bytecode DEX com GC por app). O Maze
**não tem ART, não tem JVM e não interpreta bytecode**: o Shadow
Runtime executa **binários nativos** (Kotlin Native, alvo `linuxArm64`)
dentro de sandbox. É próprio e totalmente adaptado ao Maze.

**O que já existe hoje (e o Shadow Runtime substitui):**
`platform/runtime/maze-runtime.sh` (251 linhas, script shell) +
`platform/sdk/maze_sdk.c` (136 linhas, SDK C v0.1 sem UI Toolkit).
Ou seja: hoje existe um "runtime" de fachada. O Shadow Runtime é
a construção real dele. **Spec escrita em 2026-12-05 (passo 3.1):
`docs/SHADOW_RUNTIME.md` + `docs/KOTLIN_BASE.md`. Implementação
ainda TODO (passos 3.2–3.5).**

**Componentes do Shadow Runtime:**
1. **Carregador `.mzp`** — abre o pacote, verifica hashes +
   assinatura (Ed25519 desde o Floor 1, passo 1.3), extrai
   para a sandbox. Pacote adulterado ou sem assinatura = recusa limpa.
2. **Executor nativo** — roda o binário ARM64 do app como processo
   Linux próprio. Nada de máquina virtual.
3. **Sandbox** — namespaces + seccomp + LSM (quando houver política;
   hoje DAC + namespaces) + filesystem privado por app.
4. **IPC Maze** — o app só fala com o sistema por IPC (sockets Unix,
   chamador autenticado por `SO_PEERCRED`). Sem Binder.
5. **Ciclo de vida** — instalado → verificado → sandbox → executando
   → morto sem deixar processo fantasma. Fechar o app libera a RAM
   imediatamente.
6. **Memória** — GC do Kotlin Native por app, com limite por app;

**Gate do runtime (C4, DONE 2026-12-06):** `maze-runtimed` é o
porteiro — consulta `maze.security.v1` (`check_launch`) antes de
fork+exec e compõe rota + Permission Manager em `permcheck`
(ambos têm de permitir); o serviço mínimo do portão é
`maze-securityd` (`/system/security/`). Gates no kernel #19:
guest PASS (matriz 26/26, R1–R7, `out/maze-security-c4.log`),
host PASS, C3/C1/Fase 3 re-gates PASS. Detalhes em
`docs/MAZE_SECURITY_SERVICE.md` §11.5.
   o kernel e os serviços não confiam em nada que o app afirme.
7. **Permissões em tempo de execução** — o runtime pergunta ao
   Permission Manager antes de cada acesso sensível. Negado por padrão.
8. **Logs e auditoria** — tudo o que o runtime faz é auditável;
   eventos de segurança vão para o log auditado.

**O que o Shadow Runtime NÃO é:** não é ART, não é JVM, não roda APK,
não roda DEX, não tem nada de Android. Um bug no runtime não pode dar
ao app acesso ao kernel nem a `/secure` — a concessão vive no kernel
(rota de segurança), o runtime só pede.

**Depende de:** C1 + C2 + C3 (precisa do kernel, da base e dos
contratos HAL para entregar hardware aos apps).

**Quando está pronto:** piloto com o SDK + um app pequeno (a
Calculadora é o candidato) rodando no emulador com UI real, medido
contra a versão C: tamanho do binário, RAM, pausa de GC e tempo de
boot. Só migra o resto se o piloto passar. **Nota de sequência
(2026-12-05):** o piloto no passo 3.5 mede primeiro as dimensões
sem UI (binário, RAM, GC, tempo de boot) com a Calculadora headless;
a metade de UI é re-provada no portão do Andar 5, porque a UI real
depende do UI Toolkit + compositor (passo 5.2). Ver
`docs/KOTLIN_BASE.md` §5.1.

**Onde você mexe:** `platform/runtime/` (novo — o `.sh` atual vira
só o bootstrap mínimo), `platform/sdk/` (vira o SDK Kotlin),
`docs/KOTLIN_BASE.md` (especificação da base Kotlin).

**Regra:** a fronteira entre Kotlin e C é **uma ABI C só, fina e
versionada**. Se um dia trocar a implementação de um lado, o outro
não muda.

---

## C5 — Serviços de sistema

**O que é:** os serviços que coordenam o aparelho em tempo real —
permissões, cofre, rede, updates, loja, notificações, segurança.
Rodam **sobre** o Shadow Runtime, como processos separados, com o
mínimo de privilégio. Nenhum serviço roda como root depois do boot,
exceto o init.

**O que já existe (nível de serviço, testado no emulador):**
Permission Manager (negação por padrão, revoke imediato), Sandbox,
Crypto Vault (só com a frase certa), Rede + Firewall (destino sem
regra = negado + auditado), instalador `.mzp` invisível v0.2 (único
caminho de instalação; sistema uid 1101–1199, usuário uid 1201–1299).

**O que falta:** Update A/B assinado (desenhado, ausente no
emulador); firewall por app via nftables (hoje é no nível do serviço);
seccomp com filtros + política SELinux (sandbox hoje é DAC +
namespaces); Maze Security como módulo (`/system/security/`, motor da
rota de segurança — **metade do portão DONE 2026-12-06 (C4:
`maze-securityd` com `check_launch` / `check_permission` /
`audit_event` / `quarantine_status`; o serviço C5 completo —
`request_grant`, `check_grant`, `set_auth_level`,
`set_trusted_place`, `request_sensitive_change`, `audit_query`,
`integrity_status`, autenticador de passkeys — segue TODO)**); Maze Recovery (em
implementação); serviço de notificações; DNS, VPN e email (lacunas —
ver `docs/FIRMWARE.md` §12.13); Media Service e Location Service;
**serviço de conta MMS (Maze Mobile Services — `maze.account.v1`:
auth, sync, backup, armazenamento, push, Loja, sync de passkeys;
desenho em `docs/MAZE_MOBILE_SERVICES.md`, Andar 4, passo 4.7)**;
passkeys no módulo Maze Security (desenho em `docs/PASSKEYS.md`,
Andar 4, passo 4.5 — parado).

**Depende de:** C4 (os serviços rodam sobre o runtime e falam com
ele por IPC).

**Quando está pronto:** cada serviço passa no seu teste de emulador
com log, falha contida, e nenhum serviço confia em afirmação de app.

**Onde você mexe:** `system/services/`, `system/security/`,
`system/update/`, `system/network/`, `platform/security/`,
`docs/PRIVACY_SECURITY.md`.

---

## C6 — Framework + APIs + Apps

**O que é:** o topo da pilha — o que o desenvolvedor usa e o que o
usuário vê. O framework expõe o sistema em duas APIs com regras
diferentes, e os apps são pacotes `.mzp` comuns.

**Statusbar e navbar (decisão do Lucas, 2026-12-05):** fazem parte do
framework e do motor de UI (UI Toolkit + compositor, Andar 5, passo 5.2)
— não são apps, não são serviços de sistema, não vivem no kernel nem na
HAL. A statusbar desenha relógio, notificações e ícones de sistema; a
navbar desenha a navegação por gestos. Ambas são desenhadas pelo
compositor e pertencem ao framework.

### API pública do Maze (qualquer app `.mzp` aprovado)

- Interface (UI Toolkit próprio, sobre o compositor DRM/KMS + Mesa).
- Arquivos próprios do app; arquivos compartilhados **só com
  permissão** (`storage_shared`).
- Rede, notificações, sensores, câmera e microfone — **só com
  permissão ativa**, revogável a qualquer momento.
- Conta Maze (sign-in/sync via MMS, com concessão do kernel,
  dados criptografados de ponta a ponta — ver
  `docs/MAZE_MOBILE_SERVICES.md`).
- Nada de acesso a outro app, ao hardware direto, a `/dev`, a
  `/secure` ou a `/data` de outro app. Sem telemetria, sem ID de
  publicidade.

### System API (só apps privilegiados, assinados pela NSC Studios)

- Instalar, atualizar e remover apps e componentes.
- Gerenciar permissões de outros apps.
- Atualização de firmware (preparar; instalar é só no Recovery).
- Biometria, `/secure`, rede do sistema, Maze Security.
- Gerenciamento da conta Maze (Maze Platform Manager, em Ajustes).
- Nenhum app de fora entra aqui — nem com permissão do usuário.

### Apps privilegiados

Telefone, Mensagens, Configurações, Maze Store, Atualização do
sistema, Câmera, Senhas, Carteira, Cofre e Maze Security (interface).
Privilegiado não é "poderoso": é **auditado** — cada ação privilegiada
é registrada.

### Apps padrão (API pública)

Calculadora (0 permissões), Calendário, Notas, Gravador, Arquivos
(ZIP/RAR), Música (equalizador), Relógio, Email, Galeria, Contatos,
Navegador, Jogos, Mapas, Clima, Teclado, Rádio FM (desinstalável,
via Maze Store), Ferramentas (bússola, nível, régua, conversor).
Lista completa em `docs/NATIVE_APPS.md` (28 especificados + 0
propostos, v0.3, 2026-12-05; Lanterna decidida como recurso, não app).

**O que já existe:** suíte especificada (`docs/NATIVE_APPS.md`),
13 apps `.mzp` headless rodando no emulador via SDK v0.1
(`apps/launcher/` → `out/launcher.mzp`, `out/hello-sdk.mzp`),
protótipo de interface em HTML (desenvolvimento/teste).

**O que falta:** UI Toolkit + compositor (DRM/KMS + Mesa) — os apps
hoje são headless; a interface vive só no protótipo. SDK Kotlin
(no lugar do SDK C v0.1). Pacotes `.mzp` nativos de Atualização do
sistema, Galeria e Contatos.

**Depende de:** C5 (os apps usam os serviços) e C4 (os apps rodam
sobre o Shadow Runtime).

**Quando está pronta:** cada app abre com UI real no emulador, usa
só a sua API, e passa no seu teste com log.

**Onde você mexe:** `apps/`, `platform/sdk/`, `system/framework/`,
`docs/NATIVE_APPS.md`, `docs/DESIGN_SYSTEM.md`.

---

## Maze Security — onde entra (atravessa as camadas)

O Maze Security **não é uma camada só** — ele é vertical e atravessa
todas elas, como o SELinux no AOSP. O módulo em si mora na raiz do
firmware (`/system/security/`, só-leitura, só via update A/B assinado)
e trabalha em `/secure` (0700, selado). Onde cada parte dele vive:

- **C1 Kernel — a decisão mora aqui.** A rota de segurança: os 3
  níveis de autenticação (Controle de acesso / Padrão / Desativado),
  o atraso de 1h fora de locais confiáveis, o confinamento do
  `/sandbox`, os tokens de elevação com expiração. O kernel nunca
  confia em afirmação do userspace — ele decide, o resto só pede.
- **C2 Base nativa — a execução.** Permission Manager, Sandbox,
  Crypto Vault, chaves (derivadas da senha-mestre, nunca saem do
  `/secure`), log de auditoria append-only com hash encadeado em
  `/secure`, autodefesa (debug/ptrace/binário modificado → nega,
  limpa as chaves da memória, audita).
- **C4 Shadow Runtime — o porteiro.** Antes de qualquer operação
  sensível, o runtime consulta a rota. O app nunca fala com o Maze
  Security direto — só via IPC com o serviço, e a concessão vem do
  kernel.
- **C5 Serviços — o módulo.** Políticas: assinatura só da NSC
  Studios após aprovação do código-fonte; app de fora vive 7 dias
  em `/sandbox`, com zero privilégios, e é destruído ao expirar —
  sem exceção e sem assinatura pelo sistema. **Passkeys**
  (`docs/PASSKEYS.md`): o autenticador gera e assina dentro do
  `/secure`; chaves privadas nunca saem de lá; o app Senhas é a
  interface privilegiada; sync de passkeys é MMS, opt-in,
  criptografado de ponta a ponta. **Serviço de conta MMS**
  (`docs/MAZE_MOBILE_SERVICES.md`): `maze.account.v1` (auth, sync,
  backup, armazenamento, push, Loja, sync de passkeys) — o serviço
  pede, o kernel decide.
- **C6 Framework e apps — o que o usuário vê.** Ajustes › Segurança
  (níveis, apps desconhecidos, locais confiáveis, senha-mestre),
  Controle Administrativo (a janela só coleta a senha-mestre; a
  concessão é do kernel) e a central de segurança do Maze Recovery,
  que gerencia tudo isso. **Maze Platform Manager** (Ajustes):
  conta, apps conectados, sync, backup, armazenamento e controles
  de dados — ver, apagar, sair em todos os lugares.

**Regra única para tudo o que é sensível:** segurança, biometria,
pagamentos, passkeys e qualquer ação sensível passam pela mesma rota — a janela
só coleta a senha-mestre (ou a biometria confirmada), o kernel decide,
tudo é auditado. Nada desvia dela: nem app, nem serviço, nem a
interface. A biometria é uma autenticação do kernel, não uma afirmação
da tela; o pagamento na Loja só se completa com a concessão do kernel;
o primeiro desbloqueio após o boot exige a senha alfanumérica, antes
de digital ou rosto; uma passkey só é usada com a autorização do
usuário para aquela operação, e a chave privada nunca sai do
`/secure`.

**Limite honesto:** sem chip de hardware não há raiz de confiança em
hardware nem atestado. A garantia é software: dados criptografados
dentro do `/secure`, selado de apps/serviços/rede, chaves só da
senha-mestre, tudo auditado — e detecção + selamento se a cadeia
quebrar.

**Limite do framework LSM (verificado 2026-12-06, build #16) e
redesenho v0.2 (build #17):** os ganchos do LSM só rodam depois
das verificações clássicas do kernel — `__ptrace_may_access()`
retorna `-EPERM` antes do gancho, e `inode_permission()` roda o
DAC antes do gancho. Ou seja: o LSM não consegue auditar negações
que o DAC ou a verificação clássica já fizeram. O portão da #16
falhou por exigir linhas `maze-security:` no dmesg para esses
casos — uma exigência impossível para os ganchos. O redesenho
v0.2 divide a auditoria em dois lugares, e o portão testa cada
um onde ele vive:
- **LSM audita o que o framework deixa ele ver:** decisões de
  política via procfs, negações de ptrace onde a checagem
  clássica passou (tracador same-uid ou com `CAP_SYS_PTRACE`) e
  negações de `/secure` quando o DAC passa (defesa em
  profundidade). O gancho de ptrace é testado com um tracador
  same-uid de um daemon protegido — é o único caso de negação
  de ptrace que alcança o gancho.
- **Userspace audita as negações preemptadas:** a negação de
  abertura sob `/secure` (EACCES do DAC) e a de ptrace cross-uid
  (EPERM da checagem clássica) são registradas por quem viu o
  erro (a sonda / o runtime) no log de auditoria encadeado do
  C2 (`/secure/audit.log`, registros AUDIT2). Escolha registrada:
  o subsistema de auditoria do kernel (`CONFIG_AUDIT`, já ligado)
  NÃO foi usado porque o convidado não tem userspace de auditoria
  (sem auditd/auditctl, sem cliente netlink de regras, sem regras
  instaladas) — sem regras, o kernel não gera registros para essas
  negações. Adicionar um cliente netlink de regras ao
  maze-securityd é trabalho novo do Andar 4, não correção do C1;
  o subsistema de auditoria do kernel continua sendo o caminho
  futuro para esses registros.
- **Sutileza do dumpable no ptrace same-uid (verificado na
  primeira rodada do portão da #17, 2026-12-06):** "same-uid"
  sozinho NÃO basta para a checagem clássica passar —
  `__ptrace_may_access()` chama `task_still_dumpable()` DEPOIS
  do teste de uid e ANTES do gancho, e um alvo não-dumpable
  sem `CAP_SYS_PTRACE` no tracador leva `-EPERM` clássico. A
  sonda cai em `setuid()` (que zera o dumpable,
  `suid_dumpable=0`) e o `fork()` herda o flag zerado — a
  primeira sonda da #17 negou o ptrace same-uid com EPERM
  clássico, sem nenhuma linha `maze-security:` no dmesg, e o
  rótulo "(EPERM, LSM)" da sonda era uma suposição, não uma
  evidência. A correção é da sonda, não do kernel: o alvo
  restaura `SUID_DUMP_USER` com `prctl(PR_SET_DUMPABLE, 1)`
  antes de sinalizar prontidão. Só então a checagem clássica
  passa e o gancho do LSM roda, nega e audita. A prova de que o
  gancho rodou é a linha no dmesg, checada pelo runtime — nunca
  o rótulo da sonda.
- **Descoberta do mount `/secure`:** o `file_open` descobre
  ANTES do desvio para root (o desvio antes da descoberta deixava
  `maze_secure_sb` NULL para sempre — defeito da #16: aberturas
  non-root nunca chegam ao gancho, então só uma abertura root
  pode descobrir o mount). A identidade é o superblock (cobre
  bind mounts); o cache é limpo no `sb_umount`. O gancho
  `sb_mount` NÃO foi usado para descobrir: ele roda antes do
  novo superblock ser anexado e não o recebe, então não pode
  guardar a identidade.
- **Deadlock no gancho de ptrace (verificado na primeira rodada do
  portão da #17, 2026-12-06):** `maze_is_protected_daemon()` lia o
  nome do alvo com `get_task_comm()`, que toma `task->alloc_lock`
  — o mesmo spinlock não-recursivo que `ptrace_attach()` já segura
  via `task_lock()` durante `__ptrace_may_access()`. A primeira vez
  que o gancho foi de fato alcançado (a rodada 1 da #17 nunca
  chegou lá), o convidado travou: RCU stall com a pilha em
  `queued_spin_lock_slowpath` ← `__get_task_comm` ←
  `maze_ptrace_access_check`. Defeito latente do redesenho v0.2,
  não da sonda. A correção é do kernel: o gancho lê `task->comm`
  sem lock (`memcpy` + terminação NUL), com o caveat documentado
  de leitura rasgada numa janela estreita de renomeação (uma
  negação perdida, nunca um crash; os daemons protegidos são
  código confiável). É o único chamador de `get_task_comm` no
  arquivo; a linha de negação já lia `child->comm` direto.
- **Contagem de LSMs sem o Maze (verificado no portão de
  estabilidade da #18, 2026-12-06):** `include/linux/lsm_count.h`
  contava os LSMs upstream mas não tinha entrada para o Maze, então
  `MAX_LSM_COUNT` era 5 com 6 LSMs no kernel (capability, landlock,
  selinux, maze, ima, evm). Todo boot avisava `WARNING: ...
  append_ordered_lsm: last: out of LSM static calls!?` + Call Trace
  e o 6º LSM (EVM, `LSM_ORDER_LAST`) era descartado — `init_evm_lsm()`
  nunca rodava, então o EVM parecia inicializado (as linhas de init
  tardio imprimiam) mas não verificava nada. Pré-existente desde os
  logs de 2026-12-04, presente também na baseline congelada #14. A
  correção é do kernel: `MAZE_ENABLED` em `COUNT_LSMS`
  (`MAX_LSM_COUNT` agora 6); a linha de boot passa a listar
  `lsm=capability,landlock,selinux,maze,ima,evm` e a varredura extra
  de estabilidade volta a zero. Enfraquecer a varredura foi
  rejeitado — seria fraudar o portão.
- **Resultado do redesenho v0.2 (build #19, 2026-12-06):** portão de
  segurança PASS (23 checagens, `out/maze-security-guest.log`),
  Fase 3 19 PASS (`out/phase3-gate-19.log`), estabilidade PASS
  (5 boots + 3x reboot + instalador, `out/kernel-stability.log`),
  reprodutibilidade byte-idêntica
  (SHA256 `0b72906c6a8d61f04b20a4bb06e1b75e9f7ca8345e62f80c308da55ddabec6ec`,
  `out/kernel-repro19.log`), auditoria do defconfig 82 opções /
  0 mismatches (`out/defconfig-audit-2026-12-06-maze-lsm19.log`).
  **Baseline re-congelada na #19** (SHA256
  `2ea305a73fb14042d1ac99cea27aff03d6a8d185d8385aa5b9da25ad2e6a0044`,
  `#19 SMP Sun Dec  6 04:23:41 UTC 2026`; `out/Image-maze-build19`
  preservado; #14 preservada como baseline anterior). A #18 passou
  no portão de segurança e na Fase 3, mas falhou na estabilidade
  pelo WARNING da contagem de LSMs — sua imagem foi perdida quando
  o coordenador do Andar 3 restaurou a #14 como `out/Image-maze`
  para os próprios portões (só `out/kernel-build18.log` resta).

## O que aproveitar de outros sistemas (adaptado, como recurso próprio)

Três tipos — e só os dois primeiros entram:

1. **Código aberto incorporado:** entra no Maze, vira recurso próprio,
   mantido pelo Maze. Licença verificada antes (a licença da plataforma
   ainda está a decidir; GPL já existe no stack pelo kernel, mas
   copyleft em userspace pode obrigar abertura de código).
2. **Desenho adaptado:** o conceito vem de fora, a implementação é
   do Maze.
3. **Não entra:** ART, Binder, GMS/Play Services, framework do AOSP,
   qualquer dependência do Google ou identidade visual alheia.

| Camada | O que aproveitar | Resolve o quê no Maze |
|---|---|---|
| C1 | dm-verity, dm-crypt, fscrypt (já `=y` no defconfig; falta o uso) | boot verificado, criptografia, FBE |
| C1 | **Landlock** (não está no defconfig) | sandbox por app sem privilégio, sem esperar a política SELinux completa |
| C1 | IMA/EVM | medição de integridade do `/system` |
| C2 | **libsodium / ref10 (Ed25519)** | resolveu o placeholder SHA256 das assinaturas `.mzp`/`.mza` (Floor 1, passo 1.3, 2026-12-05) — pré-requisito do Recovery e do Maze Security |
| C2 | wpa_supplicant + DHCP (o próprio AOSP usa) | Wi-Fi, sob o serviço de rede do Maze |
| C2 | SQLite (domínio público) | banco dos apps (Notas, Calendário, Contatos, Mensagens) |
| C2 | BusyBox (já usado no emulador) | kit de ferramentas do Recovery/initramfs |
| C2 | U-Boot (Fase 4, hardware) | bootloader base, com boot verificado do Maze por cima |
| C3 | Mesa + DRM/KMS (já citado em SOC_SUPPORT.md) | pilha gráfica do compositor, sem escrever driver de GPU do zero |
| C3 | PipeWire (MIT) | roteamento de áudio/vídeo, no lugar de um AudioFlinger próprio |
| C3 | libusb | interface USB (lacuna total hoje) |
| C4 | Zygote (desenho) | processo pré-aquecido + fork por app: lançamento rápido, memória compartilhada |
| C4 | Bubblewrap/Flatpak (desenho) | sandbox por user namespace — valida o caminho do sandbox do Maze |
| C4 | Capabilities (Fuchsia, desenho) | tokens de concessão — é o desenho da rota de segurança |
| C5 | AVB (Apache 2.0, desenho) | boot verificado + A/B — cadeia de confiança do Maze |
| C5 | FBE/vold (desenho) | criptografia por arquivo e gestão de armazenamento |
| C5 | GrapheneOS (desenho) | endurecimento: rede por app, sensores, revogação automática de permissão sem uso |
| C6 | Wayland (só o protocolo, decisão a tomar) | display — economiza anos de servidor de display; o compositor continua do Maze |
| C6 | Permissões em tempo de execução (desenho) | já adotado: negar por padrão, pedir na hora |

## Ordem de trabalho (fases)

| Fase | Camada | Trabalho | Estado |
|---|---|---|---|
| A | C1 | Congelar a baseline do kernel (regressão + reprodutibilidade) | Em andamento, parado por ordem do Lucas em 2026-12-04 21:03 — retomar com ordem dele |
| B | C2 | Consolidar a base nativa (daemons, libs, logs, saúde/bateria) | Parcial — maze-init e serviços existem; consolidação pendente |
| C | C3 | HAL Maze v1.1 (câmera, sensores, áudio, NFC, USB) | Parcial — virtio OK; contratos de hardware faltando |
| D | C4 | Shadow Runtime v0.1 (spec + loader + sandbox + IPC + ciclo de vida; piloto Calculadora) | Spec pronta 2026-12-05 (passo 3.1: `docs/SHADOW_RUNTIME.md` + `docs/KOTLIN_BASE.md`); implementação TODO (passos 3.2–3.5) |
| E | C5 | Serviços sobre o runtime (update A/B, nftables, seccomp/SELinux, Maze Security, Recovery) | Parcial — base testada; endurecimento e Recovery em andamento |
| F | C6 | Framework + APIs + apps com UI real (SDK Kotlin, UI Toolkit, compositor) | Parcial — suíte especificada e headless; UI só no protótipo |

Nenhuma fase começa antes da anterior estar pronta — exceto o
trabalho de desenho (spec), que pode andar em paralelo. A Fase A é
o portão de tudo: sem kernel congelado, nenhuma camada acima é
estável de verdade.

## O que este plano NÃO muda

- Kernel C puro, Linux 6.12, fonte Debian. Sem Android, sem AOSP,
  sem Binder, sem ART, sem GMS.
- Apps em `.mzp`, assinatura só pela NSC Studios após aprovação do
  código-fonte. App de fora: 7 dias em `/sandbox`, zero privilégios,
  destruído ao expirar — sem exceção, sem assinatura pelo sistema.
- Segurança em primeiro lugar: `/secure` selado, senha-mestre sem
  desvio, biometria sempre com PIN de reserva, auditoria de tudo.
- Design Flat & Vivo, escala de cinza, ícones originais, gestos,
  fullscreen literal. Nada disso muda por causa da reconstrução.
- Firmware genérico, qualquer SoC, aparelho de referência: Moto G52 (Snapdragon 680, 4 GB RAM) — validação apenas, nunca o alvo do desenho.
  S20 descartado de vez.
- Porte virgem: núcleo genérico sem foco em nenhum aparelho; cada aparelho tem sua própria base de adaptação (BSP); o pacote de firmware recebe os dados personalizados por fabricante e modelo (ordem do Lucas, 2026-12-05).

## Como corrigir e atualizar (para você acompanhar)

1. **Achou um bug?** Descubra a camada pela tabela acima e abra o
   arquivo em "Onde você mexe". O erro mora na camada dele — não
   adianta remendar a de cima.
2. **Mudou uma camada?** Rode os testes dela no emulador e a
   regressão das Fases 1–3. Teste com log ou não vale.
3. **Nova versão?** Cada camada tem versão em `system/config/`
   (firmware 0.3.0, API 1). No hardware, mudança de camada só entra
   por update assinado via Maze Recovery, com rollback se falhar.
4. **Este documento muda junto:** se uma camada mudar de estado
   (ausente → parcial → presente), atualize a tabela e a seção dela
   aqui. O plano é o mapa — mapa desatualizado atrapalha mais que
   mapa nenhum.
