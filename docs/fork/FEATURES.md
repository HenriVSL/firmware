# Fork features in 0.26.0-6HL-9

What `oh6hl-main` (tag `v0.26.0-6HL-9`, fe0dfdca) has that upstream
`main` (0.26.0, ddc36f69) does not. Compare `inventory/0.26.0-6HL-9.txt`
with `inventory/upstream-0.26.0.txt`. Menu paths give the row numbers:
on a list, keys 1-9 open the row at that place.

Preferences: DeltaMM's `DMMR` record in the codeplug (0x0081E000, 128
bytes; `docs/settings-storage.md`). "Record byte" counts from the start
of the record (field byte + 6). Upstream main uses record bytes 6-13;
the pull request stack adds 14-19; the fork's own area is 70-85.

| Feature | Branch | Upstream PR | First build |
| --- | --- | --- | --- |
| Microphone gain in dB | `feat/mic-gain-db` (in `feat/offset-numeric-0.26`) | #50 draft | 0.24.0-6HL-2 (codeplug levels); dB in the menu 0.24.0-6HL-7 |
| Frequency offset | `feat/frequency-offset` → `feat/offset-numeric(-0.26)` | none yet (stacked on #50) | 0.20.3-6HL-1 (±5 kHz); 62.5 Hz steps 0.24.0-6HL-7 |
| +2 kHz default offset | `fork/offset-2khz` | never | 0.20.3-6HL-1 |
| Loader with trial and rollback | `feat/loader` → `feat/web-loader` | #51 open | 0.24.0-6HL-5 |
| SCT3258 boot slot | `feat/web-boot-slot` → `feat/web-loader` | #91 open | 0.26.0-6HL-9 |
| APRS (#21): beacons with channel access, APRS mode, MCU decoding | `aprs` | #21 draft | beacons 0.18.0-6HL-6; this form 0.26.0-6HL-9 |
| Activity pages and transmit screen | `feat/activity` | none (fork) | 0.20.3-6HL-9 (P2); Tools > Activity 0.24.0-6HL-7 |
| Clock in UTC, clock calibration | `feat/clock-cal` | #20 draft (`rtc-cal`, older form) | 0.18.0-6HL-6 (calibration); UTC 0.20.3-6HL-9 |
| Codeplug editor on the radio | `feat/plug-editor` | none (fork) | 0.20.3-6HL-13 (trial) |
| Test tools and radio test runner | `feat/test-tools` | none (fork) | 0.20.3-6HL-17 (trial) |
| Fork preference fields | `feat/fork-prefs` | never | 0.24.0-6HL-7 |
| APRS glue (beacons in the activity log, no packet on the transmit screen) | `feat/fork-aprs-glue`, `feat/fork-aprs-glue-activity` | never | 0.26.0-6HL-9 |
| Fork release number, notes and docs | `fork/base2` | never | 0.24.0-6HL-7 (numbering since 0.18.0-6HL-1) |

## Microphone gain

The voice level sent, separately for DMR and FM, in dB, or the
codeplug's own level.

- Radio: Menu > Settings > Audio (6.2): DMR mic gain (6.2.1, 0-30 dB or
  Codeplug), FM mic gain (6.2.2, 0-24 dB or Codeplug). Used from the next
  call.
- Console: `mic gain` (report), `mic gain dmr <0-30>|codeplug`,
  `mic gain fm <0-24>|codeplug` (kept).
- Kept: record bytes 14 (DMR) and 15 (FM); 0xFF = the codeplug's.
- Checklist `docs/hw-tests/mic-gain.md`.

## Frequency offset

Shifts every receive and transmit frequency, for a radio whose reference
has drifted (this one is about 2 kHz off; nothing it sent on DMR decoded
without it).

- Radio: Menu > Settings > Radio > Freq offset (6.3.1): -5 to +5 kHz in
  62.5 Hz steps (the RDA1846's), Up and Down 500 Hz; the value is tried
  while chosen, Menu keeps it, Exit puts the old one back.
- Console: `fm offset <+-Hz>`, `fm status` shows `offset +2000 Hz`.
- Kept: record bytes 16-17, signed little-endian Hz. With no record the
  fork's default applies (next section).
- Docs `docs/frequency-offset.md`, checklist `frequency-offset.md`.

## +2 kHz default offset (removed in 0.26.0-6HL-11)

`fork/offset-2khz` made +2000 Hz the default offset for Henri's radio. It
was reverted on `oh6hl-main` in 6HL-11 (25a33ccc), so builds fit any radio
(default 0 Hz); Henri's radio keeps +2000 Hz in its preferences record,
set with the web codeplug editor (Radio tab) or Menu > Settings > Radio >
Frequency offset.

## Loader and SCT3258 boot slot

DeltaMM's own second-stage loader: the app runs from slot A, an update
goes to slot B over USB, starts on trial (3 starts), is confirmed or
falls back; rollback swaps back. The boot slot keeps the SCT3258 boot
program in a slot of the image that can ship empty and is filled on the
PC from the user's factory file.

- PC: `dmm-radio info`, `update <slot.bin> --try`, `confirm`,
  `rollback`, `prepare --loader`, `fill-boot <image> <factory .CDD> <out>`;
  the web flasher (`web-cps-flasher/`) uses the same protocol.
- Radio: power on holding **PTT + PF1** to stay in the loader.
- Console: `loader`, `loader rollback`, `loader confirm`, `loader status`.
- Kept: the loader's boot record (not the preferences record).
- Docs `docs/loader.md`, `docs/sct3258-boot-slot.md`; checklist `loader.md`.

## APRS (pull request #21)

Position beacons (AFSK on the beep pin) and APRS mode, which holds the
receiver on the codeplug's APRS frequency and decodes packets on the MCU.

- Radio: Menu > APRS (4): APRS mode (4.1, On/Off), Send now (4.2), Auto
  send (4.3, the codeplug's interval), Heard (4.4: stations newest first,
  Menu opens one; Up/Down step stations on its screen).
  Settings > APRS (6.7): Send power (kept in the codeplug), Hear packets
  (packets on the speaker in APRS mode).
- In APRS mode the home screen shows the last station heard, `STN` and
  `PKT` counts and the next beacon; hint `Menu  P2 Heard  PTT Beacon`.
  Menu opens Menu > APRS; P2, Up, Down and the knob open the Heard list;
  PTT sends one beacon; P1, #, digits are refused ("In APRS mode").
- Beacons wait for a free channel (dropped after 30 s busy, on PTT or a
  channel change), go out simplex, from another channel the radio goes
  there and back.
- Console: `aprs`, `aprs send [here]`, `aprs every <s>` (0 off),
  `aprs lead <ms>`, `aprs level <%>`, `aprs mode on|off`, `aprs rx`,
  `aprs rx decode on|off|any`, `aprs rx repair on|off`.
- Kept: record bytes 18 (mode) and 19 (hear packets); interval and power
  in the codeplug's APRS settings.
- Docs: `docs/dedicated-modes.md`, checklist `aprs.md`. Host tool
  `tools/afsk_decode` decodes a WAV recording.

## Activity pages and transmit screen

The "status page": two pages of what happened lately, newest first,
eight rows each, kept until a restart.

- Calls: `RX <caller> TG<n> <s>s` for DMR calls heard, `TX TG<n>` /
  `TX FM <MHz>` for the user's own.
- System: `ROAM repeater <n>` (roaming moved), `ROAM repeater <n> lost`
  (the one in use), `APRS beacon sent`, `GPS fix` (after ten minutes or
  more without one).
- Radio: Menu > Tools > Activity (7.2); Up, Down or the knob turn the
  page; Exit or Menu back to the menu. In 6HL-9 no key opens them from
  the home screen (P2 is being restored on `feat/activity`, see
  `LOST-IN-6HL-9.md`).
- During the user's own call or FM transmission the home screen gives
  way to the transmit screen (`TRANSMITTING`, name, TG, running time).
- No preference. Checklist `activity.md`.

## Clock in UTC and clock calibration

- Radio: Menu > Settings > Clock (6.6): Shown as (6.6.2) Local or UTC
  (UTC with a `Z` on the home screen); Calibrate (6.6.3) 30 min, 60 min
  or Stop: times the real-time clock against GPS and corrects its rate
  (notices `Clock calibrated`, `Too few fixes`, `Switch GPS on`).
- Console: `time`, `time set YYYY-MM-DD HH:MM:SS` (UTC), `time cal <min>`
  (0 stops), `time cal reset`.
- Kept: Shown as in record byte 70 (fork field 64); the rate correction
  survives a restart (`rtc-calibration.md` step 2.6).
- Checklist `rtc-calibration.md`.

## Codeplug editor

Every record and value of the codeplug edited on the radio.

- Radio: Menu > Tools > Codeplug (7.1): Channels, Zones, Contacts, RX
  groups, Repeaters, Roam zones, Radio IDs, Settings, More settings,
  APRS, APRS text (7.1.1-7.1.11). Keypad text entry; saving writes the
  codeplug and restarts the radio.
- Console: `plug peek <addr> [count]`, `plug poke <addr> <byte>...`,
  `prog watch on|off` (log the bytes each PC write changes).
- Checklist `plug-editor.md`.

## Test tools

- Console: `key <name> [long]`, `knob <steps>`, `screen shot|text|on|off|watch <s>`
  (the screen's drawing streamed to the log; `tools/screen_picture`
  turns it into pictures); the simulator takes console commands on
  standard input.
- `tools/radio_test/radio_test.py`: runs the hardware checklists on the
  radio or the headless simulator through the console.

## Fork preference fields

The fork's area in the `DMMR` record: field bytes 64-79 (record 70-85),
far past the shared fields. Used: 64 clock in UTC. 65-67 held APRS
receive, packets heard and the mode up to 6HL-8 and are left unused.

## APRS glue

- `feat/fork-aprs-glue` (on `aprs`): the APRS preferences test expects
  the fork's record length; names the gain/offset bytes; each beacon sent
  is logged on the System page.
- `feat/fork-aprs-glue-activity` (on `feat/activity`): a packet sent by
  the radio itself is not shown on the transmit screen nor logged as a
  call.

## fork/base2

`DMM_FORK_RELEASE` in `CMakeLists.txt` (version `<upstream>-6HL-<N>`),
AGENTS.md fork notes, `docs/roaming.md`, `docs/update-mode.md`, the
`docs/hw-tests/v<ver>-6HL-<N>.md` try lists, and these records.

## Henri's features merged upstream

| PR | Branch | What |
| --- | --- | --- |
| #17 | `small-fixes` | Host build with GCC 16, simulated key order, contributors |
| #18 | `flasher` | Flashing through the bootloader's update mode (`dmm-radio flash`) |
| #19 | `gps` | GPS receiver, its clock and power saving |
| #22 | `cps` | Codeplug read and write with codeplug tools over the data port |
| #31 | `roaming` | Basic DMR roaming |
| #32 | `beacon-roaming` | Roaming on repeater beacons |
| #36 | `sim-led-order` | Fix the flaky sim-boots test |
| #37 | `contact-id-table` | Contact names from the D878UVII's ID table |
| #39 | `ci-warnings` | CI fails on compiler warnings |
| #45 | `feat/ui-stack` | Larger ui task stack |
| #46 | `feat/write-stall` | Watchdog stall record, paced codeplug writes |
| #47 | `feat/settings-store` | Settings changed on the radio kept in the codeplug |
| #48 | `feat/menu` | Menu grouped by use, large value screens, about panel |
| #49 | `feat/home-screen` | Configurable home screen |

Open: #21 APRS (draft), #20 clock calibration (draft), #50 microphone
gain (draft), #51 loader, #91 boot slot.
