# Maze — eRAM (design spec)

**Date:** 2026-12-06
**Status:** DESIGN SPEC — NOT IMPLEMENTED. Nothing in this document
changes any existing spec, code, or behavior. Implementation requires
an explicit order from Lucas.
**Order behind it (Lucas, 2026-12-06):** "Pensei também em configurar
o uso de RAM extra partindo do armazenamento como RAM Plus ou
paginação. Nome: eRAM. Limite: até o dobro de RAM física. Quero ver
isso em uma partição própria e totalmente otimizada para esta função,
descontando do armazenamento. Reinícios aplicam ou removem o recurso."

**Correction (Lucas, 2026-12-06 10:35):** the limit above was clarified — eRAM adds up to **1× the physical RAM**, so the device has up to **2× the physical RAM in total**. On the Moto G52 (4 GB physical RAM): eRAM 0–4 GB, total up to 8 GB. The original wording "até o dobro de RAM física" stays above verbatim as the quote; this note is the corrected rule that governs the rest of this document.

**Revision (Lucas, 2026-12-06 10:43):** the 10:35 sizing rule is superseded. eRAM is now configured in **Settings › Performance (Ajustes › Desempenho)** with a fixed menu — **1, 2, 4, 6, 8, 12 GB, 16 GB maximum** — offered per device and gated by storage availability, so no device can eat an absurd share of its storage for eRAM. The partition is configured **live, while the system is on** (§3.2); the reboot that follows applies the change **without going through Recovery**. The 1 GB-steps 0–1× RAM sizing and the "double the total" rule are gone as sizing rules and survive only as history (this note and the 10:35 note above). A performance-tuning and measurement section was added (§13) so eRAM is proven by real results, not claimed.

**Revision (Lucas, 2026-12-06 11:27):** the 12.5% fraction rule is WITHDRAWN. **The eRAM limit is per device and configured per device (BSP data) — there is no universal fraction.** The G52's maximum eRAM is **4 GB** (4 GB is 3.125% of its 128 GB storage — not 12.5%). Big sizes (12/16 GB) are for smartphones with 256, 512 GB or 1 TB of storage. A 64 GB-storage device must NEVER get 8 or 12 GB of eRAM. The menu (1, 2, 4, 6, 8, 12 GB, 16 GB max), Settings › Performance, the live configuration, and the reboot-without-Recovery flow are UNCHANGED. The 10:43 12.5% gate, the min(16 GB, 12.5%) pool, and the 16 GB eRAM worked example survive only as history (this note).

**Revision (Lucas, 2026-12-06 11:31–11:32):** the 11:27 storage-only tier table is WITHDRAWN. **The eRAM maximum is now classified by a formula: max eRAM = min(physical RAM, P% × total storage), where P = 5% by default and 7.5% for some devices (per-device BSP configuration).** 'O dobro' means the TOTAL memory doubles (eRAM = physical RAM at most), not eRAM = 2× RAM. Both caps are hard upper bounds — never above either ('JAMAIS ACIMA DISSO') — and the smaller of the two binds ('o que prevalecer'). Offered sizes are the menu values ≤ the maximum, rounded up to the next menu value when the computed cap falls between two menu values (§2.1). The 11:27 tier table (64 GB → 4 GB; 128 GB → 4 GB; 256 GB → 12 GB; 512 GB → 16 GB; 1 TB → 16 GB) survives only as history (this note and the 11:27 note above). Conflict, stated plainly: a 6 GB RAM / 64 GB storage device gets ~6 GB under the formula but 4 GB under the old tier table — the formula governs. The menu, Settings › Performance, the live configuration, the reboot-without-Recovery flow, and the G52 maximum (4 GB) are UNCHANGED.

**Related documents (read, not edited):** `docs/PARTITIONS.md`
(partition map), `docs/FIRMWARE.md`, `docs/BUILD_PLAN.md` (tower
placement), `docs/KERNEL_STABLE.md` (frozen kernel #21 defconfig),
`docs/RECONSTRUCAO.md` (6 layers), `docs/FRAMEWORK_RESTORE_POINTS.md`
§4.5 and §9 (restore-points quota and the full-storage update block),
`docs/DEVICE_HEALTH.md` (memory/storage readers), `docs/RECOVERY.md`
(fallback offline resize; the live carve is §3.2), `docs/SYSTEM_REPAIR.md` (severity
levels and Recovery routing).

## 1. What eRAM is

eRAM is extra RAM from storage: anonymous memory pages the system
moves to a dedicated swap partition on the internal flash when physical
RAM is under pressure, and reads back when the app needs them again.
It is the Maze equivalent of RAM Plus / paging. The name is **eRAM**.

The five rules from the order:

1. **Name: eRAM.**
2. **Size menu: 1, 2, 4, 6, 8, 12 GB, 16 GB maximum** — configured in
   Settings › Performance, offered per device and gated by storage
   availability (§2, §9). The maximum a device offers is classified
   by a formula (§2.1): **max eRAM = min(physical RAM, P% × total
   storage)**, P = 5% by default, 7.5% for some devices (BSP data).
   'O dobro' means the total memory doubles — eRAM equals physical
   RAM at most. On the reference device (Moto G52, 4 GB RAM, 128 GB
   storage) the maximum eRAM is **4 GB**; 12/16 GB are
   only for devices with 256, 512 GB or 1 TB of storage, and a 64 GB
   storage device never gets 8 or 12 GB (see §2).
3. **Own partition, optimized for this one function.** Raw swap area,
   no filesystem, discard enabled, aligned for flash. Not a swap file
   inside `/user`.
4. **Deducted from storage — and gated by it.** The user-visible
   storage shrinks by the eRAM size while it is active, and the
   storage gate (§9) refuses any size the device cannot afford: no
   device can eat an absurd share of its storage for eRAM.
5. **Reboots apply or remove it.** The partition itself is configured
   live, while the system is on (§3.2); the swap is activated at the
   next boot, and deactivation likewise takes effect at reboot.
   There is no live `swapon`/`swapoff` — the reboot is still the
   apply point for the memory itself, but the partition work no
   longer passes through Recovery.

What eRAM is **not**: it is not faster memory. Flash is orders of
magnitude slower than RAM (random 4K reads in the tens of MB/s with
~100 µs+ latency, against RAM at 10+ GB/s and ~100 ns). eRAM keeps
more apps alive in the background and delays out-of-memory kills; it
does not make the phone faster. A foreground working set larger than
physical RAM still stutters — eRAM trades stutter for fewer killed
apps. This is stated here on purpose: the feature must never be sold
to the user as "more RAM".

## 2. Numbers on the reference device

Reference device: Moto G52 (rhode), Snapdragon 680, **4 GB RAM**,
**128 GB UFS 2.2** storage.

> **Correction (2026-12-06):** there is no UFS inconsistency.
> `docs/PHASE4.md` describes the Galaxy S20 (Exynos 990, Mali-G77,
> 8 GB LPDDR5, 6.2" AMOLED) — UFS 3.0 is correct for the S20. The
> Moto G52 (rhode) is UFS 2.2 (`docs/RECOVERY_TWRP_ANALYSIS.md`,
> from the device's own sysfs path; `docs/SOC_SUPPORT.md`). This
> spec uses UFS 2.2 for the G52. An earlier draft of this note
> wrongly flagged PHASE4.md; that flag is withdrawn.

| Item | Value |
|---|---|
| Physical RAM | 4 GB |
| eRAM sizes offered | Off, or **1, 2, 4 GB** — the G52's classified maximum eRAM is 4 GB (classification formula, §2.1), so the rest of the menu is not offered on this device. The full menu (up to 16 GB) is offered only on devices whose classified maximum allows it. |
| Storage total | 128 GB (UFS 2.2) |
| Storage reserve after carving eRAM | Free space in `/user` must remain ≥ **max(2 GB, 5% of total storage)** — on the G52, 5% of 128 GB = 6.4 GB, so the reserve is **6.4 GB** |

### 2.1 The classification formula — max eRAM = min(RAM, P% × storage)

The maximum eRAM a device offers is classified from its own
(RAM, storage) pair — never from storage alone, never from RAM
alone:

**max eRAM = min(physical RAM, P% × total storage)**, with
**P = 5%** by default and **P = 7.5%** for some devices (per-device
BSP configuration — which devices get 7.5% is a proposal, below).
Both caps are hard upper bounds: storage never holds more than P%
for eRAM, and eRAM never exceeds physical RAM ('o dobro' — the
total memory doubles at most). The smaller cap binds ('o que
prevalecer').

**Menu rounding rule (explicit):** the computed cap is rarely a
menu value, so the offered maximum is the **smallest menu value
≥ the computed cap**. This never exceeds the RAM cap — RAM sizes
(4, 6, 8, 12, 16 GB) are themselves menu values, so the smallest
menu value ≥ the cap is always ≤ RAM. It can exceed the storage
percentage by one menu step — that is the approximation Lucas
named ('perto de', 'aprox.'), and it is shown, not hidden: the
table below lists the computed cap and the offered value side by
side for every anchor.

| Device (RAM / storage) | P | Computed cap min(RAM, P% × storage) | Offered maximum (menu) |
|---|---|---|---|
| 4 GB / 64 GB | 5% | min(4, 3.2) = **3.2 GB** | **~4 GB** (4 GB = 6.25% of storage) |
| 6 GB / 64 GB | 7.5% | min(6, 4.8) = **4.8 GB** | **~6 GB** (6 GB = 9.375% of storage; equals the RAM cap — the 'dobro') |
| 12 GB / 256 GB | 5% | min(12, 12.8) = **12 GB** | **~12 GB** |
| 16 GB / 1 TB | 5% | min(16, 51.2) = **16 GB** | **16 GB** (menu maximum) |
| 4 GB / 128 GB (Moto G52) | 5% | min(4, 6.4) = **4 GB** | **4 GB** (DECIDED 11:27, unchanged) |

All five anchors hold against the rounding rule. Note the two
approximations: on 4/64 the offered 4 GB is 6.25% of storage
(above the 5% figure, below the RAM cap); on 6/64 the offered
6 GB is 9.375% of storage (above the 7.5% figure, exactly the
RAM cap). Both are what Lucas ordered ('aprox. 4GB', 'aprox.
6GB') — the menu has no 3.2 GB or 4.8 GB step.

**Proposed P assignment rule (for Lucas to confirm, §15 Q13):**
P = 5% by default. P = 7.5% only when the 5% cap, rounded up to
the menu, would still fall short of the device's RAM — that is,
when the device's RAM is large relative to its storage and 5%
alone would keep it from reaching its 'dobro'. In plain terms:
7.5% is the exception that lets a small-storage, big-RAM device
reach its double; 5% is the rule everywhere else. This rule
reproduces every decided anchor above: at 5%, 4/64 rounds up to
its full 4 GB double, and the G52, 12/256 and 16/1TB are already
RAM-capped; only 6/64 needs 7.5% (5% would round up to 4 GB,
short of its 6 GB double; 7.5% rounds up to 6 GB).

Worked example (128 GB device, illustrative — exact system-partition
sizes are per-device BSP data, not fixed here):

| Pool | Size |
|---|---|
| System partitions (`system`, `vendor`, `boot`, `data`, `secure`, `vault`, `cache`) | ~10 GB (illustrative) |
| eRAM pool (unallocated tail, reserved at install — §3.1) | 4 GB — the G52's classified maximum eRAM (classification formula, §2.1) |
| `/user` (after the pool is set aside) | ~114 GB |
| eRAM at maximum (4 GB) | 4 GB, carved from the pool — not from `/user` free space |
| Reserve that must remain free in `/user` | ≥ 6.4 GB |
| Free space required in `/user` to enable 4 GB eRAM | ≥ **6.4 GB** (the reserve only — the eRAM space is already set aside in the pool) |

The reserve is what keeps updates and restore points working while
eRAM is active (see §9).

Why the per-device limit matters — the absurd case Lucas named: a theoretical
device with 16 GB of RAM and 64 GB of storage cannot take 16 GB of
eRAM. The formula (§2.1) caps it at min(16, 5% × 64 = 3.2) = 3.2 GB,
offered ~4 GB — a 64 GB-storage device never gets 8 or 12 GB of eRAM —
and the free-space reserve check still applies on top. The limit is
classified per device from (RAM, storage); there is no universal
fraction and no storage-only table. The restore-points quota — user-adjustable
up to 5% of total storage (`docs/FRAMEWORK_RESTORE_POINTS.md` §4.5)
— is a separate pool inside `/user`; the reserve covers it.

## 3. The partition

| Item | Decision |
|---|---|
| Name / GPT label | `eram` |
| GPT type GUID | The standard Linux swap type GUID (`0657FD6D-A4AB-43C4-84E5-0933C84B4F4F`), so partition tools recognize it; the label `eram` is what Maze looks for |
| Content | Raw swap area. `mkswap` signature only — **no filesystem, no mount point** (swap is never mounted) |
| Alignment | 4 MiB aligned (flash erase-block friendly) |
| Backing | Internal UFS only. microSD is never used for eRAM (removable, far slower, no wear-leveling guarantees) — see §15 Q10 |
| Size | Exactly the configured size (menu value, §2). The partition is created at the configured size when the user configures it (§3.2) and removed on deactivation — it is never a pre-carved maximum with a sub-range. Note the distinction: the *pool* (unallocated space, §3.1) is reserved at install; the *partition* (the GPT entry) exists only while eRAM is configured. When eRAM is off, no `eram` partition exists — only the unallocated pool. |

### 3.1 The eRAM pool — unallocated space, reserved at install

Live configuration needs free space to carve from, and a mounted
ext4 `/user` cannot be shrunk live (online resize grows only). So
the installer leaves unallocated space at the end of the disk — the
**eRAM pool** — and sizes `/user` to leave it free. The pool is not
a partition: while eRAM is off, no `eram` entry exists in the GPT;
the space is simply unallocated.

| Item | Decision |
|---|---|
| Pool size | **The device's classified maximum eRAM (§2.1): min(RAM, P% × storage), computed at install from the device's (RAM, storage) pair and its BSP-configured P.** On the 128 GB G52 the pool is 4 GB; on a 16 GB RAM / 1 TB storage device it is 16 GB. |
| Cost, stated plainly | The pool is invisible storage: on the G52 the user sees ~114 GB of `/user` instead of ~118 GB, even with eRAM off. That is the price of the live path — the device's classified maximum, computed from (RAM, storage), never a universal fraction. The alternative (no pool) is the offline fallback (§3.3). |
| Classification (BSP data) | The pool is computed per device from (RAM, storage) by the formula (§2.1); the BSP records the device's P (5% default, 7.5% for some devices — assignment rule proposed in §2.1, §15 Q13). **Decided anchors (Lucas):** 4/64 → ~4 GB; 6/64 → ~6 GB; 12/256 → ~12 GB; 16/1 TB → 16 GB max; G52 (4/128) → **4 GB max**. The 11:27 storage-only tier table is WITHDRAWN (see the 11:31 revision note). |
| What the pool is not | It is not a partition, not a filesystem, not mounted, not counted in any quota. Nothing reads or writes it except the carve. |
| Giving it back | Unallocated pool space can be returned to `/user` later by online grow (ext4 grows live) — but taking it back for eRAM then needs the offline path. No reclaim feature is designed here; the asymmetry is recorded so it is not discovered later. |

### 3.2 Live configuration — while the system is on

The partition is configured **live, while the system is on**. The
mechanism that makes this possible: adding or deleting a single GPT
entry does not require resizing anything. The kernel exposes a new
partition with `BLKPG_ADD_PARTITION` (`partx -a`, or the ioctl
directly from `maze-eram`) and removes one with
`BLKPG_DEL_PARTITION` (`partx -d`) — both work while other
partitions of the same disk are mounted. A full table re-read
(`BLKRRPART`) is **not** used on the live path: it fails (EBUSY)
while partitions are mounted. `CONFIG_EFI_PARTITION=y` is in the
frozen kernel, so the kernel reads GPT; BLKPG is core block-layer
functionality and needs no config option.

- **Activate / resize (grow or shrink the configured size):** the
  user picks a size in Settings › Performance. `maze-eram` checks
  the two gates (§9: size ≤ the device's classified maximum eRAM
  (§2.1 — the installed pool); free in `/user` ≥ reserve) → takes the mandatory pre-change
  restore point (like the pre-update point) → writes the GPT entry
  (primary + backup GPT, CRC-verified — the GPT manipulation
  capability, a vendored `sgdisk`-equivalent or a Maze-native
  `maze-part` tool, must exist in the base image; it is shared with
  Recovery's fallback flow, §3.3) → exposes the partition with
  `BLKPG_ADD_PARTITION` → verifies (GPT read back, device node
  present, no overlap with existing partitions) → stages the config
  (pending=activate/resize, size). The user reboots — **no Recovery
  pass**. At boot, maze-init sets up dm-crypt + `mkswap` + `swapon`
  (§5.3).
- **Deactivate:** the user turns eRAM off → pending=deactivate is
  staged → the user reboots → maze-init does **not** set up swap
  (the old swap died with the previous boot — the ephemeral key, §4
  — so there is nothing to drain) → after boot, `maze-eram`
  removes the GPT entry (`BLKPG_DEL_PARTITION`; the partition is
  unused after the reboot, so deletion succeeds) → the space returns
  to the pool. One reboot; no Recovery.
- **Resize details:** a resize cannot rewrite the GPT entry live —
  the old partition is open as swap. So a resize is staged and
  applied at the reboot: maze-init rewrites the entry with BLKPG
  DEL+ADD before setting up swap (§5.3). One reboot, no Recovery.
  (Considered and rejected: delete + recreate as two steps would
  take two reboots.)
- **Factory reset:** the `eram` entry (if present) is deleted, the
  config is wiped, eRAM is off. The pool remains as installed
  (unallocated); a later activation can use it again with no offline
  step.
- **Failure during the live GPT write:** the write is verified
  (CRC read back); on failure the backup GPT is restored, the
  change is refused, and the system boots without eRAM (state
  FAILED, toast + Device Health + Registro de falhas). Only the
  table is written — no data partition is touched. There is **no
  battery gate on the live path**: the write takes milliseconds, is
  verified, and is recoverable from the backup GPT. The battery gate
  applies only to the fallback offline resize (§5.5).
- **Discard:** swap is activated with discard enabled, so freed swap
  pages are TRIMmed back to the flash (see §7).
- **Excluded by nature:** the `eram` partition is never backed up,
  never snapshotted by restore points, never included in OTA
  packages, never read by crashd. It holds volatile, per-boot
  ciphertext (see §4).

### 3.3 Fallback — pool-less devices (one-time offline Recovery resize)

If there is no unallocated pool — a device installed before pools
existed, or one where `/user` fills the disk — live carving is
impossible: there is no free space to carve from. Those devices get
a **one-time** offline resize in Recovery that creates the pool;
every activation after that uses the live path (§3.2).

- **The one-time flow:** Settings stages the change; the user
  reboots; maze-init hands off to Recovery (bootloader message,
  per-device BSP). Recovery: writes a GPT backup → takes the
  mandatory pre-change restore point → runs `e2fsck` +
  `resize2fs` to shrink `/user` → leaves the freed space
  unallocated (the pool) → reboots into the system. The activation
  itself then proceeds live (§3.2). The battery gate (§5.5) applies
  to this flow — it rewrites the partition table around live data.
- **If the fallback is refused:** a device whose `/user` cannot be
  shrunk (not ext4, or otherwise unresizable) refuses eRAM with a
  clear reason — fail-closed, never a half-resized layout.
  Filesystem constraint, as before: `/user` must be ext4 and
  shrinkable. `CONFIG_EXT4_FS=y` is in the frozen kernel and
  `CONFIG_F2FS_FS` is **not set**, so `/user` is ext4 (f2fs has no
  offline shrink in upstream tools and is not an option here).
- **Failure during the fallback resize:** the GPT backup is
  restored first; then the pre-change restore point is available;
  Recovery offers retry / restore / boot without eRAM (see §11).
  The battery gate makes this path unlikely by construction.
- **Why the fallback exists at all:** Maze has not shipped to real
  devices yet, so the pool is part of the installer from the start
  and the fallback is for pre-pool installs only. It is a one-time
  operation per device, never per activation.

## 4. Encryption — swap holds RAM contents

Swap holds the contents of RAM: app memory, decrypted buffers,
whatever a process had in anonymous pages — including, potentially,
sensitive material. An unencrypted swap partition would be a copy of
live memory sitting on flash, readable after poweroff. So eRAM is
encrypted, with a key that **cannot outlive the boot**:

| Item | Decision |
|---|---|
| Mechanism | dm-crypt, plain mode, AES-XTS, 4096-byte sectors (matching the flash page size) |
| Key | **Ephemeral, per-boot, random.** Generated by maze-init at boot from the kernel RNG. Held only in kernel memory. Never written to disk, never stored in `/secure`, never derived from the master password. |
| Lifetime | One boot. Poweroff or reboot destroys the key. |
| Each boot | Fresh key → fresh `mkswap` on the mapped device → `swapon`. The previous boot's swap contents are undecryptable ciphertext forever. |
| Mapped device | `/dev/mapper/eram`, over the raw partition found by GPT label `eram` |
| `/secure` involvement | None. No persistent secret exists to protect, so no secret is stored. eRAM activation needs no Maze Security grant — it exposes no secrets and changes no security state. |

Kernel support is already present in the frozen build #19
(`.config`, verified 2026-12-06): `CONFIG_DM_CRYPT=y`,
`CONFIG_CRYPTO_AES=y`, `CONFIG_CRYPTO_XTS=y`, `CONFIG_CRYPTO_CBC=y`,
`CONFIG_CRYPTO_ECB=y`, `CONFIG_CRYPTO_SHA256=y`, `CONFIG_SWAP=y`.
No new crypto options are needed.

Honest limits, stated plainly:

- **While the device is running, the key is in RAM.** Physical
  access to a running device is the same out-of-scope limit as the
  rest of the system (chip-off / unlimited physical access, see
  `docs/DEVICE_PROTECTION.md` gaps). After poweroff the swap is
  cryptographically dead — there is no key left anywhere to recover
  it with.
- **Secrets in RAM must not reach swap at all.** Services that hold
  secrets (the Vault, Maze Security) `mlock()` sensitive pages, and
  the C2 vault already wipes keys from memory on lock. `mlock()` is
  the mechanism; eRAM does not invent a new one. A page that is
  locked is never written to swap, encrypted or not.
- **No hibernation.** eRAM is not suspend-to-disk. There is no
  resume-from-swap path, and the ephemeral key makes one impossible
  by design. If hibernation is ever wanted, it is a separate design
  with a persistent key — explicitly out of scope here.
- Swap is excluded from crashd, pstore, backups, and OTA — a crash
  dump must never contain swapped-out memory.

## 5. Activation — staged setting, applied at boot

### 5.1 Config

`/data/eram/config` (0600, root-only, system state — `/data` is the
system-state partition, `docs/PARTITIONS.md`):

| Field | Meaning |
|---|---|
| `enabled` | Whether eRAM is active |
| `size_gb` | Configured size from the menu (1, 2, 4, 6, 8, 12 GB, 16 GB max — §2), filtered by offering + gates (§9) |
| `pending` | `none` / `activate` / `deactivate` / `resize`, with target size and timestamp |
| `applied_size_gb` | Size actually active after the last boot |
| `pool_gb` | Installed eRAM pool size (GB, §3.1) — read-only, fixed at install |
| `last_failure` | Last failure record (what failed, when) — cleared on a clean activation |

### 5.2 States

| State | Meaning |
|---|---|
| OFF | No `eram` partition, no swap. Factory default. |
| PENDING | A change is staged (activate / deactivate / resize). For activate/resize the partition is already carved live (§3.2); the swap itself is unchanged until the reboot. For deactivate the entry is still present until the reboot removes it. |
| ACTIVE | Partition exists, dm-crypt is up, swap is on at the configured size. |
| FAILED | The partition or the swap setup failed. The system boots **without** eRAM and warns the user (toast + Device Health + Registro de falhas record). A failed eRAM never blocks the boot. |

### 5.3 Boot flow (maze-init)

1. Mount `/data`, read `/data/eram/config`.
2. If `pending` is `resize`: rewrite the `eram` GPT entry to the new
   size with BLKPG DEL+ADD, verify the GPT CRC, then continue. (A
   full table re-read is not needed — per-partition DEL+ADD works
   while other partitions are mounted, §3.2.)
3. If `pending` is `activate` or `resize`, or the state is ACTIVE:
   set up dm-crypt with a fresh ephemeral key, `mkswap` the mapped
   device, `swapon` with discard. On any failure: log, continue the
   boot without eRAM, set state FAILED, notify the user.
4. If `pending` is `deactivate`: do not set up swap; delete the
   `eram` GPT entry (BLKPG_DEL_PARTITION — the partition is not in
   use, the old swap died with the previous boot) and clear the
   pending flag. The space returns to the pool.
5. If `pending` is set for the fallback (§3.3, pool-less device
   only): write the bootloader handoff and reboot into Recovery.
   Recovery creates the pool and reboots into the system; the
   pending flag is cleared by Recovery only after the resize
   succeeds. The activation itself then proceeds live (§3.2).
6. Else (OFF): nothing. No partition is expected; if a stray `eram`
   partition is found with no config, it is ignored (never activated)
   and reported in Device Health.

### 5.4 What the user sees while a change is pending

Settings shows "Partition ready — restarts to apply" next to the
new size, with a **Restart now** button. The current swap keeps
running unchanged until the restart — an active eRAM keeps working
at the old size, an off eRAM stays off. A pending change can be
cancelled in Settings before the restart: for activate/resize the
just-carved GPT entry is deleted live (the partition was never
activated, so deletion is safe); for deactivate the staged removal
is simply discarded (the entry is still there).

### 5.5 Battery gate for resize

The battery gate now applies **only to the fallback offline
resize** (§3.3). That resize rewrites the partition table around
live data — the one dangerous window left in this design — so a
fallback resize is refused unless the battery is **≥ 20% or the
charger is connected**. If the gate fails, the restart is refused
with a clear message and the pending change stays staged. The live
path has no battery gate: the GPT write takes milliseconds, is
write-verified, and is recoverable from the backup GPT. Ordinary
boots with eRAM already active have no battery gate.

### 5.6 Deactivation never needs a drain

There is no live `swapoff` with pages to drain back to RAM: swap
changes are reboot-applied, and the reboot itself discards the old
swap (the ephemeral key dies with the boot). The partition work is
live; the memory switch is not. If RAM were too small to hold the swapped pages, a live
drain could fail — this design has no such step, by construction.

## 6. Paging policy — what goes to eRAM, and when

- **Anonymous pages only.** Only anonymous memory (heap, stacks,
  anonymous mappings) is written to swap. File-backed pages are
  never swapped: they are dropped from the page cache and re-read
  from storage when needed. The page cache is reclaimed, not
  swapped.
- **Swappiness: 60 to start.** `vm.swappiness=60` (the kernel
  default) is the starting value — a middle ground: idle background
  apps page out under pressure, foreground apps stay in RAM. It is a
  tunable owned by the memory service, **to be measured on the G52
  during validation**, not a final value. Lower values keep apps in
  RAM longer and write less to flash; higher values swap idle apps
  earlier and keep more file cache. See §15 Q3.
- **What eRAM helps:** more background apps stay alive instead of
  being killed; fewer out-of-memory kills; a cold app resumes from
  swap (hundreds of ms) instead of relaunching from scratch (1–3 s).
- **What eRAM does not help:** a foreground working set larger than
  physical RAM. The foreground app's hot pages stay in RAM by LRU;
  if the app itself needs more RAM than exists, it stutters whatever
  the swap size is.
- **OOM policy is unchanged.** The kernel OOM killer remains the last
  resort, and the Shadow Runtime lifecycle (Floor 3 step 3.4 — launch
  / stop / reap, never auto-restart) is unchanged. eRAM delays OOM;
  it does not change who gets killed when memory truly runs out.

### 6.1 zram vs disk swap — honest comparison

| | zram (compressed RAM) | eRAM (disk swap partition) |
|---|---|---|
| Speed | RAM-speed | UFS-speed: random 4K in the tens of MB/s, ~100 µs+ latency |
| Flash wear | None | Real — see §7 |
| Capacity | Limited by RAM itself: a 2 GB zram holds ~4 GB of compressible pages at the cost of 2 GB of RAM; net gain ~2 GB, and only for compressible data (media and encrypted pages barely compress) | Menu up to 16 GB, gated per device (§9); on the G52 up to 4 GB (its configured maximum); no RAM tax, any data |
| Needs | A kernel zram device + a size policy | A dedicated partition + the live carve (§3.2) |
| Survives reboot | No (RAM) | No — the ephemeral key makes old swap unreadable (§4) |

**Why disk swap (the order):** it adds real capacity without taxing
the resource that is scarce (RAM), and Lucas ordered a dedicated
partition. **Why not zram instead:** on a 4 GB device it can only
ever return ~1–2 GB of effective memory, and it spends RAM to do it.

**Future, not now:** a small zram (e.g. 1 GB) as a first swap tier
plus eRAM as the second tier. Linux supports multiple swap devices
with priorities, so compressible pages would land in fast zram and
only the overflow would reach flash. Single mechanism first —
predictable behavior, one thing to measure. See §15 Q4.

## 7. Flash wear — the real cost of swap on UFS

UFS 2.2 in the G52 is TLC NAND. Endurance figures vary by vendor and
grade; this section works with an order-of-magnitude assumption
(**~1,000 program/erase cycles**) and says so — it is a bound for
reasoning, not a measured fact about this exact part.

- Lifetime bound: 128 GB × ~1,000 cycles ≈ **~128 TB of lifetime
  writes**. (If the part is rated higher, the bound is better; the
  reasoning does not depend on the exact number.)
- Write amplification: random 4K swap writes without TRIM amplify
  roughly 2–4× at the flash translation layer. With discard enabled
  (§3), freed swap pages are TRIMmed and amplification drops — this
  is why discard is not optional in this design.
- Worst-case bound, per (RAM, storage) pair: the bound scales with the configured
  maximum — which is now min(RAM, P% × storage) (§2.1) — and with the
  device's own storage. On the G52 (4 GB RAM / 128 GB storage,
  4 GB eRAM max): 4 GB swapped per day × amplification 3 ≈ 12 GB/day
  ≈ 4.4 TB/year ≈ **~3.4% of its 128 TB lifetime per year**. On a
  6 GB RAM / 64 GB storage device (6 GB eRAM max): 6 GB swapped per
  day × amplification 3 ≈ 18 GB/day ≈ 6.6 TB/year ≈ **~10% of its
  64 TB lifetime per year** — the worst percentage in the anchor
  table, because the storage is small; the formula's storage cap is
  what keeps it from being worse. On a top-tier device (16 GB RAM /
  1 TB storage, 16 GB eRAM max): 16 GB swapped per day ×
  amplification 3 ≈ 48 GB/day ≈ 17.5 TB/year ≈ **~1.75% of its ~1 PB
  lifetime per year**. The wear guard below is what enforces the
  ceiling in practice, and the formula (§9) keeps sizes
  proportionate to both RAM and storage.
  Realistic use is far below this: swap holds cold pages of idle
  apps, and a phone that is not under constant memory pressure
  writes tens to hundreds of MB per day to swap, not gigabytes.
  The bound exists to show the ceiling, not to predict usage.
- Mitigations in this design: discard on (§3); swap written only
  under real memory pressure (the kernel writes swap only when free
  memory is low — this is inherent, not a policy); swappiness
  starting at 60 (§6); the wear guard below; swap-write accounting
  surfaced to the user (§8).
- **Wear guard:** `docs/DEVICE_HEALTH.md` §4.1 already lists
  storage wear indicators as an input from `healthd` / `storaged`.
  The guard uses them: if reported wear exceeds the threshold
  (proposed 80% — see §15 Q6), eRAM refuses to activate, and an
  active eRAM auto-deactivates with a warning. A worn flash never
  gets a new swap workload silently.

## 8. Memory accounting — what eRAM changes and what it does not

- **App limits are unchanged.** The per-app limits (256 MB standard
  / 512 MB privileged, decided 2026-12-06) are `RLIMIT_AS` ceilings
  from Floor 3 step 3.4. Swap changes system-wide memory pressure,
  not per-app ceilings. eRAM raises no app's limit and lowers none.
- **Sources:** `/proc/meminfo` (`MemTotal`, `SwapTotal`, `SwapFree`,
  `SwapCached`). The readers already exist: `storaged` / `healthd`
  report memory and storage (`docs/DEVICE_HEALTH.md` §3 — used /
  total RAM, per-app top consumers; used / total storage).
- **What the user sees:**
  - Settings › Performance › eRAM: physical RAM, eRAM size, swap
    used/free, total swap writes since activation.
  - Device Health › Geral: a RAM line that reads "4 GB physical +
    4 GB eRAM (2.1 GB used)" — physical and eRAM are never merged
    into one number, so the user always knows what is real RAM.
  - Device Health › storage: the `eram` partition listed as
    reserved space, with its size.
- **Measurement gap — CLOSED in kernel build #21 (2026-12-06):**
  `CONFIG_PSI=y` is now set in the frozen kernel (Floor 0 step 0.5,
  `docs/BUILD_PLAN.md`; `docs/KERNEL_STABLE.md` §2), so the system
  can measure how long processes stall waiting for memory. PSI is
  the instrument for validating the swappiness value (§6) on the
  G52, and it is required by the measurement section (§13) — see
  §15 Q8.

## 9. Storage guard — eRAM must never eat what updates need

eRAM, restore points, and updates all draw on the same total
storage. The guard is a gate with two checks, applied at
configuration time and enforced by refusing — never by silently
shrinking something else.

- **The gate (both must pass):** (1) the requested size is ≤ the
  device's offered maximum eRAM (§2.1) — the smallest menu value ≥
  min(RAM, P% × storage); the installed pool is exactly that maximum,
  so (1) is also the pool check; (2) free space in `/user` is ≥ the
  reserve below. **There is no universal fraction and no
  storage-only table.** The limit is classified per device from
  (RAM, storage): the G52's maximum is 4 GB (3.125% of its 128 GB
  storage); 12/16 GB are only for devices with 256, 512 GB or 1 TB
  of storage; a 64 GB-storage device never gets 8 or 12 GB of eRAM.
  (Confirm the P assignment rule and the rounding rule — §15 Q13.)
- **Reserve rule:** after carving eRAM, free space in `/user` must
  remain ≥ **max(2 GB, 5% of total storage)**. On the 128 GB G52 the
  reserve is 6.4 GB. The 5% figure is the same pool the
  restore-points quota draws on (user-adjustable up to 5% —
  `docs/FRAMEWORK_RESTORE_POINTS.md` §4.5); the reserve covers it.
  Since eRAM comes from the prepaid pool, the eRAM size does **not**
  add to the free-space requirement: the check is free ≥ reserve,
  independent of the requested size.
- **Activation refusal:** if any gate check fails, the activation is
  refused with the exact reason and the largest size the device
  offers, e.g. "8 GB eRAM is not offered on this device; this device
  offers up to 6 GB" (6 GB RAM / 64 GB storage) or "4 GB eRAM needs
  6.4 GB free in `/user`; 2.1 GB free" (full `/user`). The user frees
  space or picks a smaller size. There is no silent downgrade of the
  requested size.
- **The update-block rule is unchanged.** The restore-points design
  blocks an update when the pre-update snapshot cannot be taken for
  lack of space (explicit per-update opt-out, audited). eRAM does not
  touch that rule. eRAM never grows after carving, so it cannot
  surprise the updater: once the reserve check passes at activation,
  the partition is a fixed size.
- **Storage filling up later:** eRAM keeps working (its partition is
  already carved and fixed). Updates block per the existing rule;
  restore points evict per their ring. eRAM is never evicted to make
  room — it is a partition, not a file.
- **Restore-points quota vs eRAM:** separate pools, one reserve. The
  restore-points quota caps at 5% of total storage inside `/user`;
  eRAM is a partition outside `/user`. Neither can eat the other.

## 10. Energy and performance — honest numbers

- **Battery:** flash writes cost energy, but swap writes are small
  next to the screen, the CPU, and the radio. There is no separate
  battery penalty worth a gate for normal use. The only battery-gated
  step is the fallback offline resize (§5.5), because a power loss
  mid-resize risks the partition table — not because of the energy
  cost. The live path has no battery gate.
- **Latency (orders of magnitude, to be measured on the G52):**
  page-in from UFS random 4K is ~0.1–1 ms per page. Resuming a cold
  app from swap takes roughly 100 ms–1 s (against ~instant from RAM
  and ~1–3 s for a full relaunch). A single page fault on a swapped
  page is invisible; a burst of thousands is a visible stutter.
- **Foreground vs background:** active pages stay in RAM by LRU;
  swap holds idle and background pages. A foreground game is barely
  affected by eRAM unless its own working set exceeds physical RAM —
  in which case it stutters, with or without swap.
- **The honest summary for the user:** eRAM makes the phone hold
  more apps and kill fewer of them. It does not make anything faster.
  If the phone feels slow, eRAM is not the fix — closing apps or a
  smaller working set is.

## 11. Failure modes

| Failure | Behavior |
|---|---|
| **Corrupt `eram` partition** (bad `mkswap` signature, I/O error at `swapon`) | Boot without eRAM, state FAILED, toast + Device Health + Registro de falhas record. The system **never fails to boot** because of eRAM. |
| **Live GPT write failure** (verification fails, I/O error writing the table) | The backup GPT is restored; the change is refused; boot without eRAM, state FAILED, toast + Device Health + Registro de falhas. Only the table is written — no data partition is touched (§3.2). |
| **Requested size exceeds the pool or the gate** | Refused at configuration time with the exact reason and the largest size the device offers. Nothing is staged, nothing is carved. This is the normal path for the absurd configs (§9). |
| **Fallback resize failure / power loss mid-resize** | GPT backup is restored first; the pre-change restore point is available; Recovery offers retry / restore / boot without eRAM. The §5.5 battery gate (fallback only) makes this unlikely by construction. |
| **Pending fallback resize + low battery** | The resize is refused; the pending change stays staged; the user is told why (needs ≥ 20% or the charger). Nothing is half-applied. (Live path: no battery gate — §5.5.) |
| **Runtime I/O error on the swap device** | Level-2 fault per `docs/SYSTEM_REPAIR.md` (system/service fault) → repair marker → Recovery on the next boot; eRAM is deactivated. A bad swap device is never kept online. |
| **`/user` unmountable** | No config, no carve. The system boots without eRAM — by design, nothing in `/user` is needed for boot (`docs/PARTITIONS.md`). |
| **Deactivation with pages still in swap** | Impossible by construction: every change is reboot-applied and the key is ephemeral (§5.6). |
| **Swap full + RAM full** | Kernel OOM killer, as today. eRAM delays this; it does not remove it. |
| **Storage fills up while eRAM is active** | eRAM keeps working (fixed partition). Updates block per the existing restore-points rule; restore points evict per their ring (§9). |
| **Wear threshold crossed while active** | Auto-deactivate with a warning (§7 wear guard). |
| **Charger removed mid-fallback-resize** | The fallback resize runs in Recovery on battery; the §5.5 gate required ≥ 20% or charger *before* starting, so a fallback resize never starts on a nearly-dead battery. (Live path: no resize runs while the system is on — only a milliseconds-long GPT write.) |

## 12. User control — Settings › Performance › eRAM

| Element | Content |
|---|---|
| Status line | Off / Active — X GB / Change pending — restarts to apply / Unavailable + reason (e.g. "storage gate", "wear limit reached", "no eRAM pool on this device") |
| Toggle | On / off. Turning it on or off stages a pending change; nothing happens until restart. |
| Size selector | Menu 1, 2, 4, 6, 8, 12 GB, 16 GB maximum — only the sizes the device offers (pool + storage gate + free space) are enabled; the rest are shown greyed with the reason. Shows the storage cost next to each size ("4 GB of your 128 GB storage"). |
| Usage | Swap used / free, total swap writes since activation. |
| Restart button | "Restart now" appears whenever a change is pending. A warning states that activation, resize, and deactivation all need a restart to take effect (the partition is configured immediately, the memory itself switches at boot). The battery note now applies only to the fallback offline resize. |
| Device Health | Geral shows physical RAM + eRAM separately (§8); the storage screen lists the `eram` partition as reserved space. |

**Factory default: OFF.** Justification: eRAM costs storage, flash
wear, and latency, and its benefit only appears under memory
pressure. A new device should run on real RAM first; the user opts in
knowing the cost. The toggle is the opt-in. (Confirm — see §15 Q9.)

## 13. Performance tuning and measurement — proving real results

Lucas's order (2026-12-06 10:43): "configure recursos para fazer
esta memória funcionar perfeitamente, oferecendo resultados 'reais'
de aplicação." This section is the answer: the knobs that make eRAM
work in practice, and the protocol that proves the results on the
G52. No number here is a claim — every target is a **proposed
target** (see §15 Q15) until it is measured.

### 13.1 What "works perfectly" means — measurable definition

eRAM works when, under the standard workload (§13.3) on the G52:

| Criterion | Proposed target | What it proves |
|---|---|---|
| Background retention | **≥ 8 apps kept alive** under the workload with 4 GB eRAM, vs **≤ 3** with eRAM off | eRAM holds more apps instead of killing them |
| Resume from swap | Cold resume from swap **p95 ≤ 500 ms** (vs 1–3 s for a full relaunch) | Resuming from swap is really faster than relaunching |
| Jank during swap-in | **≤ 5% of frames over the 16.7 ms budget** while resuming the largest swapped app | Swap-in does not visibly stutter the foreground |
| Swap write budget | **≤ 500 MB/day** of swap writes under the workload | Wear stays far below the §7 bound |
| No foreground regression | Warm app launch within **10%** of eRAM-off times; OOM kills not increased vs eRAM off under the same workload | eRAM does not make the phone slower to buy retention |

"Real results" means these numbers, measured on the G52, eRAM off
vs on, same workload, repeated runs — not a marketing claim. A size
is "validated" only if it passes on the G52; the doc ships the
protocol, the numbers are filled in during validation.

### 13.2 The knobs — only what the kernel actually has

Verified against the frozen kernel #21 `.config` (2026-12-06).
`CONFIG_SWAP=y`, `CONFIG_PSI=y`, `CONFIG_COMPACTION=y`. **Not set,
and therefore not available:** `CONFIG_MEMCG`, `CONFIG_KSM`,
`CONFIG_TRANSPARENT_HUGEPAGE`, `CONFIG_ZRAM`, `CONFIG_ZSWAP`,
`CONFIG_CMA`. The knobs below are core VM sysctls — they exist
regardless of config. Nothing here assumes an option that is off.

| Knob | What it does | Starting value | How it is validated |
|---|---|---|---|
| `vm.swappiness` | Balance between reclaiming anonymous pages (swap) and file cache. Higher swaps idle apps earlier, keeps more file cache. | **60** (kernel default) | Sweep 30 / 60 / 100 on the G52 with the §13.3 workload; pick by retention + stall time + swap writes |
| `vm.vfs_cache_pressure` | How aggressively dentries/inodes are reclaimed. Higher frees RAM (less swap pressure) at the cost of re-reads. | **100** (default) | Sweep 50 / 100 / 200; watch relaunch latency vs swap writes |
| `vm.page-cluster` | Swap readahead: 0 = 1 page, 3 = 8 pages (default). Lower means less read amplification on random swap-in. | **3** (default) | Try 0 / 1 if resume latency shows readahead waste (compare `pswpin` pages vs pages actually touched) |
| `vm.min_free_kbytes` | Floor of free memory kswapd defends. | Kernel default to start | Raise only if allocation stalls appear under load (PSI `some`, §13.4) |
| `vm.watermark_scale_factor` | kswapd aggressiveness, as a percentage of memory. | **10** (default) | Raise only if kswapd lags behind allocation bursts |
| Swap priority (`swapon -p`) | Order when several swap devices exist. | Moot with one device | Matters only if the zram tier lands later (§6.1) |
| `blockdev --setra` on the swap device | Block readahead. Large values waste I/O on random 4K swap-in. | **16 sectors (8 KB)** to test, vs the 256-sector default | Measure resume latency at 16 vs 256 |
| dm-crypt sector size | 4096 B, already fixed in §4 (matches the flash page size). | Not a tunable | — |

**Not available, stated plainly:** per-app memory pressure
accounting needs `CONFIG_MEMCG` (not set) — app limits stay
`RLIMIT_AS` (§8); page merging needs `CONFIG_KSM` (not set — not
proposed); huge pages need `CONFIG_TRANSPARENT_HUGEPAGE` (not set —
swap granularity stays 4K pages). **Who owns the knobs:** the
memory service (`maze-eram`) writes the sysctls at boot from the
validated profile. Settings does **not** expose them — the profile
is validated per device (BSP may ship one), not user-tweaked.

### 13.3 Measurement protocol — how "real" is proven

- **Harness:** a scripted workload on the G52 (the validation rig):
  a fixed set of apps opened in a fixed order, backgrounded, then a
  memory-hungry foreground app opened. **A/B:** same device, same
  workload, eRAM OFF vs eRAM ON (each size under test, at least
  4 GB), 5 runs each; report mean + p95. The harness is a validation
  tool, not a shipped feature — it is built during Floor 4
  validation.
- **Metrics collected:** PSI memory `some`/`full` (avg10/60/300 —
  needs `CONFIG_PSI=y`, §13.4); `pswpin`/`pswpout` counts and rates
  (`/proc/vmstat`); `SwapTotal`/`SwapFree`/`SwapCached`
  (`/proc/meminfo`); kswapd CPU time; apps alive after the workload
  (count + list); cold-resume latency per app (tap to first frame,
  measured by the runtime harness); relaunch latency for the same
  apps with eRAM off; frame-over-budget % during resume bursts;
  swap writes per run (from `/proc/diskstats` for the eram device);
  battery drain over the run (secondary).
- **Where:** emulator first (virtio-blk disk, §14) for the
  mechanics — carve → reboot → `swapon` → synthetic pressure test
  with a memory allocator. The emulator proves the flow; **only the
  G52 proves the results**.
- **Pass bar:** the §13.1 targets. A size that fails them is not
  offered, whatever the menu says — the gate (§9) is storage, the
  pass bar is proof.

### 13.4 Instruments required — what must exist first

- **`CONFIG_PSI=y` (Floor 0 step 0.5) is REQUIRED, not optional.**
  Without PSI, stall time cannot be measured at all; the fallback
  (swap-in rates + resume latency) is weaker. PSI is the instrument
  for the swappiness value (§6) and for the §13.1 targets.
- **Frame-time source:** the compositor's frame log (Floor 5). Until
  it exists, resume latency + a dropped-frame counter from the
  runtime are the proxy for the jank criterion — this gap is stated
  here so it is not discovered later.
- **The harness itself** (§13.3): built during Floor 4 validation;
  the exact tool belongs to the validation team, not to any app.

## 14. Tower placement

| Part | Floor / step | Depends on |
|---|---|---|
| Kernel options: pin `CONFIG_SWAP=y` explicitly in `maze_defconfig` (effective today via the Kconfig default but not listed — pin it so a future Kconfig change cannot silently drop it); add `CONFIG_PSI=y` (required by the measurement section §13 — see §15 Q8) | Floor 0, new step **0.5** | Frozen baseline process: a defconfig change means a new kernel build — the next normal build is **#21** — with the full round (gate + stability + reproducibility) and a baseline re-freeze. No config change without it (`docs/KERNEL_STABLE.md`). |
| maze-init: read `/data/eram/config` at boot; rewrite the `eram` GPT entry for a pending resize (BLKPG DEL+ADD, before swap setup) and delete it on a pending deactivate; set up dm-crypt + `mkswap` + `swapon`. Recovery handoff only for the fallback (§3.3) | Floor 1 (maze-init) | 0.5 |
| `storaged` / `healthd`: swap readers (used/free/writes) + wear indicators (already listed as inputs in `docs/DEVICE_HEALTH.md` §4.1) | Floor 1 (daemons) | 0.5 |
| New service `maze-eram`: config, pending state, storage guard + gate (§9), live carve (GPT write + BLKPG ADD/DEL), wear guard, fallback handshake with Recovery | Floor 4, new step **4.9** | 0.5, Floor 1. Note: step 4.8 is proposed for the restore-points engine (`docs/FRAMEWORK_RESTORE_POINTS.md` §11); eRAM is 4.9 if 4.8 is taken — renumber if the order changes. |
| Base image: GPT manipulation capability (vendored `sgdisk`-equivalent or Maze-native `maze-part`) for the live carve and the Recovery fallback | Floor 1 (tooling) | Shared by `maze-eram` (§3.2) and Recovery (§3.3). |
| Recovery: the fallback offline resize (§3.3: GPT backup, `e2fsck` + `resize2fs`, pool creation) + eRAM status on the diagnostics screen | Floor 4, step 4.4 follow-up | 4.9. Recovery is the fallback flash path; the normal path is the live carve (§3.2). |
| SDK: read-only memory-info API (physical RAM, eRAM size/used). No app controls eRAM. | Floor 5, step 5.1 | Floor 4 gate |
| Settings › Performance › eRAM screen (new Performance sector) + Device Health display | Floor 6, step 6.1 | Floor 5 gate |
| Per-device partition map entry: `eram` pool = the device's classified maximum eRAM (formula, §2.1; BSP records P); `/user` must be ext4 and shrinkable for the fallback, else the fallback is refused (the live path needs only the pool) | Roof 7.3 / BSP | Per-device BSP data |

**Emulator validation:** the emulator has no block device today
(`/data`, `/user` are tmpfs — `docs/PARTITIONS.md`). The eRAM path
is validated by attaching a virtio-blk disk image to QEMU (a
`qemu-run.sh` flag) carrying a GPT with unallocated tail space, so
the full path — live carve (GPT write + BLKPG ADD) → reboot → init
→ dm-crypt → `mkswap` → `swapon` → memory-pressure test — runs in
the emulator. No loop devices: `CONFIG_BLK_DEV_LOOP`
is not set in the frozen kernel, and this design keeps it out.

## 15. Open questions for Lucas

| # | Question | Proposal in this design |
|---|---|---|
| Q1 | Size menu: 1, 2, 4, 6, 8, 12 GB, 16 GB maximum — confirm the menu? | As ordered 2026-12-06 10:43; offered per device (pool) and gated by storage (§9). |
| Q2 | Battery gate: now applies ONLY to the fallback offline resize (§3.3, §5.5) — confirm? The live path has no battery gate. | Yes — gate stays for the fallback only. |
| Q3 | Swappiness starting value: 60 (kernel default) or lower (e.g. 30) for less flash wear? | 60, measured on the G52 during validation (§13). |
| Q4 | zram as a future second tier (small zram first, eRAM second)? | Future, not now — single mechanism first. |
| Q5 | Factory reset: the `eram` entry is deleted, eRAM off, config wiped — but the pool remains as installed (it is unallocated space, not a partition)? | Yes — the entry is deleted, the pool remains as installed (§3.2). |
| Q6 | Wear-guard threshold: auto-deactivate eRAM when storage wear exceeds X%? | 80%. |
| Q7 | Emulator validation via an attached virtio-blk disk image — now also covering the live carve (GPT write + BLKPG ADD/DEL) and the fallback resize? | Yes, as specified in §14. |
| Q8 | Add `CONFIG_PSI=y` — now REQUIRED by the measurement section (§13), not just proposed? | Yes — PSI is the instrument for stall measurement. |
| Q9 | Factory default OFF — confirm? | Off, with the justification in §12. |
| Q10 | microSD as eRAM — never? | Never — internal UFS only (§3). |
| Q11 | eRAM status anywhere else (statusbar, drawer)? | No — Settings › Performance + Device Health only (§12). |
| Q12 | UFS version for the G52 — withdrawn 2026-12-06 (PHASE4.md's UFS 3.0 is the Galaxy S20, not the G52; no divergence). | UFS 2.2 for the G52, as used in this spec (§2). No action. |
| Q13 | Classification formula (§2.1): max eRAM = min(RAM, P% × storage), P = 5% default / 7.5% for some devices, offered maximum = smallest menu value ≥ the computed cap — confirm the formula, the proposed P assignment rule (7.5% only when 5% rounded up would still fall short of the device's RAM), and the rounding rule? (The 11:27 storage-only tier table is WITHDRAWN 2026-12-06 11:31.) | Formula + anchors as in §2.1 — the five anchors (4/64, 6/64, 12/256, 16/1TB, G52) are decided; the P assignment rule is a proposal. |
| Q14 | Live-carve pool: installer reserves unallocated tail space, pool = the device's classified maximum eRAM (formula, §2.1; BSP records P) — confirm? And for pool-less devices (pre-pool installs): one-time Recovery resize to create the pool, or eRAM unavailable? | Pool as specified (§3.1); one-time Recovery resize for pool-less devices (§3.3). |
| Q15 | Performance targets in §13.1 (retention ≥ 8 apps, resume p95 ≤ 500 ms, jank ≤ 5% frames over budget, swap writes ≤ 500 MB/day under the workload) — confirm the numbers, or change them? | As proposed — they are targets to be proven on the G52, not claims. |

## 16. Files and ownership

| File / area | Role |
|---|---|
| `docs/ERAM.md` (this document) | The design. Changes to eRAM are recorded here first. |
| `docs/PARTITIONS.md` | Partition map; the `eram` pool (§3.1) and entry (§3.2) are proposed here — the map itself is that document's owner's decision. |
| `docs/KERNEL_STABLE.md` | Frozen baseline; the eRAM defconfig change (step 0.5) goes through its freeze process. |
| `docs/FRAMEWORK_RESTORE_POINTS.md` | Cross-reference: restore-points quota (§4.5, user-adjustable to 5%) and the full-storage update block (§4.5, §9). The pre-change restore point before a resize is that engine's pre-change snapshot. |
| `docs/DEVICE_HEALTH.md` | Memory/storage readers (§3) and wear indicators (§4.1) — the sources the wear guard and the displays use. |
| `docs/RECOVERY.md` | The fallback resize flow lives in Recovery (4.4 follow-up); the live carve is `maze-eram`'s (§3.2). |
| `docs/SYSTEM_REPAIR.md` | Severity levels; a runtime swap-device I/O error is level 2 (§11). |
| `docs/BUILD_PLAN.md` | Tower placement (§14); the eRAM steps are proposed here, not yet in the plan. |
| `kernel/configs/maze_defconfig` | Pin `CONFIG_SWAP=y` (and `CONFIG_PSI=y` — required by §13, see §15 Q8) — Floor 0 step 0.5, build #21. |
| `/data/eram/config` | The config file (0600, root-only) — §5.1. |
