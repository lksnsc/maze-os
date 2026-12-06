# Maze HAL — Hardware Abstraction Layer

## What it is

The HAL is the translator between the system and the hardware. Each
piece of hardware has a fixed contract (a C header); each SoC
delivers a plugin that fulfills it. The system never talks to a
driver directly — only to the contract.

## Virgin-port rule

Maze is built virgin: a generic core with no device focus. HAL
contracts are GENERIC interfaces. Per-SoC plugins come later as
BSPs (Roof step 7.3). No device-specific code, no vendor blob, and
no G52-specific code anywhere in the HAL. The Moto G52 is the
reference/validation device only, never the design target. The
`virtio` plugin exists for the emulator only.

## Contracts

### Core — `maze_hal.h` (v1.0)

Lifecycle (`maze_hal_init`, `maze_hal_shutdown`, `maze_hal_get_info`),
display (`maze_hal_display_get`, `set_brightness`), minimal audio
(`set_volume`, `mute`), power (`maze_hal_power_get`), storage
health. Result codes: `MAZE_HAL_OK`, `NOT_SUPPORTED`, `NO_DEVICE`,
`PERMISSION`, `IO`.

### v1.1 — five new contracts (api 2)

| Contract | Header | What it covers |
|---|---|---|
| Camera | `maze_hal_camera.h` | Enumerate cameras, open a session, capture a frame, controls (focus, zoom, exposure, flash, OIS). Formats: YUV420, NV12, JPEG, RAW. Lens selection (main / ultrawide / telephoto / macro / depth), autofocus type (contrast / PDAF / laser). |
| Sensors | `maze_hal_sensors.h` | Accelerometer, gyroscope, magnetometer, light, proximity, pressure, temperature, humidity, step counter, rotation vector, Hall, gesture, heart rate, SpO2, SAR. Enable at a rate, read one sample. |
| Audio | `maze_hal_audio.h` | Enumerate playback/capture devices, open a stream, read/write frames, set the route (speaker, earpiece, headset, bluetooth). Audio routing goes through PipeWire. |
| NFC | `maze_hal_nfc.h` | Controller presence, enable/disable, tag poll, raw transceive, NDEF read/write. Payments and identity only through the Maze Security route. |
| USB | `maze_hal_usb.h` | Subsystem availability, enumerate devices (bus/address/VID/PID/class), open, control and bulk transfers. Implemented over libusb (LGPL-2.1, separate dynamically linked library). |

### v1.1 extension — 21 more contracts (api 2, `docs/HARDWARE_COMPONENTS.md`)

Every hardware component type used in smartphones today has a
contract, or an explicit row saying why it does not. Each contract
reports absence gracefully: a device without the hardware reports
`NO_DEVICE` (count 0), never an error.

| Contract | Header | What it covers |
|---|---|---|
| GPU | `maze_hal_gpu.h` | Context, command submission, fences. The display stack (Mesa + DRM/KMS) sits on top; vendor blobs in the BSP. |
| NPU | `maze_hal_npu.h` | Model load, inference, quantisation (int8 / fp16 / fp32). Runs on-device only. |
| DSP | `maze_hal_dsp.h` | Audio offload, sensor hub, compute tasks. |
| ISP | `maze_hal_isp.h` | Raw pipeline, demosaic, noise reduction, HDR. The camera contract depends on it. |
| Video | `maze_hal_video.h` | H.264 / H.265 / VP9 / AV1 encode and decode (VPU). |
| Storage | `maze_hal_storage.h` | Removable storage (microSD): insert/remove, mount, capacity. Internal storage is a kernel block device. |
| Display | `maze_hal_display.h` | Mode set, refresh rate, HDR, always-on display, brightness (moved here from `maze_hal.h`), USB-C DisplayPort alt mode. The compositor (DRM/KMS + Mesa) renders on top. |
| Touch | `maze_hal_touch.h` | Touch points with pressure, driver-level state. Gesture recognition is a service on top. Panel variant (Synaptics / Goodix / Focaltech) is selected by the BSP. |
| Biometrics | `maze_hal_biometrics.h` | Fingerprint enrol/match, face enrol/match. Templates live in `/secure` only; matching is a kernel authentication, never a screen claim. |
| Wi-Fi | `maze_hal_wifi.h` | Scan, associate, access point, power save. The userspace side (wpa_supplicant) runs in the network service. |
| Bluetooth | `maze_hal_bluetooth.h` | Scan, pair, connect, advertise, A2DP, LE audio, HFP. |
| UWB | `maze_hal_uwb.h` | Precise ranging and direction. Absent on most devices — reports absence. |
| GNSS | `maze_hal_gnss.h` | Raw position fixes only. The location service (`maze_location`, Floor 4) sits on top. |
| FM | `maze_hal_fm.h` | FM radio receiver: tune, seek, RSSI. Audio goes through the audio HAL. |
| IR | `maze_hal_ir.h` | IR blaster: raw pattern transmit. |
| Haptics | `maze_hal_haptics.h` | Vibration motor: named waveforms, patterns, intensity. |
| Power | `maze_hal_power.h` | Battery level, state, health, temperature, estimated time; charger type, wattage, USB-PD; wired fast charge and wireless Qi (reports absence where the hardware lacks it). The statusbar battery popover reads it. |
| Thermal | `maze_hal_thermal.h` | Temperature sensors, throttle states, cooling policy. |
| Stylus | `maze_hal_stylus.h` | Pressure, tilt, hover, button. |
| Secure element | `maze_hal_secure_element.h` | Key storage, applet access (eSE / TEE / keystore). Absent on most devices — Maze falls back to `/secure` (documented honest limit: no hardware root of trust, no attestation). |
| LED | `maze_hal_led.h` | Notification LED: colour, blink pattern. |

Two contracts were extended to match the inventory: the sensors
contract gained Hall, gesture, heart rate, SpO2 and SAR types; the
camera contract gained lens selection (main / ultrawide / telephoto /
macro / depth), autofocus type (contrast / PDAF / laser) and an OIS
control.

### v1.1 second extension — gamer / foldables / tablets (api 2, `docs/HARDWARE_COMPONENTS.md`)

Four new contracts, plus extensions to four existing ones. Each
contract reports absence gracefully: a device without the hardware
reports `NO_DEVICE` (count 0), never an error.

| Contract | Header | What it covers |
|---|---|---|
| Cooling fan | `maze_hal_cooling.h` | Active cooling fan (gamer phones): fan speed, modes (off / auto / performance), temperature-linked control. Absent on fan-less devices. |
| Shoulder triggers | `maze_hal_triggers.h` | Gamer shoulder triggers: pressure levels, ultrasonic touch detection. Raw state only; per-game mapping lives in the game or the system service. Absent on non-gamer devices. |
| Hinge | `maze_hal_hinge.h` | Foldable hinge angle sensor: fold angle (0 closed, 180 flat) and open / half-open / closed / flat states. Drives UI continuity and the cover display; the fold state service (Floor 4) sits on top. |
| Accessory connector | `maze_hal_accessory.h` | Tablet keyboard connector (pogo pins / Smart Connector): attach/detach, charging through the connector. |
| LED (extended) | `maze_hal_led.h` | Custom RGB LEDs on top of the notification LED: individually addressable zones (logo, strips), colours, brightness, patterns, per-app control. Which app may drive a zone is decided by the Permission Manager. |
| Display (extended) | `maze_hal_display.h` | Foldable inner display and cover display: fold info (foldable, cover present, angle, crease handling). Large tablet displays use the same contract with larger modes; multi-window density is a framework concern, not a HAL one. |
| Power (extended) | `maze_hal_power.h` | Dual battery: per-cell level, health, temperature, state and design capacity. Large tablet batteries use the same contract with a larger capacity value. |
| Stylus (extended) | `maze_hal_stylus.h` | Tablet stylus slot: docked / charging state, separate from stylus presence. |

No new header for the remaining second-extension rows: 5G antennas
of all types (sub-6, mmWave, MIMO 4x4, arrays, beamforming) and
satellite antennas are BSP data (RF front-end, antenna tuning and
selection are vendor-specific) controlled by the modem service
(Floor 4); action / assistant / camera-shutter buttons and the
gaming mode switch are kernel input events (same layer as the
power, volume and mute inputs — verified against the kernel input
subsystem); fold state / continuity is a system service (Floor 4);
tablet sensors, camera and audio use the same contracts as phones.

## Permission rule

No contract allows direct access without the Permission Manager.
Camera, microphone capture, sensors, NFC and USB are all
permission-gated; the HAL describes the hardware interface, the
Permission Manager decides who may use it. NFC additionally passes
through the Maze Security route (Floor 4).

## Security hooks (C3 — Floor 4 step 4.5)

The security-routed HAL operations consult the Maze Security route
and the **kernel decides**. The HAL never decides locally, never
exposes `/secure`, never caches a grant. Contract:
`platform/hal/include/maze_hal_security.h`, implementation
`platform/hal/security/maze_hal_security.c` (reuses the C1 route
client in `platform/security/maze_sec2.c`).

### Hook points

| Contract | Gated operations (kernel grant required) | Route action |
|---|---|---|
| Biometrics | `enroll`, `match`, `delete`, `delete_all` | `hal_biometrics` |
| NFC | `transceive` (payment/identity APDU exchange) | `hal_nfc_payment` |
| NFC | `write_ndef` (identity/payment data onto a tag) | `hal_nfc_identity` |
| Secure element | `store_key`, `load_key`, `delete_key` | `hal_se_key` |
| Secure element | `sign` | `hal_se_sign` |

The gate runs inside the plugin function, after argument
validation (`ERR_IO` is preserved) and **before** any hardware
probe or access — so an ungated call is denied (`PERMISSION`) even
when the hardware is absent, and a granted call reaches the
hardware path (which honestly reports `NO_DEVICE` in the emulator:
no biometric sensor, no NFC controller, no secure element).
Enumeration stays ungated: `count` / `info` / `is_present` reveal
no template, key, or payment data and perform no sensitive action.
NFC `enable` / `disable` / `poll` / `read_ndef` are likewise
ungated at this layer — they move no payment or identity data;
they stay permission-gated through the Permission Manager like any
other NFC use.

### How a grant reaches the HAL

A privileged service holds a kernel elevation token for the
operation's route action (issued via `/proc/maze/security/elevate`;
the C5 service issues these as `request_grant` tokens when it
lands) and calls the `_gated` wrapper (`maze_hal_bio_match_gated`,
`maze_hal_nfc_transceive_gated`, `maze_hal_se_sign_gated`, …),
passing the token id. The wrapper hands the token to the gate for
exactly one evaluation and clears it before returning; the gate
re-asks the kernel (`maze_route_check`) on every call. A raw
contract call without a wrapper finds no token and is denied —
fail closed. Tokens are bound to uid + action by the kernel; a
token for the wrong action, an unknown id, or an expired token is
denied.

Deny cases, all `PERMISSION` + audited: no grant, route denies,
route unavailable (fail closed — the frozen kernel has no route
yet on hosts without it), `/secure` sealed. The seal signal is the
marker file `/secure/.sealed`, created by the sealer
(maze-securityd self-defense / Recovery — C4/C5 work); C3 only
honors it, and a seal beats a valid grant. `MAZE_HAL_SEAL_PATH`
overrides the marker path (host tests only).

### Audit

Every decision writes a record into the C2 hash-chained audit log
(`/secure/audit.log`, AUDIT2): `hal-allow <op>` and
`hal-deny <op> <reason>` (`no-grant`, `route-deny`,
`route-unavailable`, `sealed`). An allow whose audit record cannot
be written is denied — an unaudited grant is not a grant
(`docs/MAZE_SECURITY_SERVICE.md` §9).

### Tests

- `maze-hal-sec-test` (`platform/hal/virtio/maze_hal_sec_test.c`,
  guest via `maze.security=c3`, host via
  `tests/maze-security-c3-host.sh`): no-grant denies, sealed
  denies, route-unavailable fail-closed, guest allow paths with
  real kernel tokens (valid → `NO_DEVICE`), wrong-action / unknown
  / expired denies, seal-overrides-grant, audit chain verification.
  Guest gate: `tests/maze-security-c3.sh` (C3 + C1 + Phase 3
  regressions), log `out/maze-security-c3.log`.
- `maze-hal-v11 selftest` asserts the new contract for the gated
  ops (ungated → `PERMISSION`); the allow path is the C3 test's job.

### Honest limits

- No biometric sensor, NFC controller, or secure element exists in
  the emulator, so the allow path is proven only up to the hardware
  boundary (`NO_DEVICE` after the gate passes); the real data path
  belongs to the SoC plugin (BSP), which must call the same gate.
- The C5 service does not exist yet, so tokens are elevated
  directly against the kernel route in the test; the service's
  closed `action_type` set (`docs/MAZE_SECURITY_SERVICE.md` §4.1)
  gains the `hal_*` actions when it lands.
- The sealer that creates `/secure/.sealed` (maze-securityd
  self-defense / Recovery) is C4/C5 work; until then the seal path
  is exercised by the test creating the marker, as the sealer would.

## Honest absence

A plugin reports the hardware it can see; absence is reported as
`NO_DEVICE` or `NOT_SUPPORTED`, never invented. The emulator has
no camera, no IIO sensors, no sound hardware and no NFC
controller, so the virtio plugin reports all four as absent. The
frozen kernel has no USB subsystem (`CONFIG_USB` is not set), so
USB is reported as unavailable in the emulator as well — enabling
it is a Floor 0 step (defconfig change + rebuild + re-freeze), not
a HAL step. The emulator likewise has no GPU (unless
`MAZE_QEMU_GPU=1`), no NPU, DSP, ISP, VPU, microSD slot, touch
panel, biometric sensor, Wi-Fi, Bluetooth, UWB, GNSS, FM, IR,
haptics motor, battery, thermal sensor, stylus, secure element,
LED, cooling fan, shoulder triggers, hinge sensor or accessory
connector — all 21 extension contracts and all 4 second-extension
contracts report absence in the guest, and that absence is a
passing result. The foldable display reports a rigid panel
(foldable 0, angle 180); the power contract reports zero battery
cells; the stylus slot reports absence — all valid results.

## Plugins

| Plugin | Location | Notes |
|---|---|---|
| virtio (emulator) | `platform/hal/virtio/` | Probes real `/dev` and `/sys` nodes; `maze-hal-virtio` (selftest/info) and `maze-hal-v11` (v1.1 self-test). |
| Per-SoC plugins | `platform/hal/<soc>/` (future, BSP) | Qualcomm, Exynos, MediaTek, Kirin, UNISOC. One plugin per SoC, fulfilling the same contracts. |

## Display and audio stacks (Floor 2, step 2.3)

- Display: DRM/KMS via libdrm (vendored) + Mesa (MIT, vendored).
  The compositor renders through `/dev/dri/card0` (virtio-gpu in
  the emulator). No direct framebuffer access by apps.
- Audio: PipeWire (MIT, vendored). The daemon routes streams to a
  null sink in the emulator (the frozen kernel has no sound
  drivers); real audio hardware is a BSP concern.

## Tests

- `maze-hal-v11 selftest` — one PASS/FAIL line per contract: the 5
  v1.1 contracts plus the 21 extension contracts plus the 4
  second-extension contracts (30 headers total). Run in the guest
  with `maze.floor2=2.2` (see `tests/floor2-2.2-hal.sh`,
  `tests/floor2-2.2b-hal.sh` and `tests/floor2-2.2c-hal.sh`). Host
  build of the same binary proves the probe logic on real hardware.
- `maze-hal-virtio selftest` — the v1.0 plugin self-test (still
  used by the Phase 3 drivers test).
