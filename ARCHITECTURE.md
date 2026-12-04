# Maze OS — Arquitetura v0.1.0-base

Data: 2026-12-04
Autor: NSC Studios / Lucas Nascimento
Status: Fase 0 — base aprovada para implementação

## 1. Visão

Criar um sistema operacional móvel completo, independente do Android/AOSP,
construído sobre kernel Linux ARM64, com plataforma própria de hardware,
suíte própria de aplicativos e compatibilidade própria.

O Maze OS não tenta ser “Android sem Google”. Ele tenta ser outra coisa:
um SO onde privacidade e segurança são propriedades da arquitetura,
não recursos adicionados depois.

## 2. Camadas

```
┌─────────────────────────────────────────────────┐
│  Apps Maze (.mzp)                           │
│  Launcher · Phone · Messages · Browser · Camera │
│  Files · Settings · Store                       │
├─────────────────────────────────────────────────┤
│  Maze SDK / Runtime                             │
│  UI Toolkit · App Lifecycle · Permissions API   │
├─────────────────────────────────────────────────┤
│  Serviços de Sistema                            │
│  Permission Manager · Sandbox · Crypto Vault    │
│  Network Firewall · Update Manager · Media      │
├─────────────────────────────────────────────────┤
│  Maze HAL                                       │
│  Display · Audio · Radio · Sensors · GPU        │
│  Camera · Storage · Power · NPU                 │
├─────────────────────────────────────────────────┤
│  Maze IPC + maze-init (PID 1)                   │
├─────────────────────────────────────────────────┤
│  Kernel Linux ARM64 — maze_defconfig            │
│  + Verified Boot + LSM + namespaces + seccomp   │
├─────────────────────────────────────────────────┤
│  Hardware                                       │
│  Qualcomm · Exynos · MediaTek · Kirin · UNISOC  │
└─────────────────────────────────────────────────┘
```

Regra de ouro: **uma camada só fala com a camada imediatamente abaixo,
através de uma interface definida. App nunca acessa kernel ou hardware direto.**

## 3. Kernel — Linux ARM64-mobile, original

- Base: Linux LTS **6.12** (a fixar na primeira compilação real), `ARCH=arm64`.
- Configuração: `kernel/configs/maze_defconfig`.
- Sem patches Android obrigatórios. Sem Binder, Ashmem ou Wakelocks do Android no núcleo.
  Se um dia for preciso um container de compatibilidade isolado, ele vive
  fora do núcleo, como processo comum, não como parte do SO.
- Habilitado por padrão:
  - `CONFIG_ARM64`, `CONFIG_SMP`, `CONFIG_KVM` (emulador)
  - Namespaces: PID, NET, MNT, UTS, IPC, USER, CGROUP
  - Seccomp + `CONFIG_SECCOMP_FILTER`
  - LSM: SELinux **ou** AppArmor — decisão na Fase 1. Recomendação inicial: SELinux em modo enforcing, política mínima Maze.
  - `CONFIG_DM_VERITY`, `CONFIG_DM_CRYPT`, `CONFIG_FSCRYPT`
  - `CONFIG_MODULE_SIG`, módulos assinados apenas
  - `CONFIG_VIRTIO`, `CONFIG_VIRTIO_GPU`, `CONFIG_VIRTIO_NET` (emulador)
  - `CONFIG_DRM`, `CONFIG_DRM_MSM` / `CONFIG_DRM_PANFROST` etc. só via HAL, por SoC
- Desabilitado por padrão: tudo que vaza informação, debug em produção,
  módulos não assinados, acesso direto a `/dev/mem` e similares.
- Device Tree por SoC/família, nunca um DT genérico para “todos os celulares”.
  Cada aparelho real precisa de um BSP próprio na Fase 4.

Boot:
```
Bootloader (U-Boot / UEFI) → Verified Boot → Kernel → initramfs → maze-init
```

## 4. maze-init (PID 1) — `platform/init/`

Responsabilidades, e só elas:
1. Montar filesystems essenciais (`/proc`, `/sys`, `/dev`, `/system` read-only, `/data` criptografado).
2. Verificar assinatura do sistema antes de subir serviços.
3. Subir serviços na ordem: crypto → HAL → permission manager → network → UI.
4. Supervisionar serviços (restart com limite, sem loop infinito).
5. Desligar/reiniciar de forma limpa.

Não é systemd, não é init Android. É um init mínimo, em C, auditável,
com menos de 2.000 linhas na v0.1. O esqueleto está em `platform/init/maze_init.c`.

## 5. Maze IPC — `platform/ipc/`

- Transporte: Unix sockets + memória compartilhada, com autenticação por UID do chamador.
- Toda chamada carrega: quem chama, qual serviço, qual operação, qual permissão.
- Sem chamada anônima. Sem broadcast irrestrito.
- Serviços expõem uma interface versionada, ex.: `maze.permission.v1`, `maze.camera.v1`.
- O IPC registra chamadas sensíveis em log local auditável, sem enviar para fora.

## 6. Maze HAL — `platform/hal/`

A HAL é o contrato entre sistema e hardware. É o que permite o mesmo Maze OS
rodar em SoCs diferentes sem virar um port.

Interface em `platform/hal/include/maze_hal.h`:

```c
maze_hal_display_t   // modo, brilho, vsync, composição
maze_hal_audio_t     // entrada/saída, rota, volume
maze_hal_radio_t     // celular, Wi-Fi, Bluetooth — sempre via serviço, nunca direto
maze_hal_sensors_t   // acelerômetro, giroscópio, luz, proximidade
maze_hal_gpu_t       // contexto gráfico, via DRM/Mesa
maze_hal_camera_t    // captura, via ISP do SoC
maze_hal_power_t     // bateria, carga, estados de energia
maze_hal_storage_t   // criptografia, TRIM, saúde
```

Cada SoC implementa a HAL como plugin:
```
platform/hal/soc/qualcomm/
platform/hal/soc/exynos/
platform/hal/soc/mediatek/
platform/hal/soc/kirin/
platform/hal/soc/unisoc/
```

Regras:
- Nenhum plugin HAL acessa rede.
- Nenhum plugin HAL executa código não assinado.
- Falha de um plugin não derruba o sistema — o serviço marca o hardware como indisponível.
- No emulador, a HAL é `virtio`: `virtio-gpu`, `virtio-net`, `virtio-blk`, sem SoC real.

Detalhe por SoC em `docs/SOC_SUPPORT.md`.

## 7. Serviços de sistema — `system/`

| Serviço | Função |
|---|---|
| Permission Manager | Concede/nega/revoga. Permissão é temporária, por uso, com expiração. |
| Sandbox Manager | Cria namespaces + seccomp + política LSM por app. |
| Crypto Vault | Chaves no Keystore Maze, nunca em arquivo comum. |
| Network Service + Firewall | Todo tráfego passa por firewall. Bloqueio por app, por domínio, por padrão. Sem bypass. |
| Media Service | Áudio/vídeo via HAL, com permissão explícita. |
| Location Service | Localização só com permissão ativa, com modo aproximado por padrão. |
| Update Manager | Update A/B assinado, rollback automático se falhar. |
| Store Service | Instala `.mzp` só assinado e verificado. Sem instalação silenciosa. |

Todos rodam como usuários separados, com o mínimo de privilégio.
Nenhum serviço roda como root depois do boot, exceto o init.

## 8. Runtime e apps — formato `.mzp`

Especificação completa: `docs/APP_FORMAT_MZP.md`. Ferramenta: `tools/mzp.py` (`pack` / `verify` / `info`).
App de exemplo: `apps/launcher/` → `out/launcher.mzp`.

- App Maze = pacote assinado com manifesto declarativo.
- Manifesto (`runtime/sdk/maze_app_manifest.json` — exemplo):
  - id, nome, versão, autor, assinatura
  - permissões pedidas (e por quê, em texto legível)
  - sem permissão implícita, sem permissão permanente por padrão
- Ciclo de vida: instalado → verificado → sandbox criado → executado → morto sem deixar processo fantasma.
- Linguagens:
  - Sistema / HAL / serviços críticos: **C e Rust**
  - Apps / UI: **Kotlin** (linguagem principal do NSC) via SDK Maze, com UI Toolkit próprio
  - Kernel: **C**
- UI: compositor próprio sobre DRM/KMS + Mesa. Sem depender de SurfaceFlinger.
  Design system Maze: a definir na fase de apps, com base no visual aprovado pelo usuário.

Suíte v1.0 (especificação completa em `docs/NATIVE_APPS.md`):
Telefone (discador + Contatos), Mensagens (SMS, RCS, chat ao vivo),
Navegador (extensões, adblock + VPN), Câmera (foto, vídeo, retrato,
macro, Pro), Calendário, Bloco de notas, Gravador de voz, Arquivos
(ZIP/RAR), Maze Store (protótipo), Música (equalizador), Relógio
(alarme, cronômetro, temporizador, sono, hora mundial), Email,
Calculadora (0 permissões) e Configurações (setores com título, ícone
e subtítulo). Tudo nativo, tudo integrado via SDK/IPC/serviços —
nenhum app acessa outro app ou o hardware diretamente.

Fora do escopo da v1.0: compatibilidade com APK, conta em nuvem, assistente por voz com nuvem.

## 9. Segurança — resumo

Modelo completo em `docs/PRIVACY_SECURITY.md`. Resumo:

- Verified Boot em toda a cadeia.
- `/system` read-only + dm-verity. `/data` criptografado por padrão.
- Sandbox por app: namespaces + seccomp + LSM + filesystem privado.
- Permissões negadas por padrão, concedidas por uso, revogáveis a qualquer momento.
- Sem telemetria, sem analytics, sem ID de publicidade.
- Firewall no sistema, VPN sempre permitida, Tor como opção futura — não como dependência.
- Updates assinados, com rollback.
- Sem root para apps. Sem acesso a `/dev`, câmera, microfone, localização ou contatos sem permissão ativa na tela.

Ameaças assumidas: app malicioso, rede hostil, aparelho roubado, update adulterado.
Ameaças fora do escopo inicial: ataque físico com laboratório, backdoor de hardware do SoC.

## 10. Ambiente de testes — emulador

Alvo da Fase 1:
- QEMU `qemu-system-aarch64`, máquina `virt`, CPU `cortex-a76` ou `max`.
- Kernel Maze + initramfs mínimo + rootfs Maze.
- `virtio-gpu`, `virtio-net`, `virtio-blk`, `virtio-input`.
- Critério de sucesso da Fase 1: **boot até o launcher Maze no emulador, com 0 permissões pedidas no boot.**

Scripts em `emulator/qemu-run.sh`. Nada de hardware real antes de passar no emulador.

## 11. Build — `build/`

- Cross-compile: `aarch64-linux-gnu-`.
- Build reproduzível: mesma entrada, mesma saída, com hash registrado.
- `build/build.sh --check` valida toolchain sem compilar nada de mentira.
- Artefatos da Fase 1: `Image`, `initramfs.cpio.gz`, `rootfs.img`, `maze-emulator.img`.
- Nada é publicado sem assinatura.

## 12. O que NÃO fazer

- Não copiar código do AOSP para “acelerar”.
- Não incluir blob fechado sem isolar, documentar e marcar como risco.
- Não adicionar permissão permanente “só para testar”.
- Não criar conta, nuvem ou telemetria “temporária”.
- Não prometer suporte a um modelo de celular sem BSP e testes naquele modelo.

## 13. Próximos passos (Fase 1)

1. Fixar Linux 6.12 LTS e validar `maze_defconfig` no QEMU.
2. Completar `maze-init` até subir serviços mínimos.
3. Implementar HAL `virtio` + IPC v1.
4. Boot até shell Maze no emulador.
5. Depois: launcher mínimo + Permission Manager.

Ver `docs/ROADMAP.md`.
