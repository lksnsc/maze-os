# Maze OS

**Sistema operacional móvel próprio, baseado em kernel Linux ARM64, independente do Android e do AOSP.**

Foco: **privacidade e segurança por arquitetura, não por aplicativo.**

> Status: **Fase 0 — Base / Arquitetura** (v0.1.0-base)
> Ambiente de testes: emuladores baseados em kernel mobile (QEMU ARM64 `virt`)
> Alvo de hardware (futuro): Qualcomm, Samsung Exynos, MediaTek, Kirin, UNISOC

## O que o Maze OS NÃO é

- Não é um port Android.
- Não é baseado em AOSP.
- Não usa ART, Binder, serviços Google, nem APK como formato nativo.
- Não é uma ROM.

## O que o Maze OS É

- Kernel Linux ARM64 original, configuração própria `maze_defconfig`.
- Plataforma própria: init próprio, IPC próprio, HAL próprio, serviços de sistema próprios.
- Suíte própria de aplicativos no formato `.mzp`.
- Compatibilidade própria: SDK Maze, não compatibilidade Android no núcleo.

## Estrutura

```
maze-os/
├── kernel/                 # Kernel Linux ARM64 + maze_defconfig
├── platform/
│   ├── hal/                # Maze HAL — abstração de hardware por SoC
│   ├── init/               # maze-init — PID 1
│   └── ipc/                # Maze IPC — comunicação entre processos
├── system/
│   ├── security/           # Permissões, sandbox, verified boot, crypto
│   ├── services/           # Serviços de sistema
│   ├── network/            # Firewall, rede, VPN
│   └── update/             # Atualização assinada A/B
├── runtime/sdk/            # SDK Maze para apps
├── apps/                   # Suíte Maze: launcher, phone, messages, browser...
├── emulator/               # QEMU ARM64 virt — ambiente de testes
├── build/                  # Build reproduzível
├── docs/                   # Arquitetura, privacidade, SoCs, roadmap
└── tests/
```

## Documentos — leia nesta ordem

1. `ARCHITECTURE.md` — arquitetura completa
2. `docs/PRIVACY_SECURITY.md` — modelo de privacidade e segurança
3. `docs/SOC_SUPPORT.md` — estratégia por SoC
4. `docs/ROADMAP.md` — fases 0 a 4

## Build rápido (emulador)

```bash
./build/build.sh --check
./build/build.sh --emulator-image
./emulator/qemu-run.sh
```

Requisitos: `aarch64-linux-gnu-gcc`, `qemu-system-aarch64`, `make`, `git`.
Sem toolchain ainda, `./build/build.sh --check` só valida o ambiente e não finge que compilou.

## Princípios

1. **Negado por padrão.** Nada acessa nada sem permissão explícita, temporária e revogável.
2. **Sem telemetria.** O sistema não envia dados para lugar nenhum.
3. **Sem conta obrigatória.** O Maze OS funciona 100% offline e sem login.
4. **Verificável.** Boot verificado, updates assinados, build reproduzível.
5. **Hardware isolado.** App nunca fala direto com hardware. Só via HAL + serviço de sistema.
6. **Um formato, um SDK.** Apps Maze são `.mzp`, com manifesto declarativo.

## Licença / estado

Projeto em fundação. Kernel Linux sob GPLv2. Plataforma Maze: a definir antes da primeira publicação.
