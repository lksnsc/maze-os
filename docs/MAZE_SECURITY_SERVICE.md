# Maze Security Service — C5 Service Contract (`maze.security.v1`)

- **Version:** v0.1 draft (2026-12-05)
- **Status:** CONTRACT ONLY — no implementation. This document defines the
  interface the Floor 4 step 4.5 implementation builds against. Nothing
  here is "proven". Behavior is specified; verdicts belong to the Floor 4
  gate and to Lucas.
- **Service:** `maze-securityd`, the Maze Security module.
  Binary lives in read-only `/system/security/`; state lives in `/secure`.
- **Sources:** `docs/RECONSTRUCAO.md` (Maze Security cross-layer section,
  C5/C6), `docs/PRIVACY_SECURITY.md` (security rules + kernel security
  route), `docs/PASSKEYS.md` (§11 placement table), `docs/MAZE_MOBILE_SERVICES.md`
  (§4, §8), `docs/BUILD_PLAN.md` (Floor 4 step 4.5, Floor 4 step 4.7,
  Floor 5), `docs/SHADOW_RUNTIME.md` (§4 Maze IPC, §7 permissions),
  `docs/PARTITIONS.md` (`/secure` layout), `docs/FIRMWARE.md` (§9,
  §12.5 — module contents).
- **Rule of this document:** every rule cited from a source doc is marked
  with its source. Anything this contract itself defines (method names,
  field names, wire shapes) is new protocol design, marked **v0.1 draft**,
  and may be revised by the Floor 4 implementation gate. No rule from a
  source doc is changed here; conflicts found are recorded in §13, not
  resolved.

## 1. Role and placement

`maze-securityd` is the C5 system service for Maze Security. It is the
**module** in the cross-layer Maze Security design (`docs/RECONSTRUCAO.md`,
"Maze Security — onde entra"):

| Layer | Piece | Who decides |
|---|---|---|
| C1 Kernel | The security route: auth levels, 1 h delay, `/sandbox` confinement, elevation tokens with expiry | **Decides.** The kernel never trusts a userspace claim. |
| C2 Base native | Execution: Permission Manager, Sandbox, Crypto Vault, keys, hash-chained audit log in `/secure`, self-defense | Executes what the kernel decided. |
| C4 Shadow Runtime | The gatekeeper: asks the route before any sensitive operation | Asks. Never decides, never talks to the kernel directly (§11). |
| **C5 This service** | **The module: policy, passkey authenticator, quarantine, audit query, integrity status** | **Asks the kernel, serves the UI. Never decides a grant by itself.** |
| C6 Framework/apps | What the user sees (Settings › Security, Controle Administrativo, Passwords app) | Collects input only; see `docs/MAZE_SECURITY_UI.md`. |

**The one rule for everything sensitive** (`docs/RECONSTRUCAO.md`):
security, biometrics, payments, passkeys, and any sensitive action go
through the same route — the window only collects the master password
(or a confirmed biometric), the kernel decides, everything is audited.
Nothing bypasses it: not an app, not a service, not the UI.

**Floor placement:** Floor 4, step 4.5 (`docs/BUILD_PLAN.md`). The
implementation of step 4.5 was ordered by Lucas on 2026-12-04 (full
route from the kernel; corrected 2026-12-05 — previously mis-recorded
as stopped). This contract is the design the implementation builds
against. The C6 interface that consumes this service is Floor 5/6
(`docs/MAZE_SECURITY_UI.md`).

## 2. Transport — Maze IPC

The service reuses the Maze IPC transport already implemented
(`platform/ipc/maze_ipc.h`, specified in `docs/SHADOW_RUNTIME.md` §4).
This contract does not re-specify the transport; it binds to it:

- **Socket:** Unix stream socket `/tmp/maze-ipc/maze.security.v1.sock`
  (`MAZE_IPC_SOCK_DIR` + service name).
- **Service name:** `maze.security.v1`. A v2 service is a new socket
  name (`maze.security.v2`); v1 stays until every client migrates
  (same versioning rule as `docs/SHADOW_RUNTIME.md` §9).
- **Message:** header (`maze_ipc_header_t`: `version` = 1,
  `caller_uid`, `caller_pid`, `service[64]`, `method[64]`,
  `payload_len`) + payload, at most 4096 bytes
  (`MAZE_IPC_MAX_PAYLOAD`). Host byte order.
- **Authentication:** the server authenticates the peer with
  `SO_PEERCRED`. The `caller_uid` / `caller_pid` are filled in by the
  kernel, not by the caller. **A service never trusts the payload's
  claimed identity.** Identity is always the `SO_PEERCRED` uid/pid.
- **Payload encoding (v0.1 draft):** JSON objects, UTF-8, same
  conventions as the other Maze IPC v1 services. Field names below
  are the wire names. Unknown fields are ignored; missing required
  fields are a protocol error (`INVALID_REQUEST`), never a default
  grant.
- **No anonymous calls, no broadcast.** An app cannot offer a service,
  only consume one (the runtime enforces this at launch: `/tmp/maze-ipc`
  is a read-only bind in the app mount namespace, `bind`/`listen`
  denied by seccomp — `docs/SHADOW_RUNTIME.md` §4).

## 3. Who may call what

Caller identity is the `SO_PEERCRED` uid. Uid ranges are the installed
ones (`docs/RECONSTRUCAO.md` C5): system uids 1101–1199, user-app uids
1201–1299, uid 0 = root/init.

| Caller | May call |
|---|---|
| uid 0 (root: maze-init, Recovery, `maze-secure` tooling) | All methods. |
| Privileged system services (system uids 1101–1199): Shadow Runtime, MMS (`maze.account.v1`), installer, Permission Manager | `check_grant`, `request_sensitive_change`, `quarantine_status`, `audit_event` (via §11), `integrity_status` (read-only). Never `set_auth_level` / `set_trusted_place` directly — those go through `request_sensitive_change` with a kernel grant. |
| Privileged apps (System API, NSC-signed): Settings, Passwords, Maze Security interface, Maze Store, System Update | `request_grant` (to open the Controle Administrativo flow), `request_sensitive_change`, `quarantine_status`, `audit_query` (own scope — see §4.7), `integrity_status`. Never `set_auth_level` / `set_trusted_place` directly. |
| Public apps (API pública) | **Nothing on this service.** A public app calling any `maze.security.v1` method is denied (`FORBIDDEN`) and audited. Public apps reach security only through the Shadow Runtime gate (§11) and the SDK — never directly. |

A denied call is answered, not dropped: every denial carries
`error` + `error_code` + an audit record (§8). The service never
answers a security question by staying silent.

## 4. Methods — `maze.security.v1`

All methods are request/response over one IPC message each. Common
response envelope (v0.1 draft):

```json
{ "ok": true, ...method fields... }
{ "ok": false, "error": "<human-readable, US English>",
  "error_code": "<ONE_OF_BELOW>", "audit_id": "<string, when audited>" }
```

Error codes (v0.1 draft, exhaustive for v1): `INVALID_REQUEST`,
`FORBIDDEN`, `DENIED` (kernel refused the grant), `NOT_FOUND`,
`SEALED` (`/secure` sealed — §9), `ROUTE_UNAVAILABLE` (kernel route
unreachable — §9), `LOCKED_OUT` (too many wrong attempts — §6.4),
`PENDING_DELAY` (change requested, 1 h delay running — §6.2),
`EXPIRED` (grant/token/pending request expired),
`QUARANTINED` (app is in quarantine — §6.3),
`INTERNAL` (service-side failure; never leaks internals).

### 4.1 `request_grant` — ask the kernel for an elevation grant

The entry point of every sensitive action. The caller (a privileged
app or service) asks; the service forwards to the kernel route; the
kernel decides. The service never grants by itself.

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `action_type` | string | yes | What the grant is for. Values (v0.1 draft, closed set): `change_auth_level`, `toggle_unknown_apps`, `manage_trusted_place`, `change_master_password`, `manage_biometrics`, `install_unsigned_app`, `unlock_secure_dev`, `sign_in_mms`, `use_passkey`, `manage_passkey`, `store_purchase`, `open_passwords`, `open_vault`, `open_wallet_payment`, `factory_reset`, `recovery_security_change`. **Added in C4 (2026-12-06, C3 note): the HAL actions** `hal_biometrics`, `hal_nfc_payment`, `hal_nfc_identity`, `hal_se_key`, `hal_se_sign` — the route actions of the C3 HAL hooks (`platform/hal/include/maze_hal_security.h`); the full C5 `request_grant` issues tokens for them, and the C4 gate service validates them in the same closed set (`maze_security_valid_action`). |
| `action_detail` | object | no | Action-specific detail (e.g. `{"target_level": "disabled"}` for `change_auth_level`; `{"app_id": "..."}` for `install_unsigned_app`). Never contains a password, PIN, or biometric template. |
| `auth_method` | string | yes | How the user authenticated for this request: `master_password`, `biometric`, `passkey`. The service collects the proof via the Controle Administrativo window (`docs/MAZE_SECURITY_UI.md` §3); the proof itself is verified by the kernel route, not by this service. |
| `place_context` | string | no | `inside_trusted_place` \| `outside_trusted_place` \| `unknown`. Supplied by the caller; the kernel re-checks it against its own trusted-place state — a caller claim never overrides the kernel. |

Response (`ok: true`):

| Field | Type | Meaning |
|---|---|---|
| `grant_token` | string (opaque) | Elevation token issued by the kernel. Opaque to every caller; the service stores only its id, never its secret. |
| `token_id` | string | Id for audit correlation. |
| `expires_in_s` | integer | Token lifetime in seconds. **60** (prototype value from `docs/PRIVACY_SECURITY.md`: elevation tokens expire after 60 s, reused per action type — carried into this contract as the v0.1 value; confirm at the Floor 4 gate, see §13 OQ-5). |
| `reusable_for_action_type` | boolean | `true`: the token may be reused within its lifetime for the same `action_type` only (prototype behavior). It is never reusable across action types, callers, or uids. |
| `requires_delay` | boolean | `true` when the change is outside a trusted place and the 1 h delay applies (§6.2). When `true`, no grant is issued yet — see `request_sensitive_change`. |
| `delay_request_id` | string | Present when `requires_delay` is `true`. Identifies the pending delayed request. |

Response (`ok: false`, `error_code: DENIED`): the kernel refused.
Fields: `reason` (short code, e.g. `auth_level_disabled_blocked`,
`place_not_trusted`, `biometric_not_enrolled`, `first_unlock_required`),
`retry_after_s` (present when a lockout applies).

Rules:

- **First unlock after boot:** after power-on or restart, fingerprint
  and face are disabled until the first successful unlock with the
  alphanumeric password (`docs/PASSKEYS.md` §6,
  `docs/RECONSTRUCAO.md`). A `request_grant` with
  `auth_method: biometric` before that first unlock is `DENIED`
  (`first_unlock_required`).
- **No grant is cached across a service restart** (§9). A grant lives
  in the kernel; if the service restarts, outstanding tokens are
  re-validated against the kernel before use — a token the kernel no
  longer knows is `EXPIRED`.
- **The service never sees the master password.** The Controle
  Administrativo window collects it into the kernel route (secure
  keyboard, neutral palette for passwords — `docs/PRIVACY_SECURITY.md`).
  The service passes through only the fact that collection happened
  and the kernel's verdict.

### 4.2 `check_grant` — validate a grant token before acting

Called by a service or privileged app that holds a `grant_token`
before performing the sensitive action the token covers. The service
asks the kernel; the kernel answers.

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `grant_token` | string | yes | Opaque token from `request_grant`. |
| `action_type` | string | yes | Must match the action the token was issued for. Mismatch = `DENIED`. |
| `action_detail` | object | no | Must match the detail the token was issued for (e.g. same `target_level`). |

Response (`ok: true`): `{ "valid": true, "action_type", "token_id",
"expires_in_s" }` (remaining seconds).

Response (`ok: false`): `error_code` `DENIED` (token unknown,
mismatched, or revoked) or `EXPIRED` (lifetime elapsed). Either way
the caller must not perform the action, and must re-request via
`request_grant`. A failed `check_grant` is audited.

### 4.3 `set_auth_level` — change the authentication level

Changes one of the 3 levels (`docs/PRIVACY_SECURITY.md`):
`access_control` (always require permission for any sensitive
setting), `standard` (default — only payments/purchases, passwords,
biometrics, development), `disabled` (no control window).

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `grant_token` | string | yes | Token from `request_grant` for `action_type: change_auth_level`, already validated by `check_grant`. |
| `target_level` | string | yes | `access_control` \| `standard` \| `disabled`. |
| `delay_request_id` | string | no | Required when the change went through the 1 h delay (§6.2): the id of the expired-and-confirmed pending request. |

Response (`ok: true`): `{ "level": "<new level>",
"effective_from": "<ISO 8601 UTC>" }`.

Rules (from `docs/PRIVACY_SECURITY.md`, not invented here):

- Changing level requires the Controle Administrativo window with the
  master password.
- Choosing `disabled`: a warning screen with a 10 s cooldown (confirm
  button locked with a visible countdown + risk text) precedes it.
  The service records the warning as shown before accepting the
  change; the UI contract is in `docs/MAZE_SECURITY_UI.md` §2.2.
- Once `disabled` is active, the other two levels are **BLOCKED** —
  only a factory reset (in Settings › Security, two-tap confirmation)
  re-enables them. The reset restores level `standard`, unknown apps
  OFF, and clears places, pending requests, and quarantine
  (`docs/PRIVACY_SECURITY.md`). `set_auth_level` from `disabled` to
  anything else without a factory reset is `DENIED`
  (`auth_level_disabled_blocked`). See §13 OQ-3 for the Recovery
  central question.
- The level itself is kernel state: the service stores the requested
  change and the audit record; the kernel enforces the level.

### 4.4 `set_trusted_place` — manage the trusted-places list

Trusted places are kernel-level (`docs/PRIVACY_SECURITY.md`):
outside a trusted place, any sensitive change enters a 1 h delay.
The list itself is managed here; the timing is enforced by the kernel.

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `grant_token` | string | yes | Token for `action_type: manage_trusted_place`. |
| `op` | string | yes | `add` \| `remove` \| `rename` \| `list`. |
| `place` | object | for add/remove/rename | `{ "place_id": "<string, service-assigned>", "name": "<user label>", "kind": "home" \| "work" \| "other" }`. The source doc records name + kind only (add home/work/other with a name; current place picked in a selector). **How "inside a place" is determined (GPS, Wi-Fi, cell) is NOT specified in any source doc — OPEN, §13 OQ-4.** This contract does not invent a geofence mechanism. |
| `delay_request_id` | string | no | As in §4.3, when the change went through the 1 h delay. |

Response (`ok: true`): for `list`, `{ "places": [ ... ], "current_place_id": "<string|null>" }` (`current_place_id: null` = outside
any trusted place — the source docs' `currentPlace: none` state).
For mutations, `{ "places": [ ... ] }` (the list after the change).

Rules:

- Adding/removing a place is itself a sensitive change: it requires a
  grant, and outside a trusted place it enters the 1 h delay.
- The kernel holds the timing (§6.2). The service holds the list and
  the UX state (pending requests, countdown display data).

### 4.5 `request_sensitive_change` — the two-phase sensitive change

The general entry point for a sensitive change that may need the
1 h delay (`docs/PRIVACY_SECURITY.md`: sensitive changes pass through
`requestSensitiveChange` — elevation + phase 2 — and
`applySensitiveChange` — trusted-place delay). This method is the
service-side shape of that flow.

Phase 1 — request:

Request: `{ "grant_token", "change_type": "<string, same closed set
as action_type in §4.1>", "change_detail": <object>, "place_context" }`.

Response, inside a trusted place (`ok: true`):
`{ "status": "granted", "grant_token": "<same or refreshed token>" }`
— the caller proceeds to apply the change immediately (still gated
by `check_grant` at apply time).

Response, outside a trusted place (`ok: true`):
`{ "status": "pending_delay", "delay_request_id": "<string>",
"delay_seconds": 3600, "apply_not_before": "<ISO 8601 UTC>",
"cancelable": true }` — the change is requested, pending, with a
1 h countdown. It is **not** applied yet.

Phase 2 — apply / cancel (same method, `op` field):

| `op` | Request fields | Effect |
|---|---|---|
| `apply` | `delay_request_id` | Applies the pending change **only after** the 1 h delay has fully elapsed. The kernel enforces the timing; an early `apply` is `DENIED` (`PENDING_DELAY` with `remaining_s`). The service re-validates the grant via `check_grant` first. |
| `cancel` | `delay_request_id` | Cancels the pending change at any time before it is applied. Always allowed, no grant needed beyond the original requester identity (same uid as the requester). Audited. |
| `status` | `delay_request_id` | Returns `{ "status": "pending_delay" \| "applied" \| "cancelled" \| "expired", "remaining_s": <int>, "apply_not_before": "<ISO 8601 UTC>" }`. |

Rules:

- The pending request lives in the **kernel's** timing state (the
  kernel holds the timing) and is mirrored by the service for the
  pending screen (`docs/MAZE_SECURITY_UI.md` §2.5). If the service
  restarts, pending requests survive (kernel state); the service
  re-reads them at startup.
- A pending request expires if not applied within a bounded window
  after the delay elapses. **Window length: OPEN — §13 OQ-6.**
  This contract does not invent one.
- Sensitive changes covered (from `docs/PRIVACY_SECURITY.md`):
  accounts, passwords, biometrics, development, installing
  unrecognized apps, changing level, unknown apps. The closed
  `action_type` set in §4.1 is the wire form of that list.

### 4.6 `quarantine_status` — the 7-day quarantine lifecycle

An app installed from outside the Maze Store (unsigned `.mzp`)
lives in quarantine (`docs/PRIVACY_SECURITY.md`,
`docs/RECONSTRUCAO.md`): 7 days with countdown, data in `/sandbox`,
**zero privileges** (no data access, no writing outside `/sandbox`,
no changing sensitive options, no modifying the system). On expiry
the app and its `/sandbox` data are **DESTROYED, with no exception
and no alternative inside the system**. There is **no system
signing**: no option anywhere ("Maze signs the app", "sign by the
system") exists. The only way out of quarantine is an NSC Studios
code signature, granted only after source-code approval (Lucas's
work, with his own tools — the interface only informs the path, it
creates no fake approval flow).

Request: `{ "app_id": "<string>" }` (omit `app_id` to list all
quarantined apps — privileged callers only).

Response (`ok: true`, per app):

| Field | Type | Meaning |
|---|---|---|
| `app_id` | string | App id. |
| `status` | string | `quarantined` \| `expired_destroyed` \| `not_quarantined`. |
| `installed_at` | string (ISO 8601 UTC) | Install time. |
| `expires_at` | string (ISO 8601 UTC) | `installed_at` + 7 days. No extension, no renewal. |
| `remaining_s` | integer | Seconds left. `0` when expired. |
| `sandbox_path` | string | `/sandbox/<app_id>` — the only writable area. |
| `privileges` | array | Always `[]` while quarantined. |
| `removal` | object | `{ "removable_now": true }` — the user may remove it at any time ("Remove now"). |

Rules:

- The countdown is kernel/service state, not UI state: the service
  computes `remaining_s` from `installed_at`; the UI only displays it.
- Destruction on expiry is enforced by the service + installer, not
  by the app and not by the user tapping anything. The destruction is
  audited, and the UI shows the yellow toast from the source doc
  ("App em quarentena expirado — app e dados do /sandbox destruídos"
  — US English string in `docs/MAZE_SECURITY_UI.md` §2.6).
- Installing an unsigned `.mzp` requires unknown apps ON + the
  Controle Administrativo window; the installer shows the quarantine
  (7 days, `/sandbox`, zero privileges) before confirming
  (`docs/PRIVACY_SECURITY.md`). With unknown apps OFF, installing an
  unsigned `.mzp` is refused with an error toast.
- `quarantine_status` is readable by the Maze Store, Settings ›
  Security, Packages, and the installer. It is never writable by an
  app: there is no method to extend, renew, or lift a quarantine.

### 4.7 `audit_query` — read the audit chain

The audit log is append-only with chained hashes in `/secure`
(`docs/RECONSTRUCAO.md` C2; `docs/FIRMWARE.md` §9). Every security
decision is audited. This method is the read path for the UI audit
view (`docs/MAZE_SECURITY_UI.md` §2.1) and for the Recovery central.

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `filter` | object | no | `{ "since": "<ISO 8601 UTC>", "until": "<ISO 8601 UTC>", "actor_uid": <int>, "action_type": "<string>", "outcome": "granted" \| "denied" \| "applied" \| "cancelled" \| "expired" }`. All optional; empty filter = most recent first. |
| `limit` | integer | no | Max records returned. Default 50, max 200 (v0.1 draft). |
| `cursor` | string | no | Opaque pagination cursor from a previous response. |

Response (`ok: true`): `{ "records": [ { "audit_id", "ts",
"actor_uid", "actor_pid", "action_type", "action_detail",
"outcome", "reason", "chain_hash" } ], "next_cursor": "<string|null>" }`.

Rules:

- **Read scope:** a privileged app reads only records relevant to
  its own surface unless it is Settings, Maze Security, or Recovery
  (uid 0 / system), which read the full chain. A public app reads
  nothing (`FORBIDDEN`).
- **Append-only, hash-chained.** Records are never edited or deleted
  through this service. Rotation/deletion is by the user through the
  documented log controls (`docs/PRIVACY_SECURITY.md` §3: logs stay
  on-device, with rotation and deletion by the user) — and a deletion
  itself is audited before it happens.
- **Two audit logs — see §13 OQ-2.** Phase 2 recorded permission
  decisions in `/data/permissions/audit.log` (`docs/PRIVACY_SECURITY.md`,
  "Implementado na Fase 2"); the Maze Security chain lives in
  `/secure/audit.log`. This contract defines the `/secure` chain as
  the canonical security audit; whether the Phase 2 log is merged
  into it or kept as the Permission Manager's own log is OPEN.

### 4.8 `integrity_status` — boot chain and seal state

Reports the real state of the chain of trust, for the security screen
(`docs/PRIVACY_SECURITY.md` §6: the security screen shows the REAL
state — e.g. "Bootloader: Unlocked · Maze chain: verified" — never a
"Locked" that does not exist).

Request: `{}` (no fields).

Response (`ok: true`):

| Field | Type | Meaning |
|---|---|---|
| `bootloader` | string | `unlocked` (the real state — the manufacturer bootloader stays UNLOCKED; re-locking with a custom OS is not possible except on Pixel with its own AVB key). Never reports `locked` unless it is true. |
| `maze_chain` | string | `verified` \| `broken` \| `unknown`. |
| `system_verified` | boolean | `/system` (+ `/vendor`) integrity check result (dm-verity where present, IMA/EVM measurement). |
| `secure_sealed` | boolean | `true` when `/secure` is sealed (chain broken or tamper detected — §9). |
| `secure_state` | string | `open` \| `sealed`. |
| `last_verified_at` | string (ISO 8601 UTC) | Last verification time. |
| `violations` | array | Recent integrity violations (each: `{ "ts", "what", "audit_id" }`). Empty = none recorded. |

Rules: this method never triggers a verification itself; it reports
the last verification the module performed. A "Verify again" action
in the UI is a Recovery-central operation, not this method
(`docs/PRIVACY_SECURITY.md`, Recovery central).

## 5. Grant and token model (summary)

- The grant lives in the **kernel**. The service asks, the kernel
  issues, the kernel validates, the kernel revokes.
- Token lifetime: **60 s** (prototype value, §4.1; confirm at gate).
  Reusable within its lifetime for the **same action type only**.
- A token is bound to one uid + one pid + one action type (+ detail).
  Any mismatch = `DENIED`.
- No grant survives a service restart unvalidated (§9).
- Every grant request, validation, use, denial, and expiry is audited
  (§4.7).

## 6. Policy model

### 6.1 The 3 auth levels

Source: `docs/PRIVACY_SECURITY.md` ("Ajustes › Segurança — níveis de
autenticação"). Wire values: `access_control`, `standard`, `disabled`.

| Level | Behavior | Default |
|---|---|---|
| `access_control` | Always require permission for any sensitive setting. | No |
| `standard` | Only for payments/purchases, passwords, biometrics, development. | **Yes — system default.** |
| `disabled` | No control window. | No |

Changing level requires the Controle Administrativo window with the
master password (§4.3). Choosing `disabled` adds the 10 s cooldown
warning screen. Once `disabled` is active, the other two levels are
BLOCKED — only factory reset re-enables them (see §4.3 and §13 OQ-3).

### 6.2 Trusted places + 1 h delay

Source: `docs/PRIVACY_SECURITY.md` ("Locais confiáveis (nível de
kernel)").

| Piece | Who holds it |
|---|---|
| The places list (name, kind) | **The service** (stored under `/secure`, served by `set_trusted_place`). |
| The UX state (pending request, countdown display data) | **The service** (mirrors kernel state for the pending screen). |
| The timing (1 h = 3600 s, when it started, when it may be applied) | **The kernel.** The service never decides that the hour has passed; it asks. |
| The enforcement (apply only after the hour, cancel anytime before) | **The kernel** (via `request_sensitive_change`, §4.5). |

Rules:

- Inside a trusted place: no delay — only the Controle Administrativo
  window per the level.
- Outside any trusted place: any sensitive change (accounts, passwords,
  biometrics, development, installing unrecognized apps, changing
  level, unknown apps) is requested, stays pending with a 1 h
  countdown, and is applied only after confirmation when the time
  expires (the confirm button only enables when the time expires;
  cancelable before that).
- The delay is per change, not per session: each sensitive change gets
  its own pending request and its own countdown.

### 6.3 The 7-day quarantine lifecycle

Source: `docs/PRIVACY_SECURITY.md` ("Maze Store — selo NSC Studios e
quarentena"), `docs/RECONSTRUCAO.md` (C5).

```
install (unsigned .mzp, unknown apps ON + Controle Administrativo)
  → quarantined (7 days, /sandbox, zero privileges, countdown)
  → expired → DESTROYED (app + /sandbox data, audited, toast)
  → (no other exit: no renewal, no system signing, no exception)
```

The only way for a package to become a normal app is an NSC Studios
code signature, granted only after source-code approval. That approval
is Lucas's work with his own tools; no service method, UI flow, or
installer option performs or fakes it.

### 6.4 Lockouts and cooldowns (carried from the sources, not invented)

| Rule | Value | Source |
|---|---|---|
| Wrong attempts (biometric or password) → block | 3 wrong → 15 s block, with countdown | `docs/PASSKEYS.md` §6; lock screen rule; `docs/PRIVACY_SECURITY.md` (Controle Administrativo: 3 errors block for 15 s) |
| Developer `/secure` unlock session expiry | 900 s default, configurable, revocable | `docs/PRIVACY_SECURITY.md` (Fase 3 adendo) |
| Master-password setup warning cooldown | 5 s | `docs/PRIVACY_SECURITY.md`; `docs/PASSKEYS.md` §9 |
| `disabled` level warning cooldown | 10 s (confirm button locked, visible countdown) | `docs/PRIVACY_SECURITY.md` |
| Elevation token lifetime | 60 s, reusable per action type | `docs/PRIVACY_SECURITY.md` (prototype `__mazeSecRoute`) — confirm at gate, §13 OQ-5 |
| Trusted-place delay | 1 h (3600 s) | `docs/PRIVACY_SECURITY.md` |

The service enforces lockouts by asking the kernel route; the kernel
holds the attempt count and the block timer. The service never resets
a lockout on its own.

### 6.5 Master password — the root of the route

Source: `docs/PRIVACY_SECURITY.md` (Fase 3 adendo),
`docs/RECONSTRUCAO.md` (C2), `docs/PASSKEYS.md` (§9).

- The master password is **never stored** — only its PBKDF2 hash
  (4096 iterations, 16-byte salt) in `/secure/master.hash`.
- Secrets live encrypted in `/secure/<name>.enc` (AES-256-CTR +
  HMAC-SHA256, key = PBKDF2 of the master password); the HMAC is
  checked before decrypting.
- **Nothing bypasses the master password** — not PIN, not fingerprint,
  not face, not recovery, not "forgot password", not reset.
  Losing the master password loses the Vault, the passkeys, and the
  account's encrypted data. There is no recovery code, no support
  reset, no backdoor.
- Biometrics never change anything in Biometrics without the master
  password. Enrolling, removing, or changing a biometric requires it.
- The developer (Lucas) is the ONLY exception to `/secure` access,
  and it is explicit: (a) explicit unlock by the developer, (b) the
  master password, (c) every access audited. No app, service, or
  remote party can trigger that unlock; it is off by default and
  revocable. The unlock session expires (900 s default) and is
  revocable (`maze-secure lock`).

## 7. Data — what lives where

### 7.1 `/secure` (0700, root-only, tmpfs 16M, mounted only by init)

Source: `docs/PARTITIONS.md`, `docs/PRIVACY_SECURITY.md` (Fase 3
adendo). No Permission Manager permission grants access to `/secure`
— not `vault`, not `storage_shared`, not any other. The sandbox covers
`/secure` with an empty directory, and the DAC (0700 root) denies even
if the app removes the cover. Any access attempt is audited.

| Path | Mode | Contents |
|---|---|---|
| `/secure/master.hash` | 0600 | PBKDF2 hash of the master password (4096 iterations, 16-byte salt). The password itself is never stored. |
| `/secure/vault.key.enc` | 0600 | Vault master key, encrypted with the master password. |
| `/secure/<name>.enc` | 0600 | Encrypted secrets (AES-256-CTR + HMAC-SHA256). |
| `/secure/biometrics/` | 0700 | Biometric templates (biometrics service, root). |
| `/secure/certs/` | 0700 | Certificates and signing keys. |
| `/secure/audit.log` | 0600 | Audit of every `/secure` access + the hash-chained security audit (§4.7). |
| `/secure/.dev-unlock` | 0600 | Developer unlock session (expiry). |
| `/secure/passkeys/` | 0700 | **NEW in this contract (v0.1 draft):** passkey private keys, one encrypted blob per credential (see §10). Wrapping keys derive from the master password and never leave `/secure`. |
| `/secure/trusted_places` | 0600 | **NEW in this contract (v0.1 draft):** trusted-places list (name, kind, place id). Kernel timing state for pending delays lives in the kernel, not in this file. |
| `/secure/quarantine` | 0600 | **NEW in this contract (v0.1 draft):** quarantine registry (`app_id`, `installed_at`, `expires_at`, `sandbox_path`). The countdown is computed from `installed_at`; no mutable "days left" is stored. |

### 7.2 `/data` (what the service does NOT keep in `/secure`)

| Path | Contents | Rule |
|---|---|---|
| `/data/permissions/audit.log` | Permission Manager decisions (Phase 2, `maze.permission.v1`) | Kept as the Permission Manager's log. Relationship to the `/secure` chain: OPEN, §13 OQ-2. |
| `/data/logs/` (0700) | Service operational logs (non-sensitive) | No secrets, no passwords, no keys, no tokens. |
| `/data/apps/<id>/`, `/user/apps/<id>/` | App homes | The service never reads them. |

### 7.3 What never leaves `/secure`

Private passkey keys, the master password (never stored at all),
wrapping keys, biometric templates, the Vault master key. A private
key is created, used, and deleted inside `/secure` — never written to
`/data`, `/user`, a backup, or the network in plaintext
(`docs/PASSKEYS.md` §4).

## 8. Process model — `maze-securityd`

- **Runs as root (uid 0).** Started by maze-init (PID 1) at boot, like
  the other C2 daemons it supervises. Binary in read-only `/system`
  (`/system/security/maze-securityd`), verified at boot as part of the
  Maze chain (kernel/initramfs/system signatures, Ed25519).
  **CONFLICT — see §13 OQ-1:** `docs/RECONSTRUCAO.md` C5 states no
  service runs as root after boot except init. This contract specifies
  root because the service must read `/secure` (0700 root-only) and
  speak to the kernel route — but the conflict is recorded, not
  resolved. The Floor 4 implementation must either confirm root with
  Lucas's approval or define a dedicated uid + capability set that
  still satisfies the `/secure` DAC. Do not silently pick one.
- **Supervised by init with limited restarts** (same model as
  `platform/init/maze_init.c`: limited restarts, every termination
  logged). A crash is contained: it never takes the boot down.
- **No grant is cached across a restart.** On restart the service
  re-validates every outstanding token and pending request against
  the kernel before serving any method that depends on them. A token
  the kernel no longer knows is `EXPIRED`.
- **Self-defense** (`docs/FIRMWARE.md` §9): debug/ptrace/modified
  binary → deny, wipe keys from memory, audit. On tamper detection
  the service seals `/secure` (§9) rather than serving stale state.
- **The service never trusts an app's claim.** Identity is always
  `SO_PEERCRED`. Permissions are checked per call, not per session.

## 9. Failure modes — fail closed, always

| Failure | Behavior |
|---|---|
| Kernel route unavailable | **Fail closed.** Every grant request is `DENIED` (`ROUTE_UNAVAILABLE`) + audited. No cached grant, no fallback grant, no "allow while the kernel is down". The UI shows the route-unavailable state (`docs/MAZE_SECURITY_UI.md` §2.7). |
| `/secure` sealed (tamper detected / chain broken) | **Deny everything sensitive + audit.** All grant, passkey, vault, and payment operations return `SEALED`. Data does not open. The seal is recorded in the audit chain. Unsealing requires the verified chain (Recovery), never a service call. |
| Service crash | init restarts it with limits (§8). No grant is cached across the restart. In-flight `request_grant` calls fail with `INTERNAL` + audit; callers retry from `request_grant`. |
| `/secure` full or unwritable | Fail closed for writes (no grant that needs a new audit record is issued without its audit record). Reads of existing state continue. |
| Clock skew / missing time source | Token and delay expiry are computed from the kernel's monotonic time, not wall time, wherever the kernel route provides it. Wall-clock fields in responses are informational only. (v0.1 draft — confirm with the kernel-route owner at the Floor 4 gate.) |
| Caller dies mid-flow | Its tokens die with it: tokens are bound to uid+pid; a dead pid's token is invalid on next `check_grant`. Pending 1 h requests survive (they belong to the user, not the process) and are visible in the pending screen. |
| Audit chain write fails | The operation the audit belongs to is refused. An unaudited grant is not a grant. |

## 10. Passkey authenticator placement

Source: `docs/PASSKEYS.md` (§3, §4, §11). The authenticator lives in
**this module** (`/system/security/`, Floor 4 step 4.5) — not in an
app, not in MMS, not in the browser.

| Piece | Where | Contract |
|---|---|---|
| Key generation + signing + attestation | Authenticator in this module, inside `/secure` | Private key generated, used, and deleted inside `/secure`. The public key + credential ID go to the relying party. Attestation statement signed with the NSC attestation key (software-level attestation — honest limit: no hardware root of trust, no hardware attestation; relying parties that require hardware attestation decide by their own policy). |
| Credential storage (private keys) | `/secure/passkeys/` (§7.1) | One encrypted blob per credential; wrapping keys derive from the master password, never leave `/secure`. |
| Credential metadata (RP name, username, credential ID, creation/last-use dates, algorithm) | Passwords app (`studio.nsc.maze.passwords`, privileged C6 interface) | Metadata is not secret; the private key is. Deleting a passkey in the Passwords app destroys the private key in `/secure` (secure deletion — overwritten before unlinking). |
| Passkey use (assertion) | Through the route: `request_grant` (`action_type: use_passkey`) → user authorizes **this one signing operation** with a biometric or the master password → authenticator signs the challenge in `/secure` → signature returned. The app sees only success or failure. | No passkey is used without the user's authorization for that operation; no credential is created or used while the device is locked. |
| Passkey sync | MMS feature (`maze.account.v1`, Floor 4 step 4.7) | Opt-in, per user, never on by default; E2E encrypted; sync key derives from the master password; server stores opaque blobs, never sees a private key. **The MMS service asks; the kernel decides.** Syncing to a new device requires the master password on the new device. Per-credential choice: device-only passkeys never leave the device. See `docs/MAZE_MOBILE_SERVICES.md` §4. |

### Algorithms

- **Ed25519 (EdDSA) — NOW.** Maze's own signature algorithm, the
  same one that signs `.mzp`/`.mza` packages (Floor 1 step 1.3,
  libsodium). Preferred where the relying party allows it.
- **ES256 (P-256) — PENDING.** The baseline algorithm; every relying
  party supports it (`docs/PASSKEYS.md` §2). **OPEN — §13 OQ-7:**
  ES256 needs a P-256 provider decision (which library supplies
  P-256: libsodium does not provide P-256 ECDSA; the provider is
  undecided). **This contract does not decide the provider.** Until
  Lucas / the implementation agents decide it, the authenticator
  creates Ed25519 credentials where the relying party allows them
  and **refuses ES256-only creation with a clear error**
  (`UNSUPPORTED_ALGORITHM`, audited) rather than silently falling
  back to an unapproved implementation. The Floor 4 gate must not
  pass ES256 support until the provider is decided and its license
  is cleared (`docs/LICENSES.md` rules).

## 11. The C4 gate protocol — what the Shadow Runtime asks

This section is the contract the Shadow Runtime (Floor 3, step 3.4+)
implements against. It is **v0.1 draft**: the method names and fields
below are new protocol design for this contract, not quoted from any
source doc.

**The rule:** the runtime never talks to the kernel directly. It asks
this service (`maze.security.v1`); the service asks the kernel route;
the kernel decides. The runtime is the gatekeeper
(`docs/RECONSTRUCAO.md` C4): before any sensitive operation, it
consults the route. The app never talks to Maze Security directly —
only via IPC with the service, and the grant comes from the kernel.

Transport: same as §2 (Unix socket `/tmp/maze-ipc/maze.security.v1.sock`,
`SO_PEERCRED` identity). The runtime calls as a privileged system
service (system uid); its calls are audited like any other.

### 11.1 `check_launch` — may this app launch?

Called by the runtime before `fork` + `exec` of an app binary
(`docs/SHADOW_RUNTIME.md` §5 lifecycle: install → verify → launch).

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `app_id` | string | yes | App id from the registry. |
| `app_uid` | integer | yes | The uid the app will run as (system 1101–1199 / user 1201–1299). |
| `signature_state` | string | yes | `nsc_signed` \| `unsigned_quarantined` \| `unsigned_blocked`. Determined by the loader's verification (§1.3/§1.4 of the runtime spec), reported here — the service re-checks it against the quarantine registry (§4.6), it does not trust the report alone. |
| `launch_reason` | string | yes | `user` \| `service` \| `system`. |

Response (`ok: true`):

| Field | Type | Meaning |
|---|---|---|
| `allowed` | boolean | Whether the launch may proceed. |
| `quarantine` | object | Present when unsigned: `{ "status": "quarantined", "expires_at": "<ISO 8601 UTC>", "remaining_s": <int> }`. |
| `restrictions` | array | Restrictions to apply to the sandbox for this launch (v0.1 draft values: `no_sensitive_options`, `sandbox_only_fs`, `no_system_modify`). For a quarantined app this is the full set; for a signed app it is `[]`. |

Response (`ok: false`, `error_code: DENIED`): the launch must not
happen. Reasons: `unsigned_blocked` (unknown apps OFF and the package
is unsigned), `quarantine_expired` (the 7 days elapsed — the app must
be destroyed, not launched), `SEALED`, `ROUTE_UNAVAILABLE`.

**What a DENY means for the runtime:** refuse cleanly — do not
`fork`/`exec`, do not crash the app (there is no app process yet),
record the refusal in the runtime audit log, report it to crashd only
if it is a security event (a launch denial of a tampered package is;
a user launching a quarantined-but-expired app is a normal refusal,
not a crash), and surface the reason to the launcher so the UI can
show the right message (e.g. the quarantine-expired toast). The
runtime never retries a DENY on its own, never launches "just this
once", and never falls back to a less-restricted sandbox.

### 11.2 `check_permission` — may this app use this permission now?

Called by the runtime before a sensitive access the app requested
(runtime permissions, `docs/SHADOW_RUNTIME.md` §7: the runtime asks
the Permission Manager before each sensitive access; denied by
default). This method is the security-route half of that check: it
answers whether the **route** (auth level, trusted place, quarantine,
seal) permits the access at this moment. The Permission Manager
(`maze.permission.v1`) remains the owner of the per-app grant itself;
the two checks compose: **both must allow, either may deny.**

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `app_id` | string | yes | Requesting app. |
| `app_uid` | integer | yes | `SO_PEERCRED` uid of the app process (the runtime reports it; the service verifies it against the peer credentials of the runtime's own connection — the app's uid is never taken from an app-supplied string). |
| `permission` | string | yes | One of the Maze v1 permissions (`docs/PRIVACY_SECURITY.md` §1): `camera`, `microphone`, `location_precise`, `location_approx`, `contacts`, `sms`, `phone`, `storage_shared`, `network`, `sensors`, `notifications`, `vault`. |
| `operation` | string | no | Operation detail, e.g. `read` / `write` for `storage_shared`. |

Response (`ok: true`): `{ "allowed": true }` or `{ "allowed": false,
"reason": "<code>", "retry_after_s": <int, when a lockout applies> }`.

Reasons (v0.1 draft): `permission_not_granted` (defers to the
Permission Manager — the route itself does not object),
`quarantined` (the app is in quarantine: zero privileges),
`auth_level_requires_confirmation` (the level requires a Controle
Administrativo confirmation first — the runtime must route the user
through `request_grant`, not grant silently),
`outside_trusted_place_delay` (a delay is running for this change),
`sealed`, `route_unavailable`.

**What a DENY means for the runtime:** refuse the access cleanly —
return the denial to the app through the SDK/IPC error path, never
crash the app, never kill the app process for a permission denial,
never grant a degraded substitute (e.g. `location_approx` when
`location_precise` was denied, unless the app itself requested the
fallback). Log the denial in the runtime audit log. A denial is not a
crash and is not reported to crashd as one.

### 11.3 `audit_event` — report a security-relevant runtime event

Called by the runtime to record events the service must audit (the
runtime's own audit log is local; this is the security chain).

Request:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `event_type` | string | yes | v0.1 draft values: `launch_denied`, `launch_allowed`, `permission_denied`, `sandbox_violation`, `app_killed_security`, `tampered_package`, `quarantine_expired_destroyed`, `ipc_denied`. |
| `app_id` | string | no | When the event concerns an app. |
| `detail` | object | no | Event detail. Never contains secrets, keys, passwords, or file contents. |

Response (`ok: true`): `{ "audit_id": "<string>" }`.

Rules: `audit_event` never blocks the runtime — if the service is
unreachable, the runtime writes the event to its own audit log
(`/data/logs/runtime-audit.log`, `docs/SHADOW_RUNTIME.md` §8) and
retries delivery on the next successful call. The service-side record
is the canonical one when both exist; duplicates are de-duplicated by
`audit_id` on read.

### 11.4 What the runtime never does

- Never talks to the kernel route directly (no syscall, no device
  node, no procfs write that decides a grant).
- Never reads `/secure`, `/system/security/` internals, or the audit
  chain directly.
- Never caches a grant decision: every sensitive operation re-asks
  (`check_permission` per access, `check_launch` per launch). A
  decision from a previous launch is not valid for the next one.
- Never decides based on anything the app claims — identity is always
  `SO_PEERCRED`, and the permission grant is the Permission Manager's,
  not the app's manifest claim.

### 11.5 Implementation notes — C4 (2026-12-06)

**Status: IMPLEMENTED (C4).** The §11 protocol is implemented by
the minimal C5 gate service `maze-securityd`
(`platform/security/maze_securityd.{h,c}`, binary
`/system/security/maze-securityd`, started by maze-init) and the
runtime gate client (`platform/runtime/maze_runtime_gate.{h,c}`,
linked into `maze-runtimed`; `permcheck` method on
`maze.runtime.v1`, `maze-runtime-ctl permcheck`). This is the C5
**gate half, not the full C5 service**: `check_launch`,
`check_permission`, `audit_event` and read-only
`quarantine_status` exist; `request_grant`, `check_grant`,
`set_auth_level`, `set_trusted_place`, `request_sensitive_change`,
`audit_query`, `integrity_status` and the passkey authenticator do
not — a caller asking for one gets `INVALID_REQUEST` ("method not
implemented in the C4 gate surface"), never a silent grant.

Deviations from the v0.1 draft, decided at the C4 implementation
gate (the draft invited revision here):

1. **Quarantine source of truth is the C2 sweeper's registry** —
   `/sandbox/<app-id>/quarantine.meta` (`installed=<epoch>`) — not
   a second `/secure/quarantine` file (§7.1). One registry, no
   divergence; a meta that exists but proves no age denies the
   launch (fail closed, like the sweeper). Expiry is
   `installed + 604800 s`; on expiry the service reports
   `expired_destroyed` and refuses the launch, and destruction
   itself stays the sweeper's job on its next run.
2. **`check_launch` deny shape is `ok: false` + `error_code:
   DENIED` + `reason`** (§11.1 as written); **`check_permission`
   deny shape is `ok: true` + `allowed: false` + `reason`**
   (§11.2 as written). The two methods differ by design in the
   draft and the implementation keeps the difference.
3. **Auth-level mapping for `check_permission` (v0.1):** route
   level 2 (`access_control`) denies every permission with
   `auth_level_requires_confirmation`; level 1 (`standard`) denies
   only `vault` (passwords) that way; level 0 (`disabled`) never
   objects at the route half. `permission_not_granted` is not
   emitted as a route denial — the route returns `allowed: true`
   and the Permission Manager owns the per-app grant.
4. **`outside_trusted_place_delay` is NOT emitted by
   `check_permission` in C4.** The kernel's pending state is per
   sensitive *change*, not per permission, and the service will not
   invent a per-app mapping. The reason belongs to
   `request_sensitive_change` (full C5).
5. **Attempt counting lives in the gate service** (Floor 4 step
   4.5 follow-up): consecutive *policy* denials are counted per
   `app_id`; 3 within 60 s lock that `app_id` out for 15 s
   (`LOCKED_OUT`, `retry_after_s`), audited as `gate-lockout`. An
   allow resets the counter. Infrastructure denials (route
   unavailable, sealed, audit unavailable) are never counted — they
   are not attempts at the gate, and counting them would lock an
   app out for a transient outage. The master-password attempt
   policy for the Recovery central belongs to `request_grant` in
   the full C5 service.
6. **`signature_state` derivation (runtime):** the runtime asks
   the service's `quarantine_status` — quarantined (or expired) →
   `unsigned_quarantined`, otherwise `nsc_signed` (every installed
   package passed Ed25519 verification at install). The service
   re-checks the report against the registry and denies on
   mismatch (`signature_mismatch`); `unsigned_blocked` is enforced
   by the service when reported but never invented by the runtime
   at launch (it is an install-time state).
7. **Launch reason:** every launch through `maze.runtime.v1`
   reports `launch_reason: user` (the launcher acting for the
   user); system services launch through the same path today.
8. **No grant is cached, ever** — seal, route status and the
   quarantine meta are re-read on every call. The attempt counters
   are lockout state, not grants.
9. **Test-only environment overrides** (host tests only; unset in
   the guest, same precedent as the loader's `MAZE_LOADER_*`):
   `MAZE_SECURITY_SANDBOX_ROOT`, `MAZE_SECURITY_SEAL_PATH`,
   `MAZE_SECURITY_NOW` (deterministic clock). `MAZE_AUDIT_PATH`
   (C2) selects the audit log.
10. **Root (OQ-1) unchanged:** the daemon runs as root per §8
    (`/secure` is 0700 root-only). The conflict is still open for
    Lucas; C4 does not resolve it.

Gate evidence: C4 host PASS (`tests/maze-security-c4-host.sh`,
`out/maze-security-c4-host.log` — service matrix 26/26,
fail-closed without a route, runtime gate client through
`maze-runtimed-host`). C4 guest PASS 2026-12-06
(`tests/maze-security-c4.sh`, `out/maze-security-c4.log`,
`RESULTADO: MAZE SECURITY C4 PASS`, exit 0, kernel #19 intact
SHA256 `2ea305a73fb14042d1ac99cea27aff03d6a8d185d8385aa5b9da25ad2e6a0044`):
service matrix `GATE-C4: PASS 26/26` in-guest, runtime checks
R1–R7 all OK (signed launch allowed; permd denial; grant +
revoke; route denies `vault`; quarantined launch allowed with
full restrictions and running; expired launch denied with no
fork; expired app denied at `permcheck`), audit checks OK,
zero `FALHOU`, zero panic, QEMU exit 0, `MAZE LAUNCHER OK`.
Re-gates in the same run (`out/maze-security-c4-c3.log`):
C3 PASS (`RESULTADO: MAZE SECURITY C3 PASS`, guest 55/55
`out/maze-security-c3.log`), C1 gate PASS
(`MAZE-SECURITY-GUEST PASS`, kernel #19,
`out/maze-security-guest.log`), Phase 3 gate PASS
(`out/maze-security-c3-phase3.log`, `FASE 3 COMPLETA — TODOS
OS TESTES PASS`).

First guest run failed on a test-setup issue, not on the
product: the emulator boots at the epoch (no RTC time source —
boot marker `1970-01-01T00:00:08Z`, pre-existing, the C1 gate
log shows the same), so the matrix planted quarantine metas
with `installed = now-3600` / `now-8d` < 0 and the daemon
correctly refused them as `quarantine_unprovable` (fail closed).
Fix is test setup only: the c4 guest case sets the guest clock
to 2026-12-06 12:00:00 UTC (`date -s`, guarded: `date +%s`
must be ≥ 700000) before planting any fixture; the product
never sets the clock. Second run: PASS as above.

## 12. Relations to the other services

| Service | Contract | Relationship |
|---|---|---|
| Permission Manager `maze.permission.v1` (C2, Floor 4 v2) | `request` / `revoke` / `check` | Owns per-app permission grants. `check_permission` (§11.2) composes with it: both must allow. Revoke is immediate and kills access at once (`docs/PRIVACY_SECURITY.md` §1). |
| Crypto Vault `maze.crypto.v1` (C2) | `seal` / `unseal` | Owns the Vault blobs. Unsealing needs a kernel grant via this service (`request_grant`, `action_type: open_vault`). |
| Network `maze.network.v1` (C2, Floor 4) | Firewall status / per-app rules | Network access is permission-gated (`network`); the route adds the auth-level / quarantine / seal checks. |
| MMS `maze.account.v1` (C5, Floor 4 step 4.7) | auth, sync, backup, storage, push, Store, passkey sync | **The MMS service asks; the kernel decides.** Sign-in opens the Maze Security flow (master password + biometrics, or a passkey); the grant comes from the kernel; the auth token is held by the MMS service, never by the app (`docs/MAZE_MOBILE_SERVICES.md` §3). Payment completes only with the kernel's Maze Security grant. |
| Maze Recovery (Floor 4 step 4.4 — STOPPED, resumes only on order) | Security central | The Recovery security central manages the same state (levels, unknown apps, trusted places, master password, validation) through this service's methods, authorized by the master password, audited. Recovery does not get a private bypass method. |
| crashd `maze.crash.v1` | ingest / list / show / summary | The runtime reports security kills and tampered packages here (§11.1/§11.3); the security audit chain (§4.7) is separate and is not duplicated into crash records. |

## 13. Open questions (decisions needing Lucas or the implementation agents)

| # | Question | Why it is open | Who decides |
|---|---|---|---|
| OQ-1 | **Root or dedicated uid?** `docs/RECONSTRUCAO.md` C5 says no service runs as root after boot except init; this contract specifies root for `maze-securityd` because `/secure` is 0700 root-only. Is root confirmed, or is a dedicated uid + capability set defined that still satisfies the `/secure` DAC? | Direct conflict between the C5 rule and the `/secure` access requirement. | Lucas |
| OQ-2 | **One audit log or two?** Phase 2 permission decisions live in `/data/permissions/audit.log`; the Maze Security chain lives in `/secure/audit.log`. Merge them, or keep the Permission Manager's log separate? | Two logs for overlapping decisions; the UI audit view needs one canonical source. | Floor 4 implementation agents, confirmed by Lucas |
| OQ-3 | **Does the Recovery security central bypass the `disabled`-level lock?** `docs/PRIVACY_SECURITY.md` says once `disabled` is active, only factory reset re-enables the other levels — but the Recovery central also lists "nível de autenticação" among the things it manages. Can Recovery change the level out of `disabled` without a factory reset? If yes, the factory-reset-only rule is bypassable from Recovery. | Apparent conflict between the level-lock rule and the Recovery central's scope. | Lucas |
| OQ-4 | **How is "inside a trusted place" determined?** The sources record name + kind (home/work/other) and a current-place selector, but no mechanism (GPS, Wi-Fi, cell, manual selection). | No source specifies the mechanism; this contract must not invent a geofence. | Lucas (mechanism + privacy implications) |
| OQ-5 | **Confirm the 60 s token lifetime and per-action-type reuse.** The 60 s / reused-per-action-type values come from the prototype simulation (`__mazeSecRoute` in `docs/PRIVACY_SECURITY.md`). Are they the real route's values, or prototype-only? | Prototype values carried into a v0.1 contract; the kernel-route owner must confirm. | Kernel-route / Floor 4 agents, confirmed by Lucas |
| OQ-6 | **How long does a pending 1 h request stay applicable after the hour elapses?** The sources say the change is applied "after confirmation at the end of the term" but give no expiry window for the pending request. | An unbounded pending request is a standing authorization; a too-short window annoys. | Lucas |
| OQ-7 | **ES256 / P-256 provider decision.** `docs/PASSKEYS.md` §2 requires ES256 as the baseline (every relying party supports it), but no P-256 provider is chosen (libsodium has no P-256 ECDSA). Which library supplies P-256, and is its license cleared? | Blocks ES256 passkey creation; this contract refuses ES256-only creation until decided rather than picking a provider itself. | Lucas + implementation agents (license check per `docs/LICENSES.md`) |
| OQ-8 | **`/secure` persistence across reboot.** `docs/PARTITIONS.md` mounts `/secure` as tmpfs 16M (RAM). The master hash, wrapping keys, and passkey blobs must survive reboot — the plan (dm-crypt/FBE real partition) is future hardware work. How does Floor 4 persist `/secure` state in the emulator and on hardware? | A tmpfs `/secure` loses the master hash on reboot; the sources do not resolve this for Floor 4. | Floor 4 implementation agents |
| OQ-9 | **MMS doc staleness:** `docs/MAZE_MOBILE_SERVICES.md` §8 lists step 4.5 as "⏸️ STOPPED", while `docs/BUILD_PLAN.md` (Floor 4 step 4.5) and `docs/PASSKEYS.md` record it as ORDERED/active (corrected 2026-12-05). The MMS table should be corrected to match — flagged here, not edited (docs-only scope of this contract is these two files). | Doc conflict; the correction belongs to the MMS doc owner. | Parent agent / MMS doc owner |

## 14. Conformance checklist (Floor 4 gate, step 4.5)

The implementation passes step 4.5 when it can show, with logs:

1. `maze-securityd` starts at boot from init, serves `maze.security.v1`,
   and every method in §4 answers with the specified fields.
2. A `request_grant` → kernel grant → `check_grant` round-trip works;
   a mismatched action type / uid / expired token is `DENIED`/`EXPIRED`.
3. All 3 auth levels enforce; `disabled` locks the other two until a
   factory reset.
4. A sensitive change outside a trusted place stays pending for 1 h
   (kernel-held timing) and applies only after confirmation at term end;
   cancel works before that.
5. A quarantined app has zero privileges, a visible countdown, and is
   destroyed with its `/sandbox` data on expiry — no exception, no
   system signing option anywhere.
6. The audit chain is append-only, hash-chained, and every grant,
   denial, and destruction appears in it.
7. Kernel route down → all grants `DENIED` (`ROUTE_UNAVAILABLE`) +
   audited. `/secure` sealed → all sensitive operations `SEALED`.
8. Service restart → no cached grant survives unvalidated.
9. Passkey creation + assertion work through the route with Ed25519;
   ES256-only creation is refused with `UNSUPPORTED_ALGORITHM` until
   OQ-7 is decided.
10. The Shadow Runtime gate (§11) refuses a denied launch and a denied
    permission cleanly, without crashing or killing the app.
