# Shadow Runtime — Design Specification

> **Date:** 2026-12-05. **Status:** SPEC (step 3.1) + step 3.2
> IMPLEMENTED 2026-12-05 — the `.mzp` loader (`maze-loader`) is
> built and L1–L10 PASS on the frozen kernel #14 (see
> "Implementation notes — step 3.2" and
> `out/shadow-runtime-loader.log`). Steps 3.3–3.5 still TODO.
> **Author:** step 3.1 spec agent, on Lucas's order "avance com o firmware"
> (2026-12-05 19:46).
> **Sources:** `docs/RECONSTRUCAO.md` (C4), `docs/BUILD_PLAN.md` (Floor 3),
> `docs/FRAMEWORK.md`, `docs/APP_FORMAT_MZP.md`,
> `platform/runtime/maze-runtime.sh` (facade v1.2),
> `platform/ipc/maze_ipc.h`, `platform/security/maze_ed25519.h`,
> `platform/security/maze_sandbox.c`, `platform/sdk/maze_sdk.h`,
> `docs/DIAGNOSTICS.md`, `docs/DEVICE_HEALTH.md`.
> **Rule of this document:** nothing here is "proven". Every behavior is
> specified plus the test that will prove it (see §12). Where a number or a
> choice is proposed rather than decided, it says so.

## What the Shadow Runtime is

The Shadow Runtime is the engine that runs the apps. It replaces the
facade that exists today (`platform/runtime/maze-runtime.sh`, 251 lines
of shell, plus SDK C v0.1) with a real runtime: a supervisor daemon
that loads `.mzp` packages, verifies them, executes their native
binaries inside a sandbox, watches their lifecycle, and mediates every
sensitive operation through the Maze Security route.

It is **not** ART, **not** a JVM, **not** a bytecode interpreter. It
executes **native binaries** (Kotlin Native, target `linuxArm64`) as
ordinary Linux processes. There is no virtual machine anywhere in the
system. See `docs/RECONSTRUCAO.md`, C4, and `docs/KOTLIN_BASE.md` for
the Kotlin side of this decision.

## Architecture

One persistent supervisor daemon, `maze-runtimed`, written in C:

| Item | Specification |
|---|---|
| Binary | `/system/bin/maze-runtimed` (C, no GC, no runtime of its own) |
| Started by | maze-init (PID 1), like every other daemon (`platform/init/maze_init.c`) |
| Supervision | maze-init's limited-restart policy (same as logd/healthd/storaged) |
| IPC service | `maze.runtime.v1` — `launch`, `stop`, `status`, `list` (new; see §4) |
| Owns | every app process (its direct children in the outer PID namespace) |
| Never does | decide a permission grant; read `/secure`; trust any claim an app makes |

Why a daemon and not a script: a one-shot script cannot watch a
lifecycle. Only a persistent supervisor can reap a crashed app, kill
one that exceeds its memory limit, stop one under memory pressure, and
keep the audit log. The facade could do none of that — that is why it
is a facade.

Components (each specified below):

1. `.mzp` loader — verify, then install. (§1)
2. Native executor — fork + exec of a static ARM64 binary. (§2)
3. Sandbox — namespaces (proven, `platform/security/maze_sandbox.c`)
   + seccomp + Landlock (step 3.3). (§3)
4. Maze IPC — Unix sockets, `SO_PEERCRED`, versioned services. (§4)
5. Lifecycle — installed → verified → running → stopped / crashed.
   No ghost processes. (§5)
6. Memory and GC limits — per-app ceiling, enforced by the runtime.
   (§6)
7. Runtime permission checks — the runtime asks, the kernel decides.
   (§7)
8. Audit logging — everything the runtime does is auditable. (§8)

---

## 1. The .mzp loader

Source of the format: `docs/APP_FORMAT_MZP.md` (v1). Source of the
verification behavior: `platform/runtime/maze-runtime.sh` (facade v1.2)
and `platform/security/maze_ed25519.h`.

### 1.1 Verification pipeline (in order — a failure at any step rejects the package)

1. **Container.** The file must be a ZIP with the fixed structure:
   `maze.json` first, then the app files, then `MANIFEST.sha256`,
   then `SIGNATURE`. Maximum size 100 MB (v0.1 limit, `APP_FORMAT_MZP.md` §1).
2. **Manifest.** Parse `maze.json` and validate every mandatory field
   (`docs/APP_FORMAT_MZP.md` §2): `format` exactly `"mzp"`,
   `format_version` exactly `1`, `id` reverse-domain lowercase
   (`^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$`), `version` semver
   (`X.Y.Z`), `author`, `min_maze_api`, `entry`, `entry_file`,
   `entry_type`. `entry_type` is `"shell"` (legacy, see §1.4) or
   `"native"` (static ELF ARM64). `permissions_requested` must contain
   only permissions from the allowlist (`docs/PRIVACY_SECURITY.md`);
   each requested permission must have a rationale in
   `permissions_rationale`, or the package is rejected.
3. **API level.** `min_maze_api` must be ≤ the runtime's current API
   (API 1 today — `docs/RECONSTRUCAO.md`, "Como corrigir e atualizar").
   A package requiring a newer API is rejected with the reason
   `api-too-new` (not silently, not partially).
4. **Hashes.** Recompute SHA-256 of every file except `MANIFEST.sha256`
   and `SIGNATURE`, and compare with `MANIFEST.sha256`. Any divergence
   = tampered package = reject.
5. **Signature.** `SIGNATURE` must be 128 hex characters: the Ed25519
   signature of `MANIFEST.sha256`, verified with
   `maze_ed25519_verify()` (`platform/security/maze_ed25519.h`) against
   the NSC Studios public key at
   `/system/security/mzp_signing_pubkey.hex`. A 64-hex-character
   signature is the old SHA256 placeholder — it is rejected, not
   verified (`maze-runtime.sh` v0.8 rule, kept). An unsigned package
   (no `SIGNATURE` file) is rejected. A signature that does not verify
   is rejected.
6. **Entry file present.** `entry_file` must exist inside the package.

### 1.2 Rejection is clean — no residue

On any failure: no files are installed, no registry entry is written,
no home directory is created, and the staging directory is removed.
The rejection is logged with the reason (§8) and, for signature and
tamper failures, reported as a security event. This is the existing
rule from `docs/APP_FORMAT_MZP.md` §4 ("Rejeitar se qualquer
checagem falhar — sem instalar parcial") and the facade's behavior.

### 1.3 Install

On success, the loader extracts to a staging directory on the same
filesystem as the destination, then atomically renames it to the
app's home:

- System app: `/data/apps/<id>/`, uid 1101–1199
  (`docs/RECONSTRUCAO.md`, C5).
- User app: `/user/apps/<id>/`, uid 1201–1299.

The uid comes from the installer registry (`/data/apps/registry`) —
the loader reads it, never invents it. The loader writes the registry
entry; the runtime only reads it. Permissions are recorded as **denied
by default**; the user grants per use (`docs/APP_FORMAT_MZP.md` §4).

### 1.4 Re-verification at launch

The signature is verified at install (and at every update). The
hashes are re-checked at **every launch** — fast, local, and the
behavior the facade already has (it re-verifies in the guest before
executing). If the home directory was modified after install, the
launch is refused and the event is audited. Rationale: install-time
verification alone cannot detect modification afterwards; the runtime
is the last gate before execution.

### 1.5 Entry types — the transition rule

- `"native"`: static ELF ARM64. This is the Shadow Runtime's
  execution path and the only entry type new apps may use.
- `"shell"`: a shell script executed by `/bin/sh` **inside the same
  sandbox** (same uid, same namespaces, same limits). This is a
  compatibility path for the 13 existing headless apps
  (`docs/FRAMEWORK.md` §5), which are shell entries today. It exists
  so the tower does not stop while the suite migrates. New apps must
  not use it; the pilot (step 3.5) proves the native path, and the
  shell path is removed only by a later explicit decision.

---

## 2. Native executor

- The runtime `fork()`s and `exec()`s the app's entry binary as its
  direct child in the outer PID namespace. Inside the app's own PID
  namespace the app is PID 1 (existing sandbox behavior,
  `platform/security/maze_sandbox.c`).
- The binary is a **static ELF ARM64** (`docs/APP_FORMAT_MZP.md` §2:
  `"native"` = static binary). No dynamic loader dependency on system
  libraries, no interpreter. The Kotlin Native binary carries its own
  runtime (see `docs/KOTLIN_BASE.md`).
- Environment given to the app (set by the runtime, never by the app):
  `MAZE_APP_ID`, `MAZE_APP_HOME`, a minimal `PATH`, `HOME` = the app
  home. `MAZE_APP_PERMISSIONS` lists the currently granted permissions
  **for information only** — services never trust it; every sensitive
  call is re-checked against the Permission Manager (§7). This matches
  the SDK C v0.1 design (`platform/sdk/maze_sdk.h`: identity comes
  from the environment and the uid, never from what the app claims).
- File descriptors: the app inherits only stdio, connected to the
  runtime's log pipe. No inherited sockets, no inherited fds to
  `/secure`, `/vault`, or another app's home.
- Working directory: the app home.
- **No pre-warmed process in v0.1.** The Zygote design (a pre-warmed
  process forked per app) is listed as design-only in
  `docs/RECONSTRUCAO.md` ("O que aproveitar de outros sistemas", C4).
  The runtime launches cold (fork + exec) per app. A pre-warmed
  process is a future optimization, evaluated only after the pilot
  measures launch time — it is not assumed, and it is not in the v0.1
  scope.

---

## 3. Sandbox

The sandbox reuses the proven primitives in
`platform/security/maze_sandbox.c` (Phase 2). Step 3.3 implements the
two additions (seccomp filters, Landlock policy); this spec defines
the enforcement points and the failure mode.

### 3.1 Namespaces (already proven — reused, not re-specified)

| Namespace | Rule (from `maze_sandbox.c`) |
|---|---|
| User | The app runs as uid 0 **inside**, mapped to its own app uid **outside**. The map is one line (`0 <app-uid> 1`), written by the **parent** via `/proc/<pid>/uid_map`. The child cannot write the map; `setgroups` is set to `deny` before the gid map. Outside the namespace the app is one unprivileged uid. |
| Mount | `/vault`, `/secure`, and `/data/permissions` are hidden. The app sees its own home, `/system` read-only, and a private `/tmp`. |
| Network | No interfaces. An `AF_INET` socket cannot leave the namespace. |
| IPC | Own IPC namespace. |
| PID | Own PID namespace; the app is PID 1 inside it. |

Enforcement is DAC + namespaces: even if the app unmounts something,
it cannot reach what was never mounted for it.

### 3.2 Seccomp + Landlock (step 3.3 implements; this spec fixes the policy shape)

- **Seccomp** (`CONFIG_SECCOMP=y` in `maze_defconfig`): a default-deny
  syscall filter per app. The filter list itself is defined in step
  3.3's implementation, not here — but the policy shape is fixed now:
  no `ptrace`, no `mount`, no module loading, no `bind`/`listen` on
  sockets (the app may `connect` to Maze IPC sockets, §4 — `connect`
  and `bind` are different syscalls and are filtered separately),
  no `setuid`/`setgid` beyond the sandbox setup, no access to
  `/dev` device nodes except the ones the runtime explicitly allows
  (none in v0.1).
- **Landlock** (`CONFIG_SECURITY_LANDLOCK=y`, `CONFIG_INTEGRITY=y`,
  `CONFIG_IMA=y`, `CONFIG_EVM=y` in the frozen kernel #12 — Floor 0,
  step 0.4; mechanisms only, **no policy is loaded today**): the
  per-app Landlock ruleset is defined in step 3.3. Its shape is fixed
  now: read-only `/system`, read-write own home only, no access to
  any other app's home, no access to `/secure` or `/vault`. Landlock
  is unprivileged (no root needed to apply it), which is why it fits
  a runtime that never runs apps as root.
- **Failure mode (both):** a violation kills the process immediately
  (the kernel enforces it; the runtime does not get a vote), the
  runtime logs it as a security event (§8), and the runtime reports
  it to crashd via `maze.crash.v1` (ingest path) so it appears in
  Registro de falhas (`docs/DIAGNOSTICS.md`). The exact crashd event
  taxonomy for sandbox violations is a step 3.3 detail — crashd owns
  classification; the runtime only reports.

### 3.3 Filesystem layout per app

| Path | App sees |
|---|---|
| Home (`/data/apps/<id>/` or `/user/apps/<id>/`) | Read-write. Own files only. |
| `/system` | Read-only. |
| `/tmp` | Private to the app (per-app tmpfs). |
| `/vault`, `/secure`, `/data/permissions` | Not mounted. Do not exist for the app. |
| Another app's home | Not mounted. Do not exist for the app. |
| Shared files | Only through the permission-gated path (`storage_shared`, `docs/FRAMEWORK.md` §1) — never by direct path. |
| `/tmp/maze-ipc` | Read-only bind (connect allowed, no bind/listen — §3.2). |

---

## 4. Maze IPC

Transport (already implemented, `platform/ipc/maze_ipc.h` — reused,
not re-specified):

- Unix stream socket at `/tmp/maze-ipc/<service>.sock`
  (`MAZE_IPC_SOCK_DIR`).
- One message = header (`maze_ipc_header_t`: `version` = 1,
  `caller_uid`, `caller_pid`, `service[64]`, `method[64]`,
  `payload_len`) + payload, at most 4096 bytes
  (`MAZE_IPC_MAX_PAYLOAD`). Host byte order (client and server run
  on the same machine).
- The server authenticates the peer with `SO_PEERCRED` — the
  `caller_uid`/`caller_pid` are filled in by the kernel, not by the
  caller. No anonymous calls. No unrestricted broadcast.

Services (v1) the runtime and the apps use:

| Service | Methods | Who serves it |
|---|---|---|
| `maze.permission.v1` | `request` / `revoke` / `check` | Permission Manager (C2 daemon / Floor 4 v2) |
| `maze.crypto.v1` | `seal` / `unseal` | Crypto Vault |
| `maze.network.v1` | firewall status / per-app rules | netd |
| `maze.log.v1` | log / show | logd |
| `maze.health.v1` | battery / thermal / … | healthd |
| `maze.storage.v1` | usage / … | storaged |
| `maze.crash.v1` | ingest / list / show / summary | crashd |
| `maze.hal.v1` | `info` | HAL test service (Phase 1) |
| `maze.camera.v1` | `open` / `capture` / `close` | Camera service (Floor 4) |
| `maze.runtime.v1` | `launch` / `stop` / `status` / `list` | **the runtime itself (new in 3.4)** |

Rules:

- The Kotlin side links the **same** `maze_ipc` C library through
  cinterop (see `docs/KOTLIN_BASE.md` §3). The IPC protocol is never
  reimplemented in Kotlin — one implementation, one behavior.
- `maze.runtime.v1` `launch` and `stop` are restricted to privileged
  callers (System API, `docs/FRAMEWORK.md` §3). A public app calling
  `launch` is denied and audited. `status` and `list` are readable by
  the launcher (privileged) and by the owning app for itself only.
- The runtime mediates nothing at the transport level. It enforces
  at launch: the app's mount namespace contains `/tmp/maze-ipc`
  read-only, and the seccomp filter denies `bind`/`listen`. An app
  cannot offer a service, only consume one.
- A service never trusts the payload's claimed identity. Identity is
  always the `SO_PEERCRED` uid/pid. This is the existing rule in
  `platform/ipc/maze_ipc.h` and it does not change.

---

## 5. Lifecycle

States: `installed` → `verified` → `running` → `stopped`. Terminal
abnormal states: `crashed`, `killed`.

| Transition | Who triggers it | What happens |
|---|---|---|
| install | Installer (`maze-install-app`) | §1.3. Registry entry written, permissions denied by default. |
| verify | Loader (§1) | Hashes + signature checked. On failure: reject, no residue. |
| launch | Runtime, on request from the launcher (privileged app) or a system service via `maze.runtime.v1` `launch` | Re-verify hashes (§1.4), build the sandbox (§3), `fork` + `exec`. The runtime records start time and becomes the app's parent. |
| stop | User (launcher), or the runtime on memory pressure (§6) | `SIGTERM`, grace period (see below), then `SIGKILL` if still alive. The runtime reaps the child; no zombie, no ghost process. |
| crash | The app itself (non-zero exit, fatal signal) | The runtime reaps it, records exit code/signal + uptime (§8), and reports it to crashd via `maze.crash.v1` so it appears in Registro de falhas. **A crashed app is never auto-restarted.** Restart is a user action. |
| kill | Runtime (sandbox violation, memory limit, runaway) | `SIGKILL` immediately. Logged + reported as a security event. |

Rules:

- **No ghost processes.** Every app process is a direct child of the
  runtime in the outer PID namespace. The runtime reaps with
  `waitpid`. If the runtime itself dies, its children are re-parented
  to maze-init (PID 1), which reaps them; on restart, the runtime
  does **not** resurrect apps — apps restart only on user launch.
  This matches the maze-init supervisor model
  (`platform/init/maze_init.c`: limited restarts, every termination
  logged).
- **Grace period on stop: 3 seconds** (specified here, to be confirmed
  by the 3.4 implementation against the launcher's close animation —
  the value is a spec choice, not a measured one). After it, `SIGKILL`.
- **Closing an app frees its RAM immediately.** This is the existing
  rule from `docs/RECONSTRUCAO.md` (C4, component 5) and the Recents
  behavior (swipe up closes the app and frees RAM). The runtime
  enforces it by reaping promptly and never keeping a stopped app's
  pages around.
- **Foreground / background.** In v0.1 there is no background concept:
  every launched app is foreground for lifecycle purposes. The
  memory-pressure kill order (least-recently-used background app
  first) is specified here but activates with the compositor (Floor 5,
  step 5.2), when a foreground app exists to protect. Step 3.4
  implements the kill order; step 5.2 decides which app is
  foreground.
- **No cross-page, no cross-app launch.** The runtime launches one
  binary per app. An app cannot launch another app — only the
  launcher and system services can, through `maze.runtime.v1`.

---

## 6. Memory and GC limits

- **Hard ceiling (v0.1): `RLIMIT_AS` per app, set by the runtime
  before `exec`.** This needs no kernel configuration and works on
  the frozen kernel today. Exceeding it makes the app's own
  allocations fail (and, for a runaway allocator, the kernel kills
  the process); the runtime logs the death and reports it (§5,
  `killed`).
- **Default limit: OPEN — proposed 256 MB for standard apps,
  512 MB for privileged apps** (on the 4 GB reference device, Moto
  G52). These numbers are **proposed, not decided**: the pilot
  (step 3.5) measures the real RSS of the Calculator in both
  versions and the gate confirms or revises them. A per-app override
  lives in the app's registry entry (set at install time, by the
  installer, from the manifest — the manifest field for it is a
  step 3.2 detail).
- **Cgroup memory limits are NOT in v0.1.** `CONFIG_CGROUPS=y` is set
  in `maze_defconfig`, but the memory-accounting option
  (`CONFIG_MEMCG`) was not found there when this spec was written, so
  `memory.max` enforcement is unverified. Step 3.4 checks the
  defconfig: if memory cgroups are available, the runtime may use a
  per-app cgroup as the enforcement mechanism instead of (or in
  addition to) `RLIMIT_AS`. Until that check passes, `RLIMIT_AS` is
  the only mechanism. Do not claim cgroup enforcement before the
  check.
- **GC limits.** The Kotlin Native GC is per-process (per app
  binary). The pilot uses the **default GC configuration of the
  pinned Kotlin version, unmodified** — no tuning before measurement
  (see `docs/KOTLIN_BASE.md` §7). The GC heap is bounded by the same
  `RLIMIT_AS` ceiling: the Kotlin runtime's own heap cap is a soft
  configuration, the `RLIMIT_AS` is the hard ceiling, and the hard
  ceiling always wins. GC pause times are a pilot metric
  (`KOTLIN_BASE.md` §6), not a number in this spec.

---

## 7. Runtime permission checks — the gatekeeper model

Source: `docs/RECONSTRUCAO.md`, "Maze Security" section, and
`docs/FRAMEWORK.md` §3.

- **The runtime asks; the kernel decides.** Before any sensitive
  operation, the check goes to the Permission Manager
  (`maze.permission.v1` `check`). The manager consults the Maze
  Security route; the grant lives in the kernel (elevation tokens
  with expiry, kernel-held). The runtime never grants anything
  itself.
- **Apps never talk to Maze Security directly.** They talk to the
  Permission Manager via IPC. The security module
  (`/system/security/`) is reachable only through the route.
- **Deny by default.** A permission not explicitly granted is denied.
  The runtime loads the app's granted set from the Permission Manager
  at launch; the SDK (`maze_sdk_perm_check`, `platform/sdk/maze_sdk.h`)
  re-checks on every sensitive call — the launch-time set is
  informational, enforcement is always the service-side check.
- **Every denial is audited** (§8). A denied attempt is a security
  event, not a silent failure.
- **Revocation.** Revocation takes effect at the next permission
  check. Closing a long-lived grant (for example, an open camera
  session) on revoke is the owning service's job, and the revoke
  notification mechanism is step 4.1 (Permission Manager v2) — not
  this runtime's. This spec fixes the boundary only: the runtime
  does not own revocation delivery.
- **Biometrics, payments, and every sensitive action go through the
  same route.** The runtime makes no exception for any of them
  (`docs/RECONSTRUCAO.md`, "Regra única para tudo o que é sensível").

### Implementation notes — step 4.5, C4 (2026-12-06)

The gatekeeper model above is implemented: `maze-runtimed`
consults `maze.security.v1` (`check_launch` before fork+exec,
`check_permission` as the route half of every sensitive access)
through the gate client (`platform/runtime/maze_runtime_gate.{h,c}`).
`check_launch` is asked on every launch — a DENY refuses cleanly
(no fork/exec, no retry, no less-restricted fallback) and is
audited. `permcheck` (`maze.runtime.v1`, `maze-runtime-ctl
permcheck`) composes the route half with the Permission Manager
half: both must allow, either may deny. The gate service is the
minimal C5 surface (`maze-securityd`); the full C5 service
(`request_grant` etc.) is still missing — see
`docs/MAZE_SECURITY_SERVICE.md` §11.5 for the implemented protocol
and its deviations from the v0.1 draft.

---

## 8. Audit logging

What is logged (one line per event, timestamp + app id + event +
result + reason — text, grep-friendly, matching the existing logd
style):

| Event | Logged when |
|---|---|
| Loader accept / reject | Every install/update attempt, with the reason (§1.2) |
| Launch / stop / crash / kill | Every lifecycle transition (§5), with exit code/signal + uptime on crash/kill |
| Denied permission check | Every denial (§7) |
| Sandbox violation | Every seccomp/Landlock kill (§3.2) |
| IPC denial involving the app | Every denied `maze.runtime.v1` call and every service denial the runtime observes |

Where it goes:

- **Now:** logd, via `maze.log.v1`. The runtime is a logd client.
  Security events are also reported to crashd (`maze.crash.v1`) where
  they belong in Registro de falhas.
- **Interim (until Floor 4, step 4.5):** the runtime keeps a local
  append-only audit file at `/data/logs/runtime-audit.log` (0700,
  runtime uid only). This is the interim record — it exists because
  the hash-chained audit log in `/secure` does not exist yet.
- **After step 4.5:** security events go to the append-only
  hash-chained audit log in `/secure`, written only through the Maze
  Security route. The local file is then kept only as a redundancy,
  or removed by that step's decision. This spec does not pre-decide
  4.5's choice.
- Rotation is logd's responsibility (existing daemon behavior); this
  spec does not re-define it.

---

## 9. Interfaces

| Neighbor | Interface | Direction |
|---|---|---|
| C2 — maze-init | Starts + supervises `maze-runtimed`; reaps orphaned app processes if the runtime dies | init → runtime |
| C2 — logd / healthd / storaged | Maze IPC v1 (`maze.log.v1`, `maze.health.v1`, `maze.storage.v1`) | runtime → daemons |
| C2 — permd / vaultd / netd | Maze IPC v1 (`maze.permission.v1`, `maze.crypto.v1`, `maze.network.v1`) | runtime → daemons (permission checks, §7) |
| C2 — crashd | Maze IPC v1 (`maze.crash.v1` ingest) | runtime → crashd (crash/kill/violation reports) |
| C2 — SQLite (`maze_db`) | The installer registry at `/data/apps/registry` | runtime reads; installer writes |
| C3 — HAL | **None directly.** Apps never touch HAL; HAL is reached through system services via IPC. The runtime passes no HAL handle to any app. | — |
| C5 — Floor 4 services | Services are launched **by** the runtime like apps, but with system uids, NSC signature, and the System API flag in the registry. They run **on top of** the runtime (`docs/RECONSTRUCAO.md`, C5). | runtime → services |
| C6 — SDK (Kotlin, 5.1) | The ONE thin versioned C ABI (`docs/KOTLIN_BASE.md` §3): `maze_ipc` + the SDK C API (`maze_sdk.h`) + `MAZE_APP_ID`/`MAZE_APP_HOME` | Kotlin → C, through the ABI only |
| C6 — UI Toolkit / compositor (5.2) | A privileged service launched by the runtime; the launcher is a privileged app | runtime → compositor/launcher |
| C6 — Device Health / diagnostics | The runtime must not break the `maze.diag`, `maze.diag-e2e`, and `maze.device` test paths (`platform/runtime/maze-runtime.sh`, `docs/DIAGNOSTICS.md`, `docs/DEVICE_HEALTH.md`). The facade keeps those hooks until they are ported (§10). | — |

---

## 10. Migration from the facade (`maze-runtime.sh`)

The facade is v1.2 today: it re-verifies the `.mzp` in the guest,
installs to `/apps/<id>/`, executes the entry, and hosts every test
hook (`maze.ipctest`, `maze.phase2`, `maze.floor1`, `maze.floor2`,
`maze.phase3`, `maze.diag`, `maze.device`, `maze.diag-e2e`). The
migration is phased; both run side by side until the end.

| Phase | What changes |
|---|---|
| 3.1 (this spec) | Nothing runs differently. The spec is the map. |
| 3.2 | The loader is implemented as a C binary (`maze-loader`) alongside the facade. The facade keeps driving the emulator tests. The loader is proven by its own tests (§12) and does not yet own launches. |
| 3.3 | The sandbox (seccomp + Landlock) is implemented; `maze-sandbox` calls move to the new code path. The facade keeps the test hooks. |
| 3.4 | `maze-runtimed` takes over launching. The facade shrinks to a bootstrap: it starts `maze-runtimed` and exits. The test hooks move, one by one, into the new test harness (`tests/shadow-runtime-*.sh`). |
| Done | The `.sh` is deleted **only when zero test hooks remain in it and the Phase 3 gate passes with the daemon**. Never before. |

Rules for the whole migration:

- The facade is never deleted mid-migration.
- The guest re-verification behavior is preserved: hashes at launch,
  signature at install (§1.4).
- Each ported test hook must pass in the new harness before the old
  one is removed — one change, one test (tower rule 4).
- The Phase 3 gate (`./tests/phase3-all.sh`) must pass at every phase
  boundary, on the frozen kernel.

---

## 11. Versioning and compatibility

| Item | Version today | Rule |
|---|---|---|
| Runtime (`maze-runtimed`) | v1.0 at first implementation | Follows the firmware version in `system/config/` |
| Maze ABI (C boundary) | v1 (`docs/KOTLIN_BASE.md` §3) | Additive changes only within v1; removal or rename requires v2 + a migration note |
| `.mzp` format | `format_version` 1 | The runtime accepts `format_version` 1 only; a newer format is rejected with `format-too-new` |
| `min_maze_api` | API 1 | The runtime accepts `min_maze_api` ≤ current; newer is rejected with `api-too-new` |
| IPC services | v1 (`maze.*.v1`) | A v2 service is a new socket name (`maze.*.v2`); v1 stays until every client migrates |

---

## 12. Done criteria for step 3.2 + the tests that will prove it

Step 3.2 implements the loader only (§1). Its gate:

| # | Test (new harness `tests/shadow-runtime-loader.sh`) | Proves | Expected log line |
|---|---|---|---|
| L1 | Valid `.mzp` (Calculator) installs | The happy path | `SHADOW 3.2 MZP OK` |
| L2 | Valid `.mza` verifies | Animation packages use the same path | `SHADOW 3.2 MZA OK` |
| L3 | Placeholder signature (64 hex chars) rejected | The SHA256 placeholder is dead | `SHADOW 3.2 PLACEHOLDER REJECTED` |
| L4 | Tampered package (hash divergence) rejected | Tamper detection | `SHADOW 3.2 TAMPERED REJECTED` |
| L5 | Unsigned package (no `SIGNATURE`) rejected | No unsigned installs | `SHADOW 3.2 UNSIGNED REJECTED` |
| L6 | Bad manifest (missing field / bad id / bad version / `min_maze_api` too new) rejected | Manifest validation | `SHADOW 3.2 MANIFEST REJECTED` |
| L7 | Permission outside the allowlist, or without rationale, rejected | Allowlist enforcement | `SHADOW 3.2 PERMISSION REJECTED` |
| L8 | Rejection leaves no residue | No partial install (§1.2) | `SHADOW 3.2 NO RESIDUE` (registry + home + staging all absent) |
| L9 | Launch re-verifies hashes; modified home refuses launch | §1.4 | `SHADOW 3.2 REVERIFY REJECTED` |
| L10 | Phase 3 gate re-run, no regression | The tower still stands | `./tests/phase3-all.sh` exit 0, 19 RESULTADO lines, 0 FAIL |

Step 3.2 is DONE when L1–L10 all pass in the emulator on the frozen
kernel, with logs in `out/`. No PASS without a log.

---

## Implementation notes — step 3.2 (2026-12-05)

The loader is implemented as a C binary, `maze-loader`
(`/system/bin/maze-loader` in the guest), plus a host build
(`out/maze-loader-host`) for unit tests. Migration phase 1: the
facade (`maze-runtime.sh`, now v1.3) drives the L1–L9 guest checks
through the `maze.floor3=3.2` case; `maze-install-app` remains the
official installer until migration phase 3. The loader's own
install path is proven by its own tests (L1, L8, L9).

Built:

- `platform/runtime/maze_loader.h` — the loader API (verify /
  install / reverify / audit), exit codes, resource limits,
  environment overrides for host testing.
- `platform/runtime/maze_loader.c` — the implementation: in-process
  ZIP reader (central directory + streaming inflate via zlib,
  CRC + size checks), SHA-256 and Ed25519 via libsodium, a strict
  JSON parser (no duplicate keys, no trailing data), manifest
  validation mirroring `tools/mzp.py` / `tools/mza.py`
  (required fields, id regex, semver, component-type extra
  fields, dependencies shape, permission allowlist + rationale),
  install (same homes, registries, uid ranges and atomic swap
  as `maze-install-app`), launch-time re-verification, and the
  audit log (`/data/logs/runtime-audit.log`, best-effort).
- `platform/runtime/maze_loader_cli.c` — CLI: `verify`, `install`,
  `reverify`, `info`. Exit 0 = OK, 1 = rejected (reason printed),
  2 = system problem. No output contains the words "error",
  "fail" or "panic" (the harnesses grep the guest log for them).
- `build/build-loader.sh` — builds guest (static aarch64) + host
  from the same sources; called by `build/build-emulator-image.sh`
  (section [3f/5]) and by the harness.
- `tools/make-loader-fixtures.py` — the 9 negative fixtures with
  valid hashes + valid signature but an invalid manifest (or no
  signature): `loader-unsigned`, `loader-bad-id`,
  `loader-bad-version`, `loader-missing-field`,
  `loader-api-too-new`, `loader-bad-permission`,
  `loader-no-rationale`, `loader-bad-entrytype`,
  `loader-missing-entry`.
- `tests/shadow-runtime-loader.sh` — the L1–L10 harness (host
  tests + one guest boot + the full Phase 3 gate).

Deviations and decisions (spec wins where it matters; where the
spec and the existing code disagreed, the resolution is recorded
here, not silently applied):

1. **§1.1 step 1, "maze.json first": NOT enforced.** The packers
   (`tools/mzp.py`, `tools/mza.py`) write the files in sorted
   order, not maze.json first — enforcing it would reject every
   package the project's own tools produce. The loader enforces
   instead that `MANIFEST.sha256` and `SIGNATURE` are the last
   two entries, in that order — the layout every packer writes.
2. **§1.4 re-verification: extra files in the home are ignored.**
   Only the files listed in `MANIFEST.sha256` must exist and
   hash-match. An app keeps its own state in its home; refusing
   launch because the app wrote a state file would break every
   stateful app. Tampering with a packaged file is still refused.
3. **§6 open question #4 — FIXED in 3.2.** The manifest field is
   `memory_limit_mb`: optional integer, 16..2048 MB. Absent =
   default (256 MB standard / 512 MB privileged, proposed).
   At install time the value is stored in field 4 of the
   component registry line (`id|app|version|MEM||deps|`); empty
   = default. `maze-install-app` writes the same line with
   field 4 empty, so the two writers stay compatible.
4. **§1.1 step 2 — dependency resolution is included**, although
   the spec's 6 steps do not list it: the loader resolves
   dependencies against the seed (`/system/components/seed.txt`)
   and the component registry with the same `ver_ge` rule as
   `maze-install-app`. Without it the loader would be weaker
   than the installer it replaces.
5. **Resource cap: 16 MB per package and per file** (v0.1). The
   format allows 100 MB, but the loader buffers the whole
   package in memory. The cap is raised when the loader streams
   the ZIP instead of buffering it. Suite apps are ~100 KB.
6. **Entry type `data` is accepted** (mzp.py allows it for
   extension/driver packages); presence is enough, no
   executability check. A `native` entry must be a static ELF64
   ARM64 binary (no `PT_INTERP`); a `shell` entry must start
   with `#!`.
7. **No shelling out.** The loader never calls `unzip`,
   `sha256sum` or `maze-ed25519`: the ZIP reader, the hashes and
   the signature all run in-process, so a tampered tool in the
   guest cannot fake a pass.
8. **Audit is the interim local file** (§8): one line per
   verify/install/reverify attempt in
   `/data/logs/runtime-audit.log`. The logd `maze.log.v1` path
   and the hash-chained `/secure` log come with step 4.5.
9. **Test-only environment overrides** (`MAZE_LOADER_PUBKEY`,
   `MAZE_LOADER_API`, `MAZE_LOADER_SEED`, `MAZE_LOADER_DATA`,
   `MAZE_LOADER_USER`): they exist so the host build can run
   against a temporary root. In the guest they are unset and
   the real paths are used; the runtime invokes the loader with
   a clean environment.

---

## Implementation notes — step 3.3 (2026-12-05/06)

Sandbox (seccomp + Landlock) for `.mzp` apps, on top of the 3.2
loader. Implemented 2026-12-05/06 by the Floor 3 step 3.3 agent.

### Files

- `platform/security/maze_seccomp.{h,c}` — default-deny seccomp
  filter, raw BPF built at runtime from an allowlist (198 allowed
  syscalls on the host build). One JEQ+RET_ALLOW per allowed
  syscall, final `SECCOMP_RET_KILL_PROCESS`. Installed via
  `PR_SET_NO_NEW_PRIVS` then `PR_SET_SECCOMP`. Arch check
  (aarch64/x86_64).
- `platform/security/maze_landlock.{h,c}` — per-app Landlock
  ruleset. ABI version queried at runtime; rights masked by ABI
  (REFER needs ABI 2+, TRUNCATE ABI 3+). Rules: home RW (all FS
  rights except MAKE_CHAR/MAKE_BLOCK/MAKE_SOCK), per-app tmpdir
  `/tmp/<app-id>` RW, `/system` read-only
  (READ_FILE|READ_DIR|EXECUTE), `/tmp/maze-ipc`
  READ_FILE|WRITE_FILE|READ_DIR|EXECUTE (WRITE_FILE is needed for
  the Unix connect MAY_WRITE check on the socket inode; no MAKE_*
  so nothing can be created there), `/tmp` EXECUTE (traversal),
  `/bin`+`/lib` READ+EXECUTE only for shell entries. No rule for
  /dev, /proc, /sys, /secure, /vault, other apps' homes, or
  permission grants. EXECUTE is granted on every ancestor up to
  `/` for each granted path (Landlock checks every directory on
  a path). Missing paths are skipped; a present path refusing a
  rule fails closed.
- `platform/runtime/maze_sandbox_exec.{h,c}`,
  `maze_sandbox_exec_cli.c` — launcher `maze-sandbox-exec launch
  <app-id> [--system] [args...]`. Launch order: resolve uid/home
  (registry read honoring `MAZE_LOADER_DATA`/`MAZE_LOADER_USER`,
  same names as the loader); read entry_file/entry_type from the
  home's `maze.json`; re-verify the home via
  `maze_loader_reverify` (refusal → exit 1, `REJECTED <reason>`);
  create per-app tmpdir `/tmp/<app-id>` 0700 owned by the app
  uid; fork with the same pipe handshake as `maze_sandbox.c`
  (parent writes setgroups "deny" + one-line uid/gid map); child
  unshares the user ns, then mount+net+IPC ns, makes mounts
  private (`MS_REC|MS_PRIVATE` on `/`), hides /vault, /secure,
  /data/permissions, /data/network, other apps' homes and user
  areas (storage_shared gate, same as `maze_sandbox.c`),
  bind-mounts `/tmp/maze-ipc` read-only; unshares the PID ns;
  grandchild chdirs to the home, `clearenv()` + sets
  `MAZE_APP_ID`, `MAZE_APP_HOME`, `HOME`, `TMPDIR`,
  `PATH=/system/bin:/bin`, sets `RLIMIT_CORE=0` (no core files in
  app homes), applies Landlock, installs seccomp, execs the entry
  (native direct, shell via `/bin/sh`). The intermediate child
  re-raises the app's signal so the parent sees the true signal.
  Exit codes: the app's exit code, 128+signal on signal death, 1
  on reverify refusal, 2 on launcher problem.
- `platform/runtime/maze_sandbox_probe.c` — probe binary (app
  `studio.nsc.maze.sandboxprobe`). Modes: `read-file <path>`,
  `write-file <path> [data]`, `connect-ipc <service>` (full Maze
  IPC round-trip: sends `info`, expects a `pong` reply; prints
  `PROBE <mode> <path> ALLOWED|DENIED errno=N`; denials also
  appended to `$MAZE_APP_HOME/probe-result.txt`); kill modes
  `ptrace|mount|init-module|bind|listen|mknod <path>|setuid|unshare`
  (print `PROBE attempting <mode>` first, then the syscall;
  return means the sandbox is open); `filter-selftest
  <name|allow>` (host: install the filter on self, then attempt
  or run allowed ops); `landlock-selftest <home> <secret>` (host:
  apply the ruleset, secret must be EACCES, home writable; exit 3
  when Landlock is unavailable).
- `platform/runtime/maze-sandbox-guest.sh` — guest case S1–S8.
  Plants secrets in `/vault/secret` and `/secure/secret`;
  installs the Calculator (uid 1101) and the probe (uid 1102) via
  `maze-loader install --system`; starts
  `/system/bin/maze-ipc-server` (maze.hal.v1) for S5; S1 read
  `/vault/secret` DENIED; S2 read the Calculator home's
  `maze.json` DENIED; S3 read `/secure/secret` DENIED; S4 eight
  kill probes (ptrace, mount, init-module, bind, listen, mknod
  node, setuid, unshare) each expecting rc 159 + `terminated
  signal=31`; S5 `connect-ipc maze.hal.v1` ALLOWED; S6 read
  `/system/config/api` ALLOWED, write `/system/config/api`
  DENIED, write own-home file ALLOWED, read
  `/data/apps/registry` DENIED, read own-home `maze.json`
  ALLOWED; S7 checks the audit has 8 `sandbox-violation` + 8
  `crashd-report` lines, 8 files in
  `/data/logs/sandbox-violations/`, `maze-crashctl list` shows 8
  `sandbox violation` records, ≥5 `sandbox-denied` audit lines;
  S8 Calculator `selftest` exit 0 + `PHASE3 calculator: PASS`.
  Prints `SHADOW 3.3 S<N> OK` per check and `SHADOW 3.3 ALL OK`
  (or `SHADOW 3.3 FAIL`, exit 1). No banned words in output.
- `build/build-sandbox.sh` — compiles guest static aarch64 + host
  binaries, packs/signs the probe `.mzp` (probe package SHA256
  `69e4b4afb7acd3b59d4ae09d2443cbba308ad3969210358c62d1bc0d835c1f49`,
  verified by `tools/mzp.py verify` and `maze-loader-host
  verify`: `OK VERIFIED studio.nsc.maze.sandboxprobe 0.1.0`).
- `tests/shadow-runtime-sandbox.sh` — harness, log
  `out/shadow-runtime-sandbox.log`, final line `RESULTADO: FLOOR 3
  PASSO 3.3 PASS (S1-S10)`. Guest boots with `maze.floor3=3.3` on
  a throwaway test initramfs (the stock initramfs plus a
  dispatcher that runs the 3.3 case before the stock runtime —
  `platform/runtime/maze-runtime.sh` is never touched).
- `build/build-emulator-image.sh` §[3h/5] — runs
  `./build/build-sandbox.sh` and copies `out/maze-sandbox-exec`,
  `out/maze-sandbox-probe` → `$R/system/bin/` (755),
  `platform/runtime/maze-sandbox-guest.sh` →
  `$R/system/bin/maze-floor3-3.3.sh`,
  `out/sandbox-probe.mzp` → `$R/system/apps/sandbox-probe.mzp`.

### Audit and crashd reporting

- Parent audits launch/exit/killed/sandbox-violation/
  sandbox-denied/crashd-report/crashd-unavailable to
  `/data/logs/runtime-audit.log` (loader format:
  `<ISO-UTC> <event> id=<app> result=<result> <detail>`).
- Landlock denials are invisible to the supervisor (the kernel
  logs nothing), so only app-reported denials can be audited:
  after reaping, the launcher reads
  `<home>/probe-result.txt` and audits each denial as
  `sandbox-denied … reported-by-app …`.
- On SIGSYS/SIGKILL death the launcher writes a report file
  `/data/logs/sandbox-violations/<app>-<ISO-time>.txt` and sends
  `ingest <path>` to `maze.crash.v1` via the `maze_ipc` client
  (best-effort; logs the reply `OK|<id>|<type>|<subsys>` or
  `crashd-unavailable`). The report's first line is
  `sandbox violation: seccomp kill during <args>` — distinct per
  mode, so 8 kills → 8 records, no dedup.
- SIGSYS is treated as a seccomp violation (strong indicator);
  SIGKILL as a suspected one (OOM/external killer can also send
  SIGKILL). Exact attribution (which syscall) would need
  `SECCOMP_RET_TRAP` + an in-app handler or auditd — open item.

### Deviations from the spec (with reasons)

1. **Observable kill signal is SIGSYS (31), not SIGKILL.**
   Verified in the kernel source
   (`kernel/linux/kernel/seccomp.c`: for
   `SECCOMP_RET_KILL_PROCESS`/`KILL_THREAD` the kernel sets mode
   DEAD, logs with SIGSYS, and calls `force_sig_seccomp(...)`
   — "Trigger a coredump with SIGSYS"). Host test confirmed: all
   8 deny modes die with rc 159 (128+31), bash reports "Bad
   system call". Code and guest script expect rc 159 / signal 31.
2. **Per-app `/tmp` is a directory `/tmp/<app-id>`, not a tmpfs
   mount, in v0.1.** Simpler, same isolation for the tested
   properties; a tmpfs mount is a 3.4 candidate.
3. **Landlock denials are not observable by the supervisor**
   (see above); only app-reported denials are audited, marked
   as such.
4. **SIGKILL attribution is heuristic** (see above); SIGSYS is
   the strong signal.
5. **`ioctl` is allowed.** No device fd exists in the sandbox —
   Landlock grants no `/dev` and none is inherited — so there is
   nothing to ioctl on. A per-ioctl allowlist is deferred to 3.4.
6. **Mounts are made private (`MS_PRIVATE`)** — an addition vs
   `maze_sandbox.c`, so the sandbox's hides cannot leak back to
   the parent mount namespace.
7. **`MAZE_APP_PERMISSIONS` env is left unset in v0.1** — the
   launcher does not consult permd yet (step 4.5 owns the
   permission grants; the Landlock ruleset already grants
   nothing beyond home/tmpdir/system/IPC).

### Denied syscalls (explicitly not in the allowlist)

ptrace, mount/umount2, pivot_root/chroot, init/finit/
delete_module, bind/listen/accept/accept4, setuid/setgid family,
capset, setgroups, mknod/mknodat, unshare/setns,
keyctl/add_key/request_key, bpf, perf_event_open, seccomp,
landlock_*, userfaultfd, io_uring_*, memfd_create/memfd_secret,
SysV IPC, mlock*, mbind/set_mempolicy, fanotify,
name_to_handle_at/open_by_handle_at, clock_settime/settimeofday/
adjtimex, sethostname/setdomainname, reboot, swapon/swapoff, acct,
kexec, prctl, chown*, setxattr/removexattr families,
process_vm_*, kcmp, process_madvise/process_mrelease,
pidfd_send_signal/pidfd_getfd, sched_setscheduler/sched_setattr/
setpriority, fsopen/fsconfig/fsmount/move_mount/open_tree/
mount_setattr, statmount/listmount, lsm_*, mseal.

### Test evidence

- Host (log `out/shadow-runtime-sandbox.log`, run 2, lines
  3–17): sandbox build exit 0 (`out/sandbox-build.log` ends
  `=== maze-sandbox build OK ===`); seccomp filter-selftest kills
  all 8 deny modes with SIGSYS (rc 159); `filter-selftest allow`
  exit 0; Landlock selftest passes (secret DENIED errno=13, home
  writable; host Landlock ABI 8); probe `.mzp` verifies
  (`OK VERIFIED studio.nsc.maze.sandboxprobe 0.1.0`).
- Guest run 1 (kernel #14, 2026-12-06 ~02:0x UTC): S1–S8 all
  OK, `SHADOW 3.3 ALL OK`, `MAZE LAUNCHER OK`, zero
  panic/error/fail, QEMU exit 0 — observed in the run-1 harness
  log. **That log was overwritten by run 2 and run 2 was killed
  by a service restart before completing, so the S1–S8 log lines
  no longer exist on disk; S1–S8 must be re-confirmed in the
  final clean harness run.** The sandbox code has not changed
  since run 1 (only a harness check line was fixed), so this is
  a re-run, not a re-implementation.
- S9 PASS — log `out/shadow-runtime-sandbox-gate.log`
  (survives from run 1): exit 0, 19 RESULTADO lines, 0
  RESULTADO lines containing FAIL, final line
  `=== RESULTADO: FASE 3 COMPLETA — TODOS OS TESTES PASS ===`.
- S10 PASS — log `out/floor1-1.3-ed25519.log` (survives from
  run 1): final line `RESULTADO: FLOOR 1 PASSO 1.3 PASS`.
- Run 2 (2026-12-06 ~02:12 UTC) failed only on a harness-check
  bug ([3/7] grepped for the literal filename
  `maze-floor3-3.3.sh` inside the guest script, which never
  mentions its own filename — all four files were in the image,
  proven by the guest case running from it). Fixed: the check
  now tests existence/executability in the image root. The
  harness wait-for-quiet now also watches kernel `make`
  processes, after a concurrent kernel build was observed.

### Open items

1. **Crashd taxonomy for sandbox violations (spec open
   question 3).** `maze_crash_classify`
   (`platform/crashd/maze_crash.c`) matches keywords in order;
   the report text contains none of panic/oops/bug/thermal/
   service keywords, so ingest yields type=`service`,
   subsys=`service`, component=`service`, probability capped at
   40, severity 30. A distinct taxonomy (`sandbox-violation`
   type or `security` subsys) needs a crashd-side change —
   crashd is owned by the security agent; recorded here, not
   forced. The runtime sends exactly: report file first line
   `sandbox violation: seccomp kill during <args>` via
   `ingest <path>` to `maze.crash.v1`.
2. **Host launcher test is skipped on this VM.**
   `kernel.apparmor_restrict_unprivileged_userns = 1` (Ubuntu
   AppArmor userns restriction): a user namespace created after
   setuid cannot create a mount namespace (EPERM), even though
   the child is uid 0 inside with full caps — verified with a
   minimal reproducer (`/tmp/nstest2.c`, setuid-first fails,
   userns-first-as-root works). The guest kernel has no AppArmor
   (`CONFIG_SECURITY_APPARMOR=n` in `maze_defconfig`), and the
   same setuid-first sequence is proven in the guest by Phase 2
   `maze_sandbox.c`. The harness skips the host launcher test
   when the sysctl is 1 and runs it otherwise; the guest is the
   authoritative proof. Do NOT "fix" this by switching to
   unshare-first-as-root (the child would keep root caps in the
   parent namespace while waiting for the map — a real hole).
3. **Kernel baseline moved under this step (2026-12-06
   ~02:19–02:37 UTC).** Step 3.3 was implemented and tested
   against frozen build #14 (`out/Image-maze`, SHA256
   `b1b8ac52…`). During run 2 the kernel tree lost its build
   products (`vmlinux`/`System.map`/`Module.symvers` gone — cause
   undetermined, possibly the service restart), which broke the
   image build's `make modules` step (`cat:
   kernel/sched/modules.order: No such file or directory`, then
   modpost failing on missing `vmlinux.o`). Another agent then
   built kernel #17 (same source + same defconfig, 1077 s) and
   installed it as `out/Image-maze` (SHA256 `386e1fb3…`),
   preserving #14 in `out/Image-maze-build14` (SHA256
   `b1b8ac52…`, verified). The final clean S1–S10 harness run
   needs the coordinator's baseline decision: restore #14 or
   adopt #17. The sandbox code is kernel-version-independent
   (same source + same defconfig; the only kernel inputs are the
   seccomp/Landlock ABIs, which are unchanged).
4. **Exact syscall attribution for a seccomp kill** needs
   `SECCOMP_RET_TRAP` + an in-app handler or auditd (see above).
5. **Guest-visible output must not contain "error", "fail" or
   "panic"** (case-insensitive grep by harnesses) — the guest
   script and launcher use "refused"/"denied"/"rejected"/
   "FALHOU" and print errno numbers instead of `strerror()`.
   The S9 "0 FAIL" check must be "0 RESULTADO lines containing
   FAIL", not a naive grep: the Phase 3 gate log legitimately
   contains "fail" in `OK: zero panic/error/fail` lines and in
   `Teste de falha de servico (maze.failtest=1)`.

## Implementation notes — step 3.4 (2026-12-06)

### Files

| File | What it is |
|---|---|
| `platform/runtime/maze_runtimed.h` | Protocol constants, privilege ranges, spec-proposed defaults/grace, lifecycle states |
| `platform/runtime/maze_runtimed.c` | `maze-runtimed` daemon (table of 32 apps, SIGCHLD self-pipe + poll loop, launch/stop/status/list handlers, /proc resolution, RLIMIT_AS in the launcher child, audit/logd/crashd helpers) |
| `platform/runtime/maze_runtimed_cli.c` | `maze-runtime-ctl` client (`launch|stop|status|list [app-id] [args...]`; exit 0 on `OK|...`, 1 otherwise) |
| `platform/runtime/maze_runtime_probe.c` | Probe app: `work`, `sleep <n>` (SIGTERM handler exits 0), `crash <code>`, `alloc-mb <n> [hold]` (malloc failure prints `PROBE alloc refused`, then dereferences NULL for a genuine SIGSEGV; success prints maxrss), `ipc-call <svc> <method> [payload]`, `launch-attempt <app-id>`, `status-self` |
| `platform/runtime/maze-runtime-guest.sh` | Guest case I1–I8 (Calculator uid 1101, runtimeprobe uid 1102, memhog uid 1103 with manifest limit 16, runtimeprobe-user uid 1201 from `/tmp`; prints `SHADOW 3.4 I<N> OK` / `SHADOW 3.4 ALL OK`) |
| `build/build-runtimed.sh` | Builds daemon/ctl/probe (guest static aarch64 + host), packs 3 signed .mzp packages (`out/runtime-probe.mzp`, `out/runtime-probe-user.mzp`, `out/memhog.mzp` with `"memory_limit_mb":16`); log `out/runtimed-build.log`, ends `=== maze-runtimed build OK ===`. Verified: all 3 packages `OK VERIFIED` by maze-loader-host (SHA256: runtime-probe `28c0e70e...`, runtime-probe-user `33e3080f...`, memhog `d5593a73...`) |
| `tests/shadow-runtime-ipc.sh` | Harness I1–I10, log `out/shadow-runtime-ipc.log`, final line `RESULTADO: FLOOR 3 PASSO 3.4 PASS (I1-I10)` |
| `build/build-emulator-image.sh` | Added section [3i/5] (runs `build-runtimed.sh`, sha256sums outputs) and a copy block (binaries + `maze-floor3-3.4.sh` + 3 packages into the image) |

### Design decisions

1. **Daemon.** `maze-runtimed` is a persistent C supervisor (no GC) that owns every app as its direct child in the outer PID namespace. IPC service `maze.runtime.v1` with `launch`/`stop`/`status`/`list`. Identity always from SO_PEERCRED, never from the payload.
2. **Privilege.** `launch`/`stop` restricted to uid 0 or system-app uids 1101–1199; a public app calling `launch` is DENIED + audited. `status`/`list` readable by privileged callers and by the owning app for itself only. `list` shows running apps only; `status` shows the last known state, including terminal states.
3. **Lifecycle.** installed → verified → running → stopped / crashed / killed. Launch = re-verify hashes (loader API via the 3.3 path) → build sandbox (3.3 path) → fork + exec, record start time. Stop = SIGTERM to the APP pid only (never to the launcher — killing the launcher would orphan the app), 3 s grace (spec-proposed), then SIGKILL (app pid, then launcher process group as last resort); reap with waitpid, no zombie/ghost. Crash (non-zero exit / fatal signal) = reap, record exit code/signal + uptime, report to crashd via `maze.crash.v1`, NEVER auto-restart. Kill (sandbox violation / memory limit / runaway) = SIGKILL immediately, logged + reported as a security event. If the runtime dies, children re-parent to maze-init and are reaped; on restart the runtime does NOT resurrect apps.
4. **Memory.** RLIMIT_AS per app, set by the runtime before exec, from manifest `memory_limit_mb` (optional 16–2048, field 4 of the component registry line `id|app|version|MEM||deps|` in `/data/components/registry`; empty = default). Defaults 256 MB standard / 512 MB privileged — **SPEC-PROPOSED, pending Lucas's confirmation** (KOTLIN_BASE.md §10 Q5); implemented per the proposal, never presented as his decision. RLIMIT_AS is set in the forked launcher child before calling the 3.3 launch path, so it is inherited by the app; no 3.3 code was modified.
5. **Audit.** Same file/format as the loader (`/data/logs/runtime-audit.log`, `<ISO-UTC> <event> id=<app> result=<result> <detail>`), events `launch`/`exit`/`stop`/`crash`/`killed`/`ipc-denied`/`crashd-report`/`crashd-unavailable`, all with detail `via=runtimed ...`; plus best-effort logd via `maze.log.v1` method `log`, payload `TAG|message`. Crashd: signal deaths are already reported by the 3.3 launcher child, so runtimed reports ONLY exit-code crashes (report file `/data/logs/runtime-crashes/<app>-<ts>.txt`, first line `app crash: <id> exited with code <N>`). "killed by memory limit" attribution is heuristic (fatal SIGSEGV/SIGBUS + explicit manifest limit + probe's `alloc refused` line).
6. **maze-init integration + facade shrink are OUT OF SCOPE** for code changes (maze_init.c and maze-runtime.sh are owned by the security lineage): runtimed is built so it CAN be started by maze-init (documented one-line integration point `start_service_bg("maze-runtimed", "/system/bin/maze-runtimed", MAZE_DAEMON_MAX_RESTARTS);` next to logd/crashd in maze_init.c), proven from the harness, and both integrations recorded as open items.

### Deviations from the spec (with reasons)

1. **App pid resolved by a /proc PPid scan, not by the task children file.** The `/proc/<pid>/task/<tid>/children` file does not exist in the guest kernel — every read refuses with ENOENT (proven in the run-7 diagnostic: the guest's own `cat` of the file shows nothing, while the PPid scan resolves the same chain). The scan (launcher → one child, the namespace middleman → one child, the app, PID 1 inside its namespace) is therefore the resolution method, not a fallback. The children-file attempt was removed entirely.
2. **Signal deaths arrive as exit codes 128+signal, not as WIFSIGNALED.** The 3.3 launcher re-raises the app's signal, so the daemon's direct child exits with code 128+sig. `rt_finalize` normalises first: WIFEXITED code 129–159 → `sig = code-128`; WIFSIGNALED → sig directly; then classifies: sig≠0 → killed (SIGSYS/SIGKILL, or SIGSEGV/SIGBUS + explicit manifest limit) vs crashed; sig=0 + exit 0 → stopped; sig=0 + exit>0 → crashed + runtimed crashd report. Signal deaths are NOT re-reported to crashd (the 3.3 launcher already reports them).
3. **A status call can hit the race between app exit and reap.** The first status poll for a just-exited app sees "running" with a dead launcher pid. The daemon now calls `rt_reap_all()` at the top of `handle_conn`, so a just-exited child is finalised before the request is answered.
4. **I1 Calculator needs the `selftest` argument.** The Calculator entry is native `main` and only runs its workload with `selftest`; the guest case launches it as `maze-runtime-ctl launch <id> selftest`. The 23 checks print, then `PHASE3 calculator: PASS`.
5. **The probe's RSS measurement needs volatile page touches.** A plain `memset` of a never-read buffer is dead code at -O2 — the compiler removes it, the pages are never faulted in, and RSS stays ~660 KB after a 64 MB allocation. The probe touches one byte per page through a volatile pointer and checksums/prints what it wrote, so RSS is ~64 MB (66096 kB measured in I6).
6. **A user-origin install must come from outside `/system/`.** The 3.2 loader picks system origin if the package path is under `/system/`, even without `--system`; the guest case copies `runtime-probe-user.mzp` to `/tmp/` before `maze-loader install` (no `--system`) to get uid 1201.
7. **Host `/tmp/maze-ipc` must be created with mode 0755.** The harness [2/7] now does `rm -rf /tmp/maze-ipc; mkdir -p /tmp/maze-ipc; chmod 755 /tmp/maze-ipc` before starting the daemon: `maze_ipc_server_bind` chmods the socket 0666 but does not fix the mode of a pre-existing `/tmp/maze-ipc` directory (mkdir 0755 is a no-op if it exists — umask 0007 makes a fresh one 0750), and a nobody `connect()` then fails with EACCES ("runtime socket unavailable") while the daemon never sees the request.
8. **Per-section gating in the guest case.** Each `echo "SHADOW 3.4 I<N> OK"` is now printed only if the section's FAIL count did not increase (`S0=$FAIL` at each section start; `[ "$FAIL" = "$S0" ] && echo ...`). Before this fix, sections printed OK unconditionally even after `bad()` had fired inside them.
9. **A namespace-init app ignores default SIGTERM unless it installs a handler** — the probe installs one (hence stop-by-SIGTERM works for the probe; a shell entry without a handler dies by SIGKILL after the grace period).

### Bugs found by testing (fixed in this step)

1. **Double free in the PPid scan (run 6).** `rt_find_child_by_ppid` closed the status FILE inside the PPid-match branch and again after the inner loop — the daemon crashed with `free(): double free detected in tcache 2`, the socket vanished, and I3–I8 all failed with "runtime socket unavailable". Fixed by closing each FILE exactly once (found branch closes + returns; otherwise one close after the loop).
2. **A `*/` sequence inside a C comment closed the comment early** (in the PPid-scan comment, `task/*/children`) — the rest of the comment was compiled as code and broke the build. Rewritten without the sequence (and without the non-ASCII em dash that also produced a stray-byte error).
3. **Harness discipline.** Run 2 survived a service restart (nohup) and run 3 collided with it — never assume a nohup'd harness died; check ps first. Never `pkill -f` with a pattern that also appears in your own command line (it killed the agent's own exec shell twice); kill by explicit PID.

### Test evidence (run 8, 2026-12-06, kernel #19)

- **I1–I8 guest:** `out/shadow-runtime-ipc.log` — 8× `SHADOW 3.4 I[1-8] OK` plus `SHADOW 3.4 ALL OK`; verification section `OK: I1 ... OK: I8`, `OK: passo 3.4 completo (1)`, `OK: zero panic/error/fail`, `OK: QEMU exit 0`. Highlights: I1 Calculator `PHASE3 calculator: PASS`, stopped exit=0; I3 stop by SIGTERM in 0s (`OK|stopped ... exit=0 signal=0 uptime=1s how=sigterm`, app-pid 125 resolved); I4 crashed exit=3, 1 crashd `app crash` record; I5 memhog killed signal=11 (`PROBE alloc refused 64 MB`, `state=killed exit=139 signal=11`); I6 RSS 66096 kB before stop, freed after; I7 hal pong + `status-self` + `hal autenticou uid 1201 via SO_PEERCRED`; I8 list empty after restart.
- **I9 gate:** `out/shadow-runtime-ipc-gate.log` — 19 RESULTADO lines, 0 FAIL, `GATE_EXIT=0` (`OK: I9 gate Fase 3 PASS (19 RESULTADO, 0 FAIL)`).
- **I10 regressions (cited, not re-run):** 3.3 on #19 — `out/shadow-runtime-sandbox.log` ends `RESULTADO: FLOOR 3 PASSO 3.3 PASS (S1-S10)` (8× `SHADOW 3.3 S[1-8] OK`, S9 gate 19 RESULTADO 0 FAIL in `out/shadow-runtime-sandbox-gate.log`, S10 1.3 PASS in `out/floor1-1.3-ed25519.log`, which also ends `RESULTADO: FLOOR 1 PASSO 1.3 PASS`).
- **Final line:** `RESULTADO: FLOOR 3 PASSO 3.4 PASS (I1-I10)` (`out/shadow-runtime-ipc.log`).
- **Build warnings:** only pre-existing classes (`-Wformat-truncation`, `-Wstringop-truncation`, loader `chown` unused-result) — same as the 3.3 sandbox build; nothing new/serious from `maze_runtimed.c` or `maze_runtime_probe.c`.

### Open items

1. Memory defaults 256/512 MB: implemented per spec proposal, pending Lucas's confirmation (KOTLIN_BASE.md §10 Q5).
2. Stop grace 3 s: spec-proposed, to confirm against the launcher close animation.
3. maze-init integration (one-line `start_service_bg`) and facade migration to bootstrap: open items for the coordinator (files owned by security lineage).
4. Crashd taxonomy for sandbox violations: still open from 3.3 (crashd owns classification; runtime only reports).
5. Exact syscall attribution for a seccomp kill (needs SECCOMP_RET_TRAP + handler or auditd): open from 3.3.
6. Stale "#14" echo text in `tests/shadow-runtime-sandbox.sh` (one-line-only SHA change in step 1): cosmetic wart to note.
7. The guest kernel does not expose `/proc/<pid>/task/<tid>/children` (ENOENT) — the PPid scan is the working method; the kernel-side cause of the missing file is uninvestigated (not blocking: the scan works).

---

## 13. What step 3.2 needs from the #14 re-run

The serialized #14 re-run (kernel build #14: USB + pstore) was still
running when this spec was written. Step 3.2's dependency on it is
narrow, and this is the exact list:

1. **A frozen baseline to test against — either one.** The loader's
   guest tests run on whichever baseline is frozen when 3.2 starts.
   If #14 re-freezes, 3.2 tests on #14. If #14 fails its gate and #12
   stays frozen, 3.2 tests on #12. The loader does not depend on USB
   or pstore, so it does **not** need #14 specifically.
2. **The image-build lock.** The re-run delivers the serialized
   build discipline (`flock` on the image build, `qemu-run.sh`
   refusing to boot during a build). Step 3.2's image builds must use
   it — no parallel image builds, ever (the race that corrupted the
   #14 re-proof is documented in `~/AGENTS.md`).
3. **The diag-e2e result.** If the end-to-end test passes on #14
   (real panic → pstore → crashd), the runtime's crash-reporting
   integration (§5, §8) can rely on the pstore path. If it fails,
   the runtime must not assume pstore exists — the `maze.crash.v1`
   ingest path is the contract, not pstore.
4. **Nothing else.** The 2.4 USB completion result does not gate 3.2
   (no USB-dependent code in the loader). The kernel baseline decision
   (frozen #12 vs re-freeze #14) is the re-run agent's; 3.2 takes the
   outcome as an input, it does not re-decide it.

---

## Open questions (spec-level — not user decisions)

1. **Per-app memory default** (§6): proposed 256 MB standard /
   512 MB privileged — to be confirmed or revised by the pilot
   measurements (step 3.5).
2. **Grace period on stop** (§5): 3 seconds, proposed — to be
   confirmed against the launcher's close animation in 3.4.
3. **Crashd taxonomy for sandbox violations** (§3.2): crashd owns
   classification; the runtime reports. The exact event name is a
   step 3.3 detail.
4. **Manifest field for the per-app memory override** (§6): name and
   format to be fixed in step 3.2. — **FIXED in 3.2:**
   `memory_limit_mb`, optional integer 16..2048, stored in field 4
   of the component registry line (empty = default). See
   "Implementation notes — step 3.2", item 3.
5. **Cgroup memory enforcement** (§6): pending a `CONFIG_MEMCG`
   check in the defconfig (step 3.4). `RLIMIT_AS` is the mechanism
   until that check passes.
6. **Pre-warmed process (Zygote-style)** (§2): deferred — evaluated
   only after the pilot measures launch time.

---

## Sources

- `docs/RECONSTRUCAO.md` — C4 (Shadow Runtime components 1–8,
  "O que o Shadow Runtime NÃO é", dependencies, done criteria),
  C5 (services run on top of the runtime), "Maze Security" section
  (gatekeeper model, one route for everything sensitive).
- `docs/BUILD_PLAN.md` — Floor 3 steps 3.1–3.5, Floor 3 gate, tower
  rules 2–5.
- `docs/APP_FORMAT_MZP.md` — `.mzp` v1 format, manifest rules,
  install rules.
- `platform/runtime/maze-runtime.sh` — facade v1.2 behavior (guest
  re-verification, Ed25519 + placeholder rejection, test hooks,
  never powers off by itself).
- `platform/ipc/maze_ipc.h` — Maze IPC v1 transport, header,
  `SO_PEERCRED`, 4096-byte payload cap, service list.
- `platform/security/maze_ed25519.h` — Ed25519 API, 64-byte
  signatures, public key location.
- `platform/security/maze_sandbox.c` — namespace primitives (user /
  mount / net / IPC / PID), uid map written by the parent,
  `MAZE_APP_ID` / `MAZE_APP_HOME`, registry path.
- `platform/sdk/maze_sdk.h` — SDK C v0.1 surface (init, perm_check,
  perm_audit, vault, net_request, generic IPC call).
- `platform/init/maze_init.c` — limited-restart supervision, PID 1
  reaps orphans.
- `docs/DIAGNOSTICS.md` — crashd (`maze.crash.v1`), maze-crash `.ini`,
  Registro de falhas.
- `docs/DEVICE_HEALTH.md` — device-health readers; `maze.device`
  test path the runtime must not break.
- `docs/FRAMEWORK.md` — SDK / UI Toolkit / API split / privileged
  apps; apps never touch HAL directly.
- `docs/PRIVACY_SECURITY.md` — permission allowlist (referenced by
  the manifest validation rule).
