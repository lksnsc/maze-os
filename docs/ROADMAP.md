# Maze OS — Roadmap

## Fase 0 — Base (atual, v0.1.0-base)
- [x] Arquitetura definida
- [x] Estrutura do projeto criada
- [x] Modelo de privacidade/segurança definido
- [x] Estratégia por SoC definida
- [x] HAL, IPC e init especificados

## Fase 1 — Boot no emulador
Critério de saída: boot até shell/launcher Maze no QEMU ARM64.
Primeiro boot: **PASS em 2026-12-04** — ver `docs/EMULATOR_TEST.md` (kernel Debian 6.12.117 pre-compilado; compilar com `maze_defconfig` ainda pendente).
- Fixar Linux 6.12 LTS, validar `maze_defconfig` — pendente: primeiro boot usou kernel pre-compilado Debian 6.12.117; compilacao com `maze_defconfig` ainda nao foi feita
- [x] `maze-init` funcional (montagens, serviços mínimos) — v0.1: montagens + runtime; servicos (crypto/HAL/permission/network/UI) ainda nao existem
- HAL virtio + IPC v1
- [x] Rootfs mínimo + initramfs
- [x] Teste de boot: PASS em 2026-12-04 (ver `docs/EMULATOR_TEST.md`)
- Testes: reinício, falha de serviço sem travar o sistema

## Fase 2 — Sistema mínimo
Critério de saída: launcher + configurações + 1 app funcionando no emulador.
- Permission Manager + Sandbox Manager
- Crypto Vault + `/data` criptografado
- Network Service + Firewall
- Maze SDK v0.1 + 1 app `.mzp` de exemplo
- UI Toolkit mínimo + compositor

## Fase 3 — Suíte Maze
Critério de saída: suíte completa usável no emulador.
- Telefone, Mensagens, Navegador, Câmera, Calendário, Notas, Gravador,
  Arquivos (ZIP/RAR), Maze Store, Música (equalizador), Relógio, Email,
  Calculadora, Configurações — especificados em `docs/NATIVE_APPS.md`
- Update Manager A/B assinado
- Loja com verificação de assinatura
- Testes de privacidade: app sem permissão não acessa nada

## Fase 4 — Hardware real
Critério de saída: 1 aparelho de referência bootando Maze OS.
- Escolher aparelho de referência
- BSP + device tree + HAL daquele SoC
- Testes de bateria, rádio, câmera, sensores naquele modelo
- Só depois: segundo modelo

## Fora do roadmap v1.0
- Compatibilidade com APK (só como container isolado, se um dia existir)
- Conta em nuvem, backup em nuvem
- Assistente com nuvem
