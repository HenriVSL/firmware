# Changes per build

Newest first. Version line `DeltaMM <upstream>-6HL-<N>`. Each build's
try list is `docs/hw-tests/v<ver>-6HL-<N>.md` (on `fork/base2` since
6HL-7); image folders and their `TRY.md` are outside the repository
(`builds/<version>/`). Inventories: `inventory/<version>.txt`.

| Build | Date | Commit | Base |
| --- | --- | --- | --- |
| 0.26.0-6HL-11 | 2026-12-12, first public release | tag `v0.26.0-6HL-11` | upstream 0.26.0 |
| 0.26.0-6HL-10 | 2026-12-12, on the radio, confirmed | 24bd57fe (tag `v0.26.0-6HL-10`) | upstream 0.26.0 |
| 0.26.0-6HL-9 | 2026-12-10, on the radio 2026-12-12 | fe0dfdca (tag `v0.26.0-6HL-9`) | upstream 0.26.0 |
| 0.25.0-6HL-8 | 2026-11-16 | 596f35aa, tag `v0.25.0-6HL-8` (image built at f5239d77, tag `v0.25.0-6HL-8-image`; tagged 2026-12-12) | upstream 0.25.0 (5dec1c0e) |
| 0.25.0-6HL-7-pr56 | 2026-11-07 | `test/oh6hl-pr56` 1886e94d | 0.25.0 + PR #56 |
| 0.24.0-6HL-7 | 2026-11-03 | 56e084b7 (tag `v0.24.0-6HL-7`) | upstream 0.24.0 |
| 0.24.0-6HL-1 … 6HL-6 | 2026-11-01 | 6HL-6: 78c6e5ec (tag `v0.24.0-6HL-6`); 6HL-5: d0dddd98 (`archive/oh6hl-main-2026-11-03`) | `fork/base` on 0.24.0 |
| 0.20.3-6HL-13 … 25 (trials) | 2026-10-30/31 | `trial` (6HL-25: `archive/trial-6HL-25` 81fcea8c) | 0.20.3 |
| 0.20.3-6HL-1 … 11 | 2026-10-29 | tags `v0.20.3-6HL-1,2,6,7,9,10,11` | 0.20.3 |
| 0.18.0-6HL-1 … 6 | 2026-10-26/28 | tags `v0.18.0-6HL-1` … `6` | 0.18.0 |

Not fork releases: `review-1` … `review-7`, `review-aprs` (upstream
review images, version without -6HL), `0.22.0-PR-1` … `5` (previews of
upstream with the open PRs, branch `pr-preview`), `rtty-2`/`rtty-3`
(0.24.0-6HL-6-rtty, `feat/rtty` on 6HL-6), `mem-diet`, `loader-test`.

## 0.26.0-6HL-11

6HL-10 without `fork/offset-2khz` (reverted on `oh6hl-main`): the default
frequency offset is 0 Hz again; Henri's radio keeps +2000 Hz in its
preferences record (set with the web codeplug editor). The first build
published as a GitHub release of HenriVSL/firmware, boot slot empty, with
DeltaMM's loader files, so the web flasher offers it for Install and
Update. Try list `docs/hw-tests/v0.26.0-6HL-11.md`.

## 0.26.0-6HL-10

The first build under the new model (`oh6hl-main` as a normal branch,
`README.md`). 6HL-9 plus one restored feature:

- **Home P2 opens the activity pages again** (calls, system), as up to
  0.24.0-6HL-6; the hint reads `P2 Log`. Exit or P2 goes back home; from
  Tools > Activity, Exit goes back to the menu (the 6HL-8 behaviour of the
  dropped b3b3cbdd). P2 no longer opens the Channel menu (still under
  Menu > Channel). From `feat/activity` 2e32a15c.
- Inventory diff against 6HL-9: only the hint text, the home P2 key and
  the keys on the activity pages changed.
- Try list: `docs/hw-tests/v0.26.0-6HL-10.md`. These records joined
  `oh6hl-main` in the same build.

## 0.26.0-6HL-9

Built from `branches.txt`: `fork/base2`, upstream main 0.26.0 (home
screen #49 now upstream), `feat/offset-numeric-0.26` (mic gain #50 and
the frequency offset, merged with 0.26.0), `feat/web-loader` (loader #51
+ boot slot #91), `aprs` (#21), `feat/test-tools`, `fork/offset-2khz`,
`feat/fork-prefs`, `feat/activity`, `feat/clock-cal`, `feat/plug-editor`,
`feat/fork-aprs-glue`, `feat/fork-aprs-glue-activity`.
Left out against 6HL-8: `feat/aprs-board`, `feat/aprs-probe`,
`feat/aprs-mcu-rx`, `feat/aprs-rx-mode` (the fork's APRS chain);
`feat/loader` and `feat/write-stall` (now inside `feat/web-loader` and
upstream).

Changed on the radio (details and what went: `LOST-IN-6HL-9.md`):

- APRS is #21's: decoding on the MCU only, only in APRS mode (`aprs rx
  decode on|off|any`); no BT+APRS board receive, no `aprs board`, no
  `audio probe`; Settings > APRS > Receive removed (Settings > APRS:
  Send power, Hear packets).
- Beacons with channel access: wait for a free channel (dropped after
  30 s busy, on PTT or channel change), simplex, from another channel
  the radio goes there and back. Menu > APRS: APRS mode, Send now, Auto
  send (the codeplug's interval), Heard. Send power kept in the codeplug.
- APRS home screen of #21: last station, `STN`/`PKT`, next beacon; hint
  `Menu  P2 Heard  PTT Beacon`; P2, Up, Down, knob open the Heard list
  (a list screen; Exit goes back where it came from).
- Activity pages: two (Calls, System); the APRS heard page is gone from
  them; reached only from Menu > Tools > Activity; Exit/Menu back to the
  menu. A beacon is logged as `APRS beacon sent` and is not shown as the
  user's call on the transmit screen.
- Loader images keep the SCT3258 boot program in a slot that can ship
  empty; `dmm-radio prepare --loader` / `fill-boot` fill it, `update`
  warns about an empty one.
- Preferences: APRS mode and Hear packets moved to shared record bytes
  18/19; fork bytes 71-73 unused (a 6HL-8 record starts with APRS mode
  off, packets quiet). Since 2026-12-12 the record holds +2000 Hz.
- Same as 6HL-8: menu places (top Channel 1 … Tools 7), home screen,
  roaming, mic gain, offset, clock, codeplug editor, test tools.

## 0.25.0-6HL-8

Upstream 0.25.0 with the second menu review round (#48 as merged) and
the stack on it. Roaming group: Automatic (the codeplug's Auto Roaming,
no session On/Off any more), Status names repeaters and says why a
channel does not roam, Roam zone. GPS group: Enabled, Status,
Satellites. Display: Help text. Settings: Home screen, Audio, Radio,
Keys, Battery, Clock, APRS. Home screen Up/Down row (Zone, Channel,
Off); Simple preset; None next to power; smaller battery icon; `RX ONLY`
alone; `# MEM` hint in the VFO. Keys 1-9 open list rows. Values tried
while chosen. Squelch type Carrier, CTCSS/DCS. Tools: Codeplug,
Activity, Log, Version (key test only in debug builds). Activity logs
`ROAM repeater <n> lost`. Upstream since: listen-first roaming, DCS
fixes, DMR receive work, write stall. The record layout moved one byte
against pr56: offset, gains, help text and Up/Down had to be set again.

## 0.25.0-6HL-7-pr56

Field test of upstream PR #56 (listen-first roaming) on the fork line,
with the +2 kHz offset; Roaming On + Roam zone kept.

## 0.24.0-6HL-7

First build generated by `scripts/rebuild-oh6hl.sh` from `fork/base2`
and the PR stack (#46-#50, frequency offset, loader) plus the fork
features (`feat/fork-prefs`, `feat/activity`, `feat/clock-cal`,
`feat/plug-editor`, the APRS chain). Menu as upstream's #48: Display at
the top; Settings: Home screen, Audio (mic gain in dB), Radio (offset in
62.5 Hz steps), Keys & battery, Clock (Shown as, Calibrate 30/60 min,
Stop), GPS, APRS; Tools: Codeplug, Activity, Log, Key test, Version.
**Home P2 became the Channel group; the activity pages moved to Tools >
Activity** (APRS mode P2 still opened them). Roaming On/Off kept. The
`DMMP` record was replaced by `DMMR` (fork fields from byte 64): every
preference reset once.

## 0.24.0-6HL-1 … 6HL-6 (`fork/base`)

`fork/base` on upstream 0.24.0 (roaming, beacon roaming, contact ID
table, CI merged upstream), built with `feat/aprs-adc-probe`,
`feat/mic-gain`, `feat/aprs-rx`, `feat/aprs-mode`, `feat/loader`.
6HL-2: APRS receive diagnostics, microphone gain. 6HL-3: APRS decoded on
the MCU. 6HL-4: APRS mode. 6HL-5: the second-stage loader. 6HL-6: APRS
mode polish. Own menu (Channel, Roaming, GPS, APRS, Settings, Tools),
home P2 = activity pages (Calls, System, APRS heard), `DMMP` record.

## 0.20.3-6HL-13 … 25 (trials, branch `trial`)

`plug-edit` plus the open PRs' fixes. 13: codeplug editor, `prog watch`,
factory USB ID with serial `DeltaMM`. 14: field names. 15: roaming
search back-off. 16: fresher beacon levels. 17: test tools (console
keys, knob, screen). 18: packet and console PTT fixes. 19: contact names,
letter tapping. 20: streamed screen pictures. 21: settings kept in the
codeplug. 22: codeplug write hand-over. 23: configurable home screen.
24: fewer redraws, whole titles. 25: the menu by use.

## 0.20.3-6HL-1 … 11

1: `dev` (GPS, RTC, APRS on 0.18) merged with `dev-oh6hl` (upstream
0.20.3 with DMR, roaming, frequency offset, +2 kHz). 2: roaming searches
in a learned order, roaming status screen. 6: beacon roaming with
visits, moves, range check; GPS systems and APRS power from the
codeplug. 7: beacon roaming fixes, console PTT. 9: `ui-redesign`: menu
in five groups with large value screens, working/transmit screens,
activity pages on P2, battery icon. 10: Up raises a large value. 11:
menu drawn in place. (3-5, 8: version bumps.)

## 0.18.0-6HL-1 … 6

Old `dev` before DMR: 1-2 GPS receiver; 3 GPS setup (CASIC), satellite
systems from the codeplug; 4 real-time clock set from GPS, time zone; 5
GPS power saving; 6 codeplug programming, APRS beacons, clock
calibration.
