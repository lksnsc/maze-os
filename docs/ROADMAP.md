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

## Fase 4 — Hardware real (em preparação, 2026-12-04)
Critério de saída: firmware genérico utilizável no dia a dia em smartphones Android (qualquer SoC), validado em aparelho de referência A DEFINIR + emulador.
Plano completo: `docs/PHASE4.md`.
- [x] Escolher aparelho de referência — ~~Samsung Galaxy S20 `x1s`
  (SM-G980F, Exynos 990)~~ **DESCARTADO em 2026-12-04 (ordem do Lucas); referência A DEFINIR**
- [ ] Portão: baseline do kernel congelada (agente de estabilização;
  build #6 + regressão + reprodutibilidade) — **ainda fechado**
- [ ] Decisão de kernel do BSP: a definir com o novo aparelho de referência (pesquisa Exynos 990/6.13+ fica só como pesquisa, não é o alvo)
- [ ] Bancada: aparelho dedicado + backup completo (dump + EFS)
- [ ] Bootloader: OEM unlock + lk3rd (`fastboot oem
  enable-mainline-quirks`) — Knox 0x1 permanente, só com aprovação
  explícita do Lucas; nunca no telefone diário sem ela
- [ ] BSP + device tree + HAL daquele SoC (etapas 4.5–4.9)
- [ ] Testes de bateria, rádio, câmera, sensores naquele modelo
  (escopo v1: bateria + Wi-Fi/BT; modem/câmera/áudio fora do v1)
- [ ] Partições + dm-verity/dm-crypt/FBE no hardware; update A/B
  adaptado ao particionamento do aparelho escolhido
- Só depois: segundo modelo

## Fora do roadmap v1.0
- Compatibilidade com APK (só como container isolado, se um dia existir)
- Conta em nuvem, backup em nuvem
- Assistente com nuvem
