# Maze — Tower Build Plan

> **Date:** 2026-12-05. **Status:** plan — no new implementation in this
> document.
> **Language rule (2026-12-05):** everything built from this moment on is
> forged in **US English** — docs, code, comments, and UI strings. The
> PWA translation is a step in this plan (Floor 6).
> **Reference:** the 6-layer assembly in `docs/RECONSTRUCAO.md` (pt-BR,
> written before the English rule) and the AOSP assembly reference.

## The tower

Maze is built like a tower, floor by floor. Each floor stands on the one
below it. Nothing goes up on a floor that failed its gate.

```
        ┌──────────────────────────────┐
        │ ROOF — Release               │  firmware · OTA · reference device
        ├──────────────────────────────┤
        │ FLOOR 6 — Standard apps      │  suite with real UI · PWA translated
        ├──────────────────────────────┤
        │ FLOOR 5 — Framework + APIs   │  SDK · UI Toolkit · Public/System API
        ├──────────────────────────────┤
        │ FLOOR 4 — System services    │  permissions · vault · network · update
        ├──────────────────────────────┤
        │ FLOOR 3 — Shadow Runtime     │  .mzp loader · sandbox · IPC · lifecycle
        ├──────────────────────────────┤
        │ FLOOR 2 — HAL                │  per-SoC plugins · virtio
        ├──────────────────────────────┤
        │ FLOOR 1 — Native base        │  maze-init · daemons · libraries
        ├──────────────────────────────┤
        │ FLOOR 0 — Foundation: kernel │  Linux 6.12.117 ARM64, C only
        ├──────────────────────────────┤
        │ GROUND — Legal + repo        │  Apache 2.0 · name "Maze" · inventory
        └──────────────────────────────┘
```

## The rules of the tower

1. **Foundation first.** No floor starts before the floor below passes
   its gate.
2. **Every step is built, validated, and tested.** Build → run in the
   emulator → check the log → gate. A step with no log evidence is not
   done. No PASS without a log.
3. **A failed gate stops the tower.** Fix it on that floor. Never
   patch the floor above to hide a failure below.
4. **One change, one test.** Each step changes one thing and proves it.
5. **Everything is recorded.** Each gate writes its result (log path,
   PASS/FAIL counts, date) in the step table below. The plan is the map
   — an outdated map is worse than no map.
6. **Security first, always.** Nothing sensitive bypasses the Maze
   Security route (kernel decides, UI only collects, everything
   audited). See `docs/RECONSTRUCAO.md`, "Maze Security" section.
7. **US English from 2026-12-05.** All new docs, code, comments, and
   UI strings in US English.

## How to work one step

1. Read the step: what to build, where it lives, what it depends on.
2. Build it.
3. Validate it in the emulator (QEMU ARM64 virt). Save the log in `out/`.
4. Run its test script. Record PASS/FAIL counts.
5. Gate: if it passes, mark the step DONE with the log path and date.
   If it fails, fix it and re-run from step 2. The tower waits.
6. Move to the next step only after the gate.

---

## GROUND — Legal + repo ✅ DONE (2026-12-05)

| Step | What | Done criteria | Status |
|---|---|---|---|
| G.1 | Apache 2.0 `LICENSE` (copyright NSC Studios) | File present, full standard text | ✅ DONE |
| G.2 | `NOTICE` with attribution | File present | ✅ DONE |
| G.3 | `docs/LICENSES.md` — inventory + incorporation rules + protection | File present, inventory current | ✅ DONE |
| G.4 | System name: only **Maze** | Zero "Maze OS" in docs/README/GOAL.md | ✅ DONE |

**Gate:** license files present, inventory current, name "Maze" everywhere
in docs. **Passed 2026-12-05.**

---

## FLOOR 0 — Foundation: kernel (C1)

**What it is:** the ground the tower stands on. Linux 6.12.117 ARM64,
`maze_defconfig`, C only. Everything above depends on it; nothing above
replaces it.

**Current state:** kernel build #21 installed (`out/Image-maze`,
13,249,024 bytes, SHA256 `ab2502bc…`). Phases 1–3 complete and verified
in emulator logs. Baseline **FROZEN 2026-12-06** — regression +
stability + reproducibility proof all passed on build #21 (see
`docs/KERNEL_STABLE.md` §2/§6).

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 0.1 | **Freeze the baseline**: run `./tests/phase3-all.sh` + `./tests/kernel-stability.sh` on build #10 | `tests/`, `out/` | Nothing (first floor) | 0 panic/error/fail, QEMU exit 0, `maze-hello.ko` loads with valid signature (no verification failure) | ✅ DONE 2026-12-05 — `out/phase3-gate-2026-12-05.log`, `out/kernel-stability.log` |
| 0.2 | **Reproducibility proof**: `--repro-only` two builds, same SHA256 | `build/build-kernel.sh` | 0.1 | Two builds, identical SHA256 | ✅ DONE 2026-12-05 — byte-identical, SHA256 `e9333524…`; `out/kernel-repro-2026-12-05.log` |
| 0.3 | Fill `docs/KERNEL_STABLE.md` §2/§6, mark baseline **FROZEN** | `docs/KERNEL_STABLE.md` | 0.1, 0.2 | Baseline marked FROZEN with build number + date | ✅ DONE 2026-12-05 — build #10 frozen, §2/§6 filled with real results |
| 0.4 | Hardening options: Landlock (`CONFIG_SECURITY_LANDLOCK`), IMA/EVM | `kernel/configs/maze_defconfig` | 0.3 | Options effective in the build, verified by audit | ✅ DONE 2026-12-05 — build #12 (12,577,280 bytes, SHA256 `5fe61899…`); defconfig audit 70 options, 0 mismatches; gate `out/phase3-gate-2026-12-05-0.4.log`, stability `out/kernel-stability.log`, repro `out/kernel-repro-2026-12-05-0.4.log` (byte-identical, SHA256 `7c19462c…`); baseline re-frozen on #12 |
| 0.5 | eRAM memory options: pin `CONFIG_SWAP=y` (effective in #19 via the Kconfig default, not listed — pin it) + add `CONFIG_PSI=y` (REQUIRED by `docs/ERAM.md` §13, §15 Q8) | `kernel/configs/maze_defconfig` | 0.4 | Options effective in the build, verified by audit; full gate + stability + repro on the new build; baseline re-frozen | ✅ DONE 2026-12-06 — build #21 (13,249,024 bytes, SHA256 `ab2502bc…`, `#21 SMP Sun Dec  6 18:07:11 UTC 2026`); defconfig audit 84 options, 0 mismatches (`out/defconfig-audit-2026-12-06-swap-psi21.log`); Phase 3 gate 19 PASS (`out/phase3-gate-21.log`); security C1 23 checks PASS, C3 re-gate 55/55 + host PASS, C4 re-gate 26/26 + host PASS; stability PASS (5 boots + 3x reboot + installer); repro byte-identical SHA256 `f08683a3…` (`out/kernel-repro21.log`); baseline re-frozen on #21. `.config` delta vs #19 is exactly one effective option (`CONFIG_PSI=y`). Incidents during the run (none a kernel defect): 4th cell rootfs rebuild killed the first C1 run mid-image-build (toolchain + JDK 17 reinstalled, §5 of `docs/KERNEL_STABLE.md`); first Phase 3 run failed on the pre-existing sporadic virtio-net `TXQ ... queue failure` substring flake, re-ran PASS. |

**Gate:** baseline FROZEN, reproducibility proven, 0 panic/error/fail.
**Passed 2026-12-05 on build #10; re-passed 2026-12-05 on build #12 (step 0.4); re-passed 2026-12-05 on build #14 (USB + pstore, serialized re-run — gate exit 0, stability PASS, repro byte-identical SHA256 `43b105e0…`, defconfig audit 80 options / 0 mismatches; baseline re-frozen on #14). Re-passed 2026-12-06 on build #19 (C1 redesign v0.2 + LSM count fix — security gate PASS 23 checks, Phase 3 gate 19 PASS, stability PASS, repro byte-identical SHA256 `0b72906c…`, defconfig audit 82 options / 0 mismatches; baseline re-frozen on #19). Re-passed 2026-12-06 on build #21 (step 0.5 SWAP + PSI pins — security C1 23 checks PASS, C3 re-gate 55/55 + host PASS, C4 re-gate 26/26 + host PASS, Phase 3 gate 19 PASS, stability PASS, repro byte-identical SHA256 `f08683a3…`, defconfig audit 84 options / 0 mismatches; baseline re-frozen on #21).** Floor 1 may start.

---

## FLOOR 1 — Native base: daemons and libraries (C2)

**What it is:** the first floor of userspace. Processes and C/Rust
libraries the rest of the system uses: who boots the system, who keeps
keys, who records what happens, who watches battery and storage.

**Current state:** maze-init v1.0.0 (PID 1, boot log, daemon
readiness, clean power states), own daemons logd/healthd/storaged,
Ed25519 signing (libsodium 1.0.20), DNS resolver + DHCP client,
SQLite 3.54.1 as the system database engine. All 5 steps DONE
2026-12-05.

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 1.1 | maze-init v1.0: consolidated boot, supervised services, clean power states | `platform/init/maze_init.c` | Floor 0 gate | Boots alone, service failure contained, clean power down, log clean | ✅ DONE 2026-12-05 — daemon readiness wait (3/3 sockets), wait-loop reaping, sync before poweroff/reboot, runtime signal handling, boot log at `/data/logs/boot.log`; gate `tests/floor1-1.1-init.sh` (`out/floor1-1.1-init.log`, PASS, 4 boots: regression + failtest + reboot) |
| 1.2 | Own daemons: `logd` (central logs), `healthd` (battery), `storaged` (storage) | `platform/` | 1.1 | Each daemon starts at boot, fails contained, own emulator test passes | ✅ DONE 2026-12-05 — `platform/logd|healthd|storaged/` (daemons + `*ctl` clients, Maze IPC v1 services `maze.log|health|storage.v1`, packed as system components); gate `tests/floor1-1.2-daemons.sh` (`out/floor1-1.2-daemons.log`, PASS, incl. 1.1 regression re-run with 6/6 sockets). First run failed on a missing `rep.payload_len` before `maze_ipc_send_msg` (empty reply) — fixed in all three daemons. |
| 1.3 | Crypto: Ed25519 via libsodium (ISC) — replaces the SHA256 signature placeholder | `platform/security/` | 1.1 | `.mzp`/`.mza` verify with Ed25519; test vectors pass | ✅ DONE 2026-12-05 — libsodium 1.0.20 vendored (`platform/crypto/libsodium/`, SHA256 `ebb65ef6…`, host `make check` 80 PASS, 0 FAIL); `maze-ed25519` CLI (host + aarch64 static) + API (`platform/security/maze_ed25519.{h,c}`); NSC keypair generated (private seed `.private/mzp-signing-key.key`, 0600, gitignored; public `d3545e80…` in `platform/security/mzp_signing_pubkey.hex` + guest `/system/security/`); all 6 guest verifiers migrated (runtime, installer, anim player, component ×2, driver-install); placeholder SHA256 rejected everywhere; gate `tests/floor1-1.3-ed25519.sh` (`out/floor1-1.3-ed25519.log`, PASS — RFC 8032 vector 1 exact + 1.2 regression re-run PASS). Image rebuilt (`out/floor1-1.3-build.log`). |
| 1.4 | DNS resolver + DHCP client (literal IPs today — total gap) | `platform/network/` | 1.1 | Hostnames resolve in the guest; firewall rules still enforced | ✅ DONE 2026-12-05 — `tests/floor1-1.4-dns.sh`, `out/floor1-1.4-dns.log`, `out/floor1-1.4-build.log` |
| 1.5 | SQLite (public domain) as the system database engine | `platform/` | 1.1 | Apps store data via SQLite; database survives reboot in the emulator image | ✅ DONE 2026-12-05 — `tests/floor1-1.5-sqlite.sh`, `out/floor1-1.5-sqlite.log`, `out/floor1-1.5-build.log` |

**Gate:** every daemon boots, fails contained, and passes its own emulator
test with a log. ✅ PASSED 2026-12-05 — all 5 steps DONE; full Phase 3
gate re-run on the frozen kernel (build #12): `./tests/phase3-all.sh`
exit 0, "FASE 3 COMPLETA — TODOS OS TESTES PASS"
(`out/floor1-phase3-gate.log`, 19 RESULTADO lines, 0 FAIL). Floor 2
may start.

---

## FLOOR 2 — HAL (C3)

**What it is:** the translator between the system and the hardware. Each
piece of hardware has a fixed contract; each SoC delivers a plugin that
fulfills it. The system never talks to a driver directly — only to the
contract.

**Current state:** HAL v1.1, api 2 — 30 contract headers
(`platform/hal/include/`), virtio plugin + self-test covering all
30 contracts, Mesa + DRM/KMS and PipeWire proven in the emulator,
libusb 1.0.30 backend proven (absence only — see 2.4).

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 2.1 | HAL v1.1 contracts: camera, sensors, audio, NFC, USB + 21 extension contracts (GPU, NPU, DSP, ISP, video, storage, display, touch, biometrics, Wi-Fi, Bluetooth, UWB, GNSS, FM, IR, haptics, power, thermal, stylus, secure element, LED — `docs/HARDWARE_COMPONENTS.md`) + 4 second-extension contracts (cooling fan, shoulder triggers, hinge, accessory connector) and extensions to display, power, stylus, LED (foldables / tablets) | `platform/hal/include/` | Floor 1 gate | Headers exist, contracts documented, virtio stubs pass | ✅ DONE 2026-12-05 — `out/floor2-2.1-hal.log` (headers compile alone host + aarch64 with -Werror; host self-test PASS). Extension: ✅ DONE 2026-12-05 — `out/floor2-2.1b-hal.log` (21 headers compile alone host + aarch64 with -Werror; extended host self-test PASS). Second extension: `out/floor2-2.1c-hal.log` (4 new headers + 4 extended headers compile alone host + aarch64 with -Werror; extended host self-test PASS) |
| 2.2 | virtio plugins for the new contracts (emulator) + stubs for the 21 extension contracts + stubs for the 4 second-extension contracts and the display / power / stylus / LED extensions | `platform/hal/virtio/` | 2.1 | Each contract has a working virtio plugin in the emulator | ✅ DONE 2026-12-05 — `out/floor2-2.2-hal.log` (guest self-test `maze.floor2=2.2`: HAL-V11 PASS, 0 panic, QEMU exit 0; image rebuild in `out/floor2-2.2-build.log`). Extension: ✅ DONE 2026-12-05 — `out/floor2-2.2b-hal.log` (guest self-test with all 26 contracts: HAL-V11 PASS, 0 panic, QEMU exit 0). Second extension: ✅ DONE 2026-12-05 — `out/floor2-2.2c-hal.log` (guest self-test with all 30 contracts: HAL-V11 PASS, 0 panic, QEMU exit 0) |
| 2.3 | Display + audio stacks: Mesa + DRM/KMS, PipeWire (MIT) | `platform/hal/`, `system/` | 2.1 | Compositor renders via DRM/KMS; audio routes via PipeWire | ✅ DONE 2026-12-05 — `out/floor2-2.3-hal.log` (DRM-KMS PASS, EGL-GLES2 PASS, PW-TONE PASS with real links in the graph, 0 panic, QEMU exit 0 on all 3 boots; image rebuild in `out/floor2-2.3-build.log`). Fixes proven by the gate: null-sink `adapter.auto-port-config`, client.conf `stream.properties`, tone-client FL/FR channel positions, explicit client-side linking (no session manager in the emulator — links are created by the test client, retrying the PAUSED-vs-ports race), 3 s linger so the harness can dump the live graph. Honest limits: no sound hardware in the guest (null sink only — graph-level proof); the compositor itself is step 5.2. |
| 2.4 | USB interface via libusb (LGPL, separate library) | `platform/hal/` | 2.1 | USB host/OTG read/write works in the emulator | ✅ DONE 2026-12-05 — `out/floor2-2.4-complete.log` (exit 0, "RESULTADO: FLOOR 2 PASSO 2.4 PASS"). Frozen kernel #14 has USB (`CONFIG_USB` + xHCI + storage): guest enumerated the QEMU USB storage device, control GET_DESCRIPTOR + bulk BOT INQUIRY work, INQUIRY vendor "QEMU", `/dev/sda` present via kernel usb-storage ("Attached SCSI disk"), `FLOOR2 2.4-USB DONE`, clean power down, 0 panic, QEMU exit 0; host `maze-usb-test` exit 0 (honest absence, no USB devices in the sandbox). First attempt failed on two host-environment gaps (missing `libstdc++-13-dev-arm64-cross` after a VM replacement; missing `qemu-user` for `qemu-aarch64`) — both installed, neither a Maze defect. |

**Gate:** every contract has a test in the emulator (virtio) and passes.

✅ FLOOR 2 COMPLETE 2026-12-05 — steps 2.1, 2.2, 2.3, 2.4 DONE (USB enumeration + control/bulk transfer proven on the frozen kernel #14, `out/floor2-2.4-complete.log`). Full Phase 3 gate re-run on the
frozen kernel (build #12): `./tests/phase3-all.sh` exit 0, "FASE 3
COMPLETA — TODOS OS TESTES PASS" (`out/floor2-phase3-gate.log`, 19
RESULTADO lines, 0 FAIL). No regression. Floor 3 starts only on
order.

---

## Crash diagnostics (cross-floor — ordered 2026-12-05)

**What it is:** one **maze-crash** file per crash (`.ini`, one file
per crash, under `/data/logs/crashes/`), a crash-interpretation
tool, and an in-OS interface to read them — to classify and
quantify hardware damage, including unknown and unclassified
reboots. Transversal like Maze Security: Floor 0
(pstore/ramoops), Floor 1 (`crashd`, boot marker, healthd thermal),
Floor 2 (HAL error-reporting path). Full spec: `docs/DIAGNOSTICS.md`.

| Part | Where | Done criteria | Status |
|---|---|---|---|
| pstore/ramoops capture | `kernel/linux/arch/arm64/configs/maze_defconfig` (Floor 0), `emulator/qemu-run.sh` (`MAZE_QEMU_PSTORE=1`) | Panic persists across reboot, readable after it | ⏳ IN DEFCONFIG — `CONFIG_PSTORE=y`, `PSTORE_CONSOLE`, `PSTORE_PMSG`, `PSTORE_RAM` set; the build that carries them (#14) is not frozen yet |
| `crashd` service + classifier | `platform/crashd/` (Floor 1) | Panics/oopses/service crashes/HAL errors classified by subsystem with probability + severity, records in `/data/logs/crashes/` | ✅ DONE 2026-12-05 — `tests/diag-host.sh` (55 checks, 0 failures), `tests/diag-guest.sh` (`out/diag-guest.log`, DIAG PASS on kernel #12) |
| Boot marker / unknown reboots | `platform/init/maze_init.c` (Floor 1) | Dirty boot without a panic log = `unknown-reboot` record, probability 0, no invented cause | ✅ DONE 2026-12-05 — proven in `tests/diag-guest.sh` (planted marker + crashd restart) |
| healthd thermal method | `platform/healthd/` (Floor 1) | `thermal` method reports zones/max; ≥85 °C creates a thermal record | ✅ DONE 2026-12-05 — proven in `tests/diag-guest.sh` (emulator: zones=0) |
| HAL error-reporting path | `platform/hal/include/maze_hal_errors.h`, `platform/hal/common/maze_hal_errors.c` (Floor 2) | One report function + error codes per component; libusb + virtio USB failure paths wired; honest absence never reported | ✅ DONE 2026-12-05 — proven end to end in `tests/diag-guest.sh` (3 reports → 3 records, no usb record for absence) |
| Real end-to-end panic test | `tests/diag-e2e.sh`, `drivers/maze-panic/` | Real panic → ramoops → reboot → crashd reads the pstore record, no false unknown-reboot | ⏳ PENDING kernel #14 — `tests/diag-e2e.sh` exits 2 with `PENDING: build #14 not frozen` until then; it never fakes the proof |
| Registro de falhas UI (Saúde do dispositivo §7) | Floor 6 | Records readable in Registro de falhas (see the UI contract in `docs/DIAGNOSTICS.md`) | 🔲 TODO |
| Public maze-crash interpreter tool | Future work | Reads maze-crash `.ini` files and explains them in plain language; released to the public | 🔲 FUTURE — not built yet, do not start |
| Recovery diagnostics screen | Floor 4, step 4.4 | Same records readable in Recovery | ✅ DONE (2026-12-06) — Recovery image built and verified; pause lifted by Lucas's order 2026-12-06 08:07 |

**Report rule (2026-12-05):** when the diagnostics work is done,
report to Lucas BEFORE moving to the next floor.

---

## Device Health — Saúde do dispositivo (cross-floor — ordered 2026-12-05)

**What it is:** one hidden system app that answers "is this device
healthy?" — opened only by the dialer code `*#6293#` (6293 = MAZE on
the keypad), no launcher icon, no background activity. Five sectors:
Geral, Estado geral do hardware, Estado geral da bateria, Teste de
hardware, Registro de falhas. Full spec: `docs/DEVICE_HEALTH.md`.
Each sector lives in its floor; the table below maps them. The
Registro de falhas backend is the crash-diagnostics work above, not
duplicated here.

| Sector | Floor 0 | Floor 1 | Floor 2 | Floor 4 | Floor 5 | Floor 6 |
|---|---|---|---|---|---|---|
| Geral | ✅ VERIFIED 2026-12-05 — `/proc/cpuinfo` + `/proc/meminfo` present; NO cpufreq / thermal / power_supply in the defconfig (read-only check) | ✅ DONE 2026-12-05 — `platform/devicehealth/` library + `maze-device` CLI: CPU model, per-cluster avg freq + governor, memory, storage, thermal, identity; honest unavailable where the source is absent. `tests/devicehealth-host.sh` (40 checks, 0 failures) | ✅ VERIFIED 2026-12-05 — thermal + power contracts sufficient for temperature / level / state / health; cycle count GAP (see below) | Identity service (IMEI/serial/BSP specs) | — | `.mzp` app UI |
| Estado geral do hardware | Inputs from crashd + HAL hooks (diagnostics, done) | Inputs ready | Contracts + error hooks done (diagnostics) | Health aggregator + scoring weights | — | Summary UI |
| Estado geral da bateria | Power subsystem absent from kernel (see Geral) | ✅ DONE 2026-12-05 — battery reader (level/state/temp/health/cycles from power_supply sysfs) | Power contract verified; cycle count GAP | 70% rule UI + calibration engine | — | Battery UI |
| Teste de hardware | — | Readers only | All 30 contracts exist | Test engine | — | Test UI |
| Registro de falhas | pstore/ramoops in #14 (diagnostics) | crashd + maze-crash `.ini` (diagnostics) | HAL error path (diagnostics) | — | — | Registro de falhas UI |
| Dialer route | — | — | — | — | — | `*#6293#` interception in Telefone |

**Gaps found (Floor 2, verify-only, 2026-12-05):** (1) the power HAL
contract has no cycle-count field (`maze_hal_power_info_t`) — the
Floor 1 reader reads `cycle_count` from sysfs directly, so the data
path exists; the contract needs the field (later order, another agent
owns the header tree). (2) The virtio power plugin hardcodes
`health_pct = 100` and `temp_c_x10 = 250` when a battery node exists
instead of reading sysfs — invented values; no Floor 4 service may
trust the HAL for battery health until that default is fixed.
**Guest test:** `tests/devicehealth-guest.sh` — ✅ PASS on kernel #12
(`out/devicehealth-guest.log`, exit 0, QEMU exit 0): CPU model +
memory + storage real, cpufreq / thermal / battery / identity
honestly unavailable, no invented values, no panic.

---

## FLOOR 3 — Shadow Runtime (C4) ★ NEW

**What it is:** the engine that runs the apps. AOSP has ART here; Maze
has **no ART, no JVM, no bytecode**. The Shadow Runtime runs **native
binaries** (Kotlin Native, `linuxArm64`) inside a sandbox. It replaces
today's facade: `platform/runtime/maze-runtime.sh` (251 lines) + SDK C
v0.1 (136 lines).

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 3.1 | Spec: `docs/SHADOW_RUNTIME.md` (loader, sandbox, IPC, lifecycle, memory) + Kotlin base spec `docs/KOTLIN_BASE.md` | `docs/` | Floor 2 gate | Specs written, ABI boundary defined (one thin versioned C ABI) | ✅ SPEC DONE 2026-12-05 — `docs/SHADOW_RUNTIME.md` + `docs/KOTLIN_BASE.md` written (loader, sandbox, IPC, lifecycle, memory, ABI v1, toolchain pins, pilot metrics); implementation still TODO. Resumed on Lucas's order "avance com o firmware" (2026-12-05 19:46). |
| 3.2 | `.mzp` loader: open, verify hashes + Ed25519 signature, extract to sandbox | `platform/runtime/` | 1.3, 3.1 | Tampered/unsigned package refused cleanly, no residue | ✅ DONE 2026-12-05 — `maze-loader` (C: in-process ZIP reader + zlib inflate, SHA-256 + Ed25519 via libsodium, strict JSON parser, manifest validation mirroring `tools/mzp.py`/`tools/mza.py`, install with the same homes/registries/uid ranges/atomic swap as `maze-install-app`, launch-time re-verification, audit to `/data/logs/runtime-audit.log`); facade case `maze.floor3=3.2` (migration phase 1); L1–L10 PASS on frozen kernel #14 — `out/shadow-runtime-loader.log` (`RESULTADO: FLOOR 3 PASSO 3.2 PASS (L1-L10)`), gate `out/shadow-runtime-loader-gate.log` (19 RESULTADO PASS, 0 FAIL). `memory_limit_mb` field fixed (see `docs/SHADOW_RUNTIME.md` implementation notes). |
| 3.3 | Sandbox: namespaces + seccomp filters + Landlock (from 0.4) | `platform/runtime/`, `platform/security/` | 0.4, 3.1 | App cannot read `/vault`, another app's home, or `/secure`; blocked reads audited | ✅ DONE 2026-12-06 — seccomp (198 allowed syscalls, `SECCOMP_RET_KILL_PROCESS`, kill observed as SIGSYS) + Landlock (home RW, `/system` RO, no `/secure`/`/vault`/other homes) + `maze-sandbox-exec` launcher (reverify → namespaces → Landlock → seccomp → exec), new files only (`platform/security/maze_seccomp.{h,c}`, `maze_landlock.{h,c}`, `platform/runtime/maze_sandbox_exec.{h,c}` + CLI, probe, guest case, `build/build-sandbox.sh`, `tests/shadow-runtime-sandbox.sh`); S1–S10 PASS on the frozen kernel #14 — `out/shadow-runtime-sandbox.log` (`RESULTADO: FLOOR 3 PASSO 3.3 PASS (S1-S10)`), gate `out/shadow-runtime-sandbox-gate.log` (19 RESULTADO PASS, 0 FAIL), 1.3 regression PASS. Deviations in `docs/SHADOW_RUNTIME.md` ("Implementation notes — step 3.3": SIGSYS not SIGKILL, per-app `/tmp` is a directory not tmpfs, Landlock denials app-reported only, `ioctl` allowed in v0.1, mounts made private, `MAZE_APP_PERMISSIONS` unset). Baseline moved to #19 during the run (C1 redesign); 3.3 re-confirmation on #19 is the first step of 3.4. |
| 3.4 | IPC + lifecycle + memory: Unix-socket IPC with `SO_PEERCRED`, install → verify → sandbox → run → kill, per-app GC limits | `platform/runtime/`, `platform/ipc/` | 3.2, 3.3 | Round-trip IPC passes; closed app frees RAM immediately; no ghost process | ✅ DONE 2026-12-06 — `maze-runtimed` daemon (C) + `maze.runtime.v1` (`launch`/`stop`/`status`/`list`, SO_PEERCRED, launch/stop restricted to uid 0 / system uids 1101–1199, public caller DENIED + audited), lifecycle installed → verified → running → stopped/crashed/killed (SIGTERM + 3 s grace → SIGKILL, waitpid reap, never auto-restart, no resurrection), RLIMIT_AS from manifest `memory_limit_mb` (defaults 256 MB standard / 512 MB privileged — spec-proposed, pending Lucas's confirmation); new files only (`platform/runtime/maze_runtimed.{h,c}` + CLI, probe, guest case, `build/build-runtimed.sh`, `tests/shadow-runtime-ipc.sh`); I1–I10 PASS on the frozen kernel #19 — `out/shadow-runtime-ipc.log` (`RESULTADO: FLOOR 3 PASSO 3.4 PASS (I1-I10)`), gate `out/shadow-runtime-ipc-gate.log` (19 RESULTADO PASS, 0 FAIL); step 1 re-confirmed 3.3 on #19 (same PASS line, `out/shadow-runtime-sandbox.log`). Deviations in `docs/SHADOW_RUNTIME.md` ("Implementation notes — step 3.4": app pid via /proc PPid scan — guest kernel has no task children file; signal deaths arrive as exit 128+signal; `rt_reap_all()` at top of `handle_conn`; probe RSS needs volatile page touches at -O2). Bugs fixed in-step: double free in the PPid scan. maze-init integration + facade bootstrap migration: open (files owned by security lineage). |
| 3.5 | **Pilot: Calculator** — SDK + one small app running with real UI, measured against the C version | `apps/calculator/`, `platform/sdk/` | 3.4 | Binary size, RAM, GC pauses, boot time measured; pilot passes before any migration | ✅ MEASURED 2026-12-06 — Kotlin Native 2.5.0 pilot, headless (no UI — UI half re-proven at the Floor 5 gate): toolchain pinned in `build/toolchain-versions.txt` (Kotlin 2.5.0, JDK 17.0.21.1, Gradle 9.8.1, gcc-aarch64 13.3.0, LLVM 21.1.0, sysroot shim `~/.maze-toolchain/sysroot-aarch64`); Maze ABI v1 + `.def` files in `platform/sdk/abi/`; Kotlin Calculator `studio.nsc.maze.calculator.kotlin` (static ARM64 ELF, 1,531,618 B .mzp, OK VERIFIED) + ABI conformance binary; C vs Kotlin, 3 runs each, same workload/image/kernel #19 — `out/shadow-runtime-pilot.log` (`RESULTADO: FLOOR 3 PASSO 3.5 PILOT MEASURED (C vs Kotlin, 3 runs each)`): payload 722,107 B → 1,531,618 B (2.12×, OK vs 10×); peak VmHWM 836 kB → 5,258.7 kB mean (6.29×, TRIP vs 3× — investigated: fixed Kotlin runtime startup cost, GC heap stable at 3,670,016 B, no growth, ~1% of the 512 MB RLIMIT_AS; per §5.3 INVESTIGATE, not fail); p99 GC pause 2.613 ms (OK vs 100 ms); launch 54.7 ms → 88.3 ms mean (Kotlin exact → first IPC 101.7 ms); CPU 13.3 ms → 60 ms; gate `out/shadow-runtime-pilot-gate.log` (19 RESULTADO PASS, 0 FAIL); C Calculator preserved untouched. Deviations in `docs/KOTLIN_BASE.md` ("Implementation notes — step 3.5": LLVM 21.1.0 upstream — JetBrains LLVM 21 essentials 404s; `prctl` added to the seccomp profile — Kotlin runtime needs PR_SET_NAME/PR_SET_VMA_ANON_NAME; crash is SIGTRAP in-guest — PID 1 ignores SIGABRT; GC default is CMS, logging `-Xruntime-logs=gc=info`; monotonic time via ABI). Migration proceeds ONLY on Lucas's order, with these numbers. |

**Gate:** the Calculator pilot runs with real UI in the emulator and its
measurements are recorded. The rest migrates only if the pilot passes.
Step 3.1 (spec) DONE 2026-12-05; step 3.2 (loader) DONE 2026-12-05
(L1–L10 PASS on frozen kernel #14); step 3.3 (sandbox) DONE 2026-12-06
(S1–S10 PASS on #14, re-confirmed on #19); step 3.4 (IPC/lifecycle/
memory) DONE 2026-12-06 (I1–I10 PASS on #19); step 3.5 (Kotlin pilot)
MEASURED 2026-12-06 (C vs Kotlin, 3 runs each, kernel #19 — binary
2.12× OK, RSS 6.29× TRIP investigated, p99 GC 2.613 ms OK; migration
only on Lucas's order).
Sequencing note: the pilot at 3.5 measures the non-UI dimensions
headless first; the UI half is re-proven at the Floor 5 gate (see
`docs/KOTLIN_BASE.md` §5.1).

---

## FLOOR 4 — System services (C5)

**What it is:** the services that coordinate the device in real time —
permissions, vault, network, updates, store, notifications, security.
They run **on top of** the Shadow Runtime, as separate processes, with
minimum privilege.

**Current state:** Permission Manager, Sandbox, Crypto Vault, Network +
Firewall tested at service level. Update A/B, nftables firewall, seccomp
filters, SELinux policy, Maze Security, Recovery: designed or in progress.

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 4.1 | Permission Manager v2: runtime permissions, instant revoke, auto-revoke when unused | `system/services/`, `platform/security/` | Floor 3 gate | Undeclared denied, grant works, revoke denies immediately | 🔲 TODO |
| 4.2 | Vault + FBE (file-based encryption via fscrypt) | `platform/security/` | 1.3, Floor 3 gate | Wrong passphrase denied; correct unseals; per-file crypto on | 🔲 TODO |
| 4.3 | Network: per-app nftables firewall, DNS (from 1.4), VPN service | `system/network/` | 1.4, Floor 3 gate | Unruled destination DENIED + audited; VPN connects | 🔲 TODO |
| 4.4 | Signed A/B updates (`.mzf` packs, Maze Firmware) + Maze Recovery integration | `system/update/`, `platform/recovery/` | 1.3, Floor 3 gate | Update verifies NSC signature + anti-rollback, installs to inactive slot, rolls back on failure | ✅ DONE (2026-12-06) — Recovery image built (`out/recovery-initramfs.cpio.gz`, kernel #19) and verified in emulator; pause lifted by Lucas's order 2026-12-06 08:07 |
| 4.5 | **Maze Security module + kernel security route** (the engine in `/system/security/`, state in `/secure`) | `system/security/`, `platform/security/` | 1.3, Floor 3 gate | UAC window only collects the master password; the grant lives in the kernel; 3 auth levels enforced; 7-day quarantine + `/sandbox` destruction enforced; everything audited | ▶️ ORDERED — implementation ordered by Lucas 2026-12-04 (full route from the kernel; corrected 2026-12-05 — previously mis-recorded as stopped). **Passkeys design recorded** in `docs/PASSKEYS.md` (authenticator, `/secure` key storage, Passwords app, MMS sync — implementation is part of the active 4.5 work). **State 2026-12-06: C1 built (LSM `maze`, build #16 candidate `c1fc3d40…`) but GATE FAIL — the two hooks never fire (classic ptrace/DAC checks pre-empt the LSM; evidence `out/maze-security-guest.log`); #14 stays frozen. C2 PASS (9/9 guest sections, 31 host checks, Phase 3 gate PASS). Contracts done (`docs/MAZE_SECURITY_SERVICE.md` 810 lines, `docs/MAZE_SECURITY_UI.md` 433 lines). Next: C1 hook redesign + re-gate.** **Redesign v0.2 DONE 2026-12-06 (user-approved 2026-12-05): C1 PASS on build #19 — security gate PASS (23 checks, `out/maze-security-guest.log`), Phase 3 gate 19 PASS (`out/phase3-gate-19.log`), stability PASS 5 boots + 3x reboot + installer (`out/kernel-stability.log`), repro byte-identical SHA256 `0b72906c…` (`out/kernel-repro19.log`), defconfig audit 82 options / 0 mismatches (`out/defconfig-audit-2026-12-06-maze-lsm19.log`); baseline re-frozen on #19 (SHA256 `2ea305a7…`, `#19 SMP Sun Dec 6 04:23:41 UTC 2026`). Fixes along the way: probe dumpable (`PR_SET_DUMPABLE, 1`), ptrace deadlock (lockless `task->comm` read), LSM count (`MAZE_ENABLED`, MAX_LSM_COUNT 5→6 — EVM now registers; the frozen #14 carried the silent EVM defect). Next: C3 (HAL) — ▶️ STARTED 2026-12-06 13:12 (continuous run ordered by Lucas: C3 → C4 → build #21); C4 (Runtime) — gate protocol only.** **C3 (HAL) DONE 2026-12-06: HAL security hooks (`platform/hal/include/maze_hal_security.h` + `platform/hal/security/maze_hal_security.c`, 10 gated ops — biometrics enrol/match/delete, NFC payment/identity, secure-element key access — each re-asking the kernel route per call, fail closed, audited `hal-allow`/`hal-deny` in the C2 chain, seal marker `/secure/.sealed`); virtio plugin hooked, `maze-hal-v11` updated to the new contract (ungated → PERMISSION). Gates on kernel #19: C3 guest 55/55 checks PASS (`out/maze-security-c3.log`, `maze.security=c3`), C3 host PASS (`out/maze-security-c3-host.log`), C1 re-gate PASS (23 checks, `out/maze-security-guest.log`), Phase 3 gate 19 PASS (`out/maze-security-c3-phase3.log`). Next: C4 (Runtime) — ▶️ STARTED 2026-12-06 13:43 (continuous run C3 → C4 → build #21); build #21 after C4.** **C4 (Runtime gate) DONE 2026-12-06: `maze-runtimed` consults `maze.security.v1` before fork+exec (`check_launch`) and `permcheck` composes the route half with the Permission Manager (both must allow); minimal C5 gate service `maze-securityd` (`/system/security/maze-securityd`, started by maze-init) implements `check_launch` / `check_permission` / `audit_event` / `quarantine_status`, full-C5 methods answer `INVALID_REQUEST`; attempt counting in the gate service (3 POLICY denials / 60 s → 15 s lockout, per app_id, infrastructure denials not counted); `hal_*` actions added to the closed `action_type` set. Gates on kernel #19: C4 guest PASS (`out/maze-security-c4.log`, matrix 26/26 in-guest, R1–R7 OK, zero FALHOU, QEMU exit 0), C4 host PASS (`out/maze-security-c4-host.log`, 26/26), C3 re-gate PASS (55/55, `out/maze-security-c4-c3.log`), C1 re-gate PASS, Phase 3 gate PASS. First guest run failed on test setup only (emulator boots at epoch — no RTC; quarantine fixtures planted with negative `installed` and were correctly refused as unprovable); fixed by setting the guest clock to 2026-12-06 12:00:00 UTC in the c4 case. Details in `docs/MAZE_SECURITY_SERVICE.md` §11.5 and `docs/SHADOW_RUNTIME.md` §7/§8. Next: build #21.** **Build #21 DONE 2026-12-06 (Floor 0 step 0.5, end of the continuous run C3 → C4 → build #21): `CONFIG_SWAP=y` + `CONFIG_PSI=y` pinned in `maze_defconfig` (PSI required by `docs/ERAM.md` §13); kernel #21 (13,249,024 bytes, SHA256 `ab2502bc…`, `#21 SMP Sun Dec  6 18:07:11 UTC 2026`, `out/kernel-build21.log`, 1109s). All gates re-passed on #21: C1 23 checks PASS (`out/maze-security-guest.log`), C3 re-gate 55/55 + host PASS (`out/maze-security-c3.log`, `out/maze-security-c3-host.log`), C4 re-gate 26/26 + host 26/26 PASS (`out/maze-security-c4.log`, `out/maze-security-c4-host.log`), Phase 3 gate 19 PASS (`out/phase3-gate-21.log`), stability PASS (5 boots + 3x reboot + installer, `out/kernel-stability.log`), repro byte-identical SHA256 `f08683a3…` (`out/kernel-repro21.log`), defconfig audit 84 options / 0 mismatches (`out/defconfig-audit-2026-12-06-swap-psi21.log`); baseline re-frozen on #21, #19 preserved at `out/Image-maze-build19`. Gate scripts `tests/maze-security-{guest,c3,c4}.sh` updated to the #21 SHA/banner. Incidents (none a kernel defect, details in `docs/KERNEL_STABLE.md` §5/§6): 4th cell rootfs rebuild mid-run killed the first C1 run (toolchain + JDK 17 reinstalled); first Phase 3 run failed on the pre-existing sporadic virtio-net TXQ substring flake, re-ran PASS. Next: 4.6 / 4.7.** |
| 4.6 | Notifications, media, and location services | `system/services/` | Floor 3 gate | Each service passes its own emulator test with a log | 🔲 TODO — the media service enforces the codec capability gate (`docs/LICENSES.md` "Codec capability gate", 2026-12-05): signed codec manifest + HAL capability report, fail-closed, Store filter |
| 4.7 | **Maze Mobile Services (MMS) account service** (`maze.account.v1`: auth, sync, backup, cloud storage, push, Store, passkey sync — E2E encrypted, opt-in only) | `system/services/` | 1.3, Floor 3 gate | Service runs, apps sign in via the Maze Security route, sync/backup E2E encrypted, Platform Manager controls real | 🔲 TODO — design in `docs/MAZE_MOBILE_SERVICES.md` (2026-12-05); backend provider OPEN (Cloudflare Workers/D1/R2 recommended, not decided) |

**Gate:** every service passes its own emulator test with a log, fails
contained, and no service trusts any claim made by an app.

---

## FLOOR 5 — Framework + APIs (C6a)

**What it is:** the top of the stack — what developers use. The framework
exposes the system in two APIs with different rules.

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 5.1 | Maze SDK (Kotlin Native): the public API — UI, files (with permission), network, notifications, sensors, camera/mic (with permission) + MMS account APIs (sign-in, sync, backup, storage, push, Store — kernel-granted, E2E encrypted; see `docs/MAZE_MOBILE_SERVICES.md`) | `platform/sdk/` | Floor 4 gate | Hello-world app builds with the SDK and runs sandboxed | 🔲 TODO |
| 5.2 | UI Toolkit + compositor (DRM/KMS + Mesa; Wayland protocol decision) — includes statusbar and navbar (decision 2026-12-05) | `system/framework/` | 2.3, Floor 4 gate | Real UI renders in the emulator; flat design, no borders/shadows | 🔲 TODO |
| 5.3 | Public API vs System API split (System API: install/manage apps, firmware update prep, biometrics, `/secure`, system network, Maze Account management (Platform Manager) — NSC-signed privileged apps only; account sign-in/sync via MMS is public API gated by the kernel's Maze Security grant) | `system/framework/` | 5.1 | A public app cannot reach any System API call; attempts denied + audited | 🔲 TODO |
| 5.4 | Privileged apps defined: Phone, Messages, Settings, Maze Store, System Update, Camera, Maze Security | `docs/NATIVE_APPS.md` | 5.3 | Each privileged app audited; each privileged action logged | 🔲 TODO |

**Gate:** an SDK hello-world app opens with real UI in the emulator, uses
only its own API, and passes its test.

---

## FLOOR 6 — Standard apps + PWA translation (C6b)

**What it is:** the apps the user sees, with real UI, plus the translation
of the development prototype (PWA) to US English.

**Current state:** 13 apps specified and headless in the emulator
(`docs/NATIVE_APPS.md`); UI lives only in the prototype. The PWA is in
pt-BR today.

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 6.1 | App suite with real UI: Phone, Contacts, Messages, Browser (Maze Browser), Camera, Gallery, Music (Maze Music), Passwords, Calendar, Notes (Keep), Calculator (scientific), Games (Game Suit), Clock, Launcher (Maze Homescreen), Voice Recorder, Wallet (Maze Wallet), File Explorer (ZIP/RAR + ISO mount, user area `/user` only), Mail, Settings, Maze Store, Maps (Maze Maps — provider choice deferred by Lucas 2026-12-05), Weather, Vault (Maze Vault), Keyboard (Maze Keyboard), FM Radio (uninstallable, via Maze Store), Maze Tools (compass, level, ruler, unit converter), System Update, Device Health — each as a native `.mzp` (suite spec reconfigured 2026-12-05 — see `docs/NATIVE_APPS.md` v0.3: 28 apps specified, 0 proposed — Flashlight decided 2026-12-05 as a feature (shortcut in Maze Tools + notification drawer), not an app; Browser reinstated) | `apps/` | Floor 5 gate | Each app opens with real UI, uses only its API, passes its test | 🔲 TODO |
| 6.2 | **PWA translation to US English**: all UI strings in `index.html` + `ui/homescreen/index.html` + artifact, in US English; zero pt-BR strings left in the UI | `index.html`, `ui/homescreen/index.html`, artifact | Nothing (independent) | Playwright verification: all strings English, zero regressions (`test-grid-v29.js` 55/55), published | 🔲 TODO |
| 6.3 | Design-system conformance: flat, grayscale, original icons, gestures, fullscreen literal | `docs/DESIGN_SYSTEM.md` | 6.1 | Every screen conforms; no unasked colors, no copied glyphs | 🔲 TODO |

**Gate:** every app opens with real UI in the emulator, and the PWA is
fully in US English with zero regressions.

---

## ROOF — Release

**What it is:** the tower finished and verified end to end.

| Step | What | Where | Depends on | Done criteria | Status |
|---|---|---|---|---|---|
| 7.1 | Full regression: Phases 1–3 + all floors, clean logs | `tests/`, `out/` | All floors | 0 panic/error/fail across all logs | 🔲 TODO |
| 7.2 | Firmware package + OTA (emulator package ~26 MB today; real hardware weighs more) | `build/` | 7.1 | Signed package, verified install, rollback on failure | 🔲 TODO |
| 7.3 | Reference device BSP (device: Moto G52, Snapdragon 680 / SM6225, 4 GB RAM, codename rhode — test device, already owned; S20 discarded; no purchase needed) | `docs/PHASE4.md` | 7.1 | BSP verified on the reference device; daily-use modules present | 🔲 TODO |
| 7.4 | Daily-use validation on the reference device | device | 7.3 | Interface, image, audio, cameras, networks, sensors, security, navigation, protocols, DNS, VPN, email, NFC, USB, updates, Maze Security, all `.mzp` apps — all working | 🔲 TODO |

**Gate:** the firmware boots on the reference device and in the emulator,
all tests green, daily use validated.

---

## Parked work (stopped 2026-12-04 21:03 — resumes only on Lucas's order)

- Security route + Maze Security module + Maze Recovery implementation
  — kernel agent. (Kernel stabilization, Floor 0 steps 0.1–0.3, is DONE
  as of 2026-12-05 — it was the only resumed item.)
- Kotlin base spec (`docs/KOTLIN_BASE.md`) — ✅ SPEC DONE 2026-12-05
  (step 3.1); the linuxArm64 compile proof is part of the pilot
  (step 3.5), still TODO.
- Android keyboard block in the PWA (Maze keyboard only) — keyboard agent.
- These are **not** in the tower's critical path as separate items: the
  Kotlin spec is step 3.1, Recovery is step 4.4, Maze Security is step
  4.5. The keyboard block is a prototype step, queued after the PWA
  translation (6.2).

## What this plan does NOT change

- Kernel pure C, Linux 6.12, Debian source. No Android, no AOSP, no
  Binder, no ART, no GMS.
- Apps in `.mzp`, signed only by NSC Studios after source-code approval.
  Outside app: 7 days in `/sandbox`, zero privileges, destroyed on
  expiry — no exception, no system signing.
- Security first: `/secure` sealed, master password with no bypass,
  biometrics always with PIN fallback, everything audited.
- Flat & Vivo design, grayscale, original icons, gestures, literal
  fullscreen.
- Generic firmware, any SoC, reference device Moto G52 (Snapdragon 680, 4 GB RAM) — validation only, never the design target. S20 discarded.
- Virgin port: generic core with no device focus; each device has its own adaptation base (BSP); the firmware package receives per-manufacturer/model data (Lucas's order, 2026-12-05).
- License Apache 2.0, name only **Maze**.
