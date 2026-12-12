# What 0.26.0-6HL-9 lost or reaches differently

Compared: 0.25.0-6HL-8 (`oh6hl-main` 596f35aa, the image kept for
rollback) and 0.26.0-6HL-9 (tag `v0.26.0-6HL-9` = fe0dfdca, on the
radio since 2026-12-12). Read from the code (`app/src/ui.cpp`,
`app/src/menu.cpp`, `services/src/dedicated_mode.cpp`, `app/src/aprs.cpp`)
and from `inventory/0.25.0-6HL-8.txt` against `inventory/0.26.0-6HL-9.txt`.
The second part goes back to 0.24.0-6HL-6 (the last `fork/base` build,
78c6e5ec), where the status page Henri missed was still on P2.

Background: 6HL-9 replaced the fork's own APRS chain (`feat/aprs-board`
→ `feat/aprs-probe` → `feat/aprs-mcu-rx` → `feat/aprs-rx-mode`, kept as
tags `archive/feat/...`) by upstream pull request #21 (branch `aprs`,
software decoding on the MCU) and two glue branches. Everything in part 1
comes from that swap; no other branch of 6HL-8 was left out. Henri's
decision (2026-12-12): the BT+APRS board decodes poorly, MCU decoding
(#21) is good, so the board path stays gone.

## 1. 6HL-8 → 6HL-9

| # | What 6HL-8 had | How it was reached on 6HL-8 | What 6HL-9 does instead | Came from | Why it went |
| --- | --- | --- | --- | --- | --- |
| 1 | **Activity pages from the APRS home screen** | In APRS mode, home screen **P2**: the activity pages (Calls, System, APRS heard), at the page last open. Hint bar `Menu  P2 Log  PTT Beacon` | P2 in APRS mode opens the **Heard list** (#21 makes P2 a list key: `keyUse(Front2) = List`). Hint `Menu  P2 Heard  PTT Beacon`. Activity only from Menu > Tools > Activity (7.2) | `feat/aprs-rx-mode` 748fade5 (APRS mode) | APRS chain replaced by #21, whose mode has its own key use |
| 2 | **Three activity pages: Calls, System, APRS heard** | Menu > Tools > Activity (or P2 in APRS mode); Up/Down/knob turn the pages `1/3`..`3/3`; on page 3 the knob picks a station, Menu opens it | **Two pages** (Calls, System), `1/2`, `2/2`. The heard stations are a separate list: Menu > APRS > Heard (4.4), or Up/Down/P2/knob in APRS mode | `feat/aprs-board` c6825cdc (`ActivityPages = 3`, `HeardPage`) | Dropped with the chain; #21 shows heard stations in a list of its own |
| 3 | **Back to where the pages were opened** | From APRS home: Exit or P2 back home; from the menu: Exit/Menu back to the menu, P2 home | Activity: Exit or Menu always back to the menu; **P2 does nothing** there. Heard list: Exit back home if opened from APRS home, else to the menu | `feat/aprs-rx-mode` **b3b3cbdd** "Go back from the activity pages to where they were opened" | Dropped with the chain (only in `archive/feat/aprs-rx-mode`) |
| 4 | **APRS heard on any channel** (through the BT+APRS board) | Settings > APRS > **Receive** On (6.7.2, default On): the board decoded 144.800 in the background, the heard list filled while on voice channels; empty list said `Receive is off` when off | Packets are decoded **only in APRS mode** (the main receiver held on the APRS frequency), or with console `aprs rx decode any` for a test on any analog channel. No Receive row | `feat/aprs-board` (link `d878uv2_link_board`, `serial_link`), `feat/aprs-mcu-rx` | #21 has no board link; board decoding was poor (Henri, fork issue #5) |
| 5 | Preference **APRS receive** | Fork field byte 65 (record byte 71) | Gone. APRS mode and Hear packets moved from fork bytes 66/67 (record 72/73) to shared bytes 12/13 (record **18/19**); a 6HL-8 record starts 6HL-9 with APRS mode off, packets quiet | `feat/fork-prefs` + chain | Shared fields of #21 |
| 6 | Console `aprs board <text>\|hex <bytes>` (talk to the board) | log port | Gone | `feat/aprs-probe` | Board link gone |
| 7 | Console `audio probe [ms]`, `audio probe dump [ms]` (received audio levels on the ADC) | log port | Gone (`audio_probe.cpp`, `audio_meter` removed) | `feat/aprs-probe` | Measurement tool of the board/MCU comparison; not in #21 |
| 8 | Console `aprs rx mcu on\|off\|any` | log port | Same function as `aprs rx decode on\|off\|any` | `feat/aprs-mcu-rx` | Renamed in #21 |
| 9 | Beacons sent at once on the APRS frequency; Menu > APRS > **Beacon** (interval) | Menu 4.3 | Beacons wait for a free channel (dropped after 30 s busy, or on PTT/channel change), go out simplex and come back; row **Auto send** = the codeplug's interval; Send power kept in the codeplug | chain | #21's channel access |
| 10 | A beacon shown on the transmit screen as a TX call | - | Logged as `APRS beacon sent` on the System page; not a call (glue branches) | `feat/activity` + chain | `feat/fork-aprs-glue`, `feat/fork-aprs-glue-activity` |

Checked and **not** lost (the inventory diff shows them only as moved or
reworded): `gps fake` (now parsed in `fakePosition()`), the Station
screen (Up/Down steps stations, Exit/Menu back to the list), the knob
on the activity pages, Exit held (raw log, then home), the side keys
(the codeplug's Roam function), the menu numbering (top 1-7, Settings
1-7, Tools 1-4), home screen settings and Up/Down.

## 2. The status page under P2 (lost at 6HL-7)

The page Henri remembered ("roaming, APRS and other statuses, under a
key") is `feat/activity`'s activity pages (c32b3982; the event log
6409e1de): **System** lists roaming moves (`ROAM repeater <n>`), the
repeater in use going lost (`... lost`), APRS beacons sent and GPS fixes; **Calls**
lists calls heard and made. On `fork/base` (up to 0.24.0-6HL-6) the home
screen's **P2** opened them (hint `Menu  P1 Zone  P2 Log  # VFO`, code
`key == Key::Front2` → `openLogPage(logPage)`), with the APRS heard list
as page 3/3; P2 again went back home.

At 0.24.0-6HL-7 the fork moved to `fork/base2` with upstream's menu
(#48): home P2 became upstream's **Chan** (the Channel group: squelch,
type, power) and the pages moved to Menu > Tools > Activity. The 6HL-7
try list recorded it ("P2: activity pages → P2: the Channel group, as
upstream; activity pages under Tools > Activity; in APRS mode P2 still
opens them"). 6HL-9 then also lost the APRS-mode P2 (item 1 above).
The red right key is **Exit**: a press only clears a typed frequency or
closes the call screen; held it opens the raw log (6HL-6: held again,
the key test), in every build since 6HL-6.

Being restored (2026-12-12): home P2 → activity pages, on `feat/activity`.

## 3. Home screen keys in the three builds

| Key | 6HL-6 (`fork/base`) | 6HL-8 | 6HL-9 |
| --- | --- | --- | --- |
| Menu | Menu | Menu; APRS mode: Menu > APRS | same as 6HL-8 |
| P1 (Front1) | Zone list | Zone list; refused in APRS mode | same |
| **P2 (Front2)** | **Activity pages** (3: Calls, System, APRS heard); also in APRS mode | Channel group; **APRS mode: activity pages** | Channel group; **APRS mode: Heard list** |
| Up/Down | Next channel (VFO: frequency step); APRS mode: APRS heard page | Settings > Home screen > Up/Down: Zone (default), Channel, Off; VFO with Zone: nothing; APRS mode: APRS heard page | same as 6HL-8, APRS mode: Heard list |
| Knob | Next channel / VFO step; APRS mode: heard page | same; APRS mode: heard page | same; APRS mode: Heard list |
| # | VFO ↔ memory | same | same |
| 0-9 | Frequency entry (Menu tunes) | same; in lists 1-9 open the row at that place | same |
| Exit | Clears the entry, leaves the call screen | same | same |
| Exit held | Raw log, held again key test | Raw log (key test only in debug builds) | same as 6HL-8 |
| PTT in APRS mode | Beacon | Beacon | Beacon (with channel access) |
| Side keys | The codeplug's Roam function | same | same |

## 4. Other things that went between 6HL-6 and 6HL-8

| Build | Went | Instead | Why |
| --- | --- | --- | --- |
| 6HL-7 | Home P2 → activity pages | Tools > Activity | upstream menu #48 (section 2) |
| 6HL-7 | `DMMP` preferences record | upstream `DMMR` + fork fields from byte 64; all settings reset once | settings store #47 |
| 6HL-7 | Offset in 1 kHz steps | 62.5 Hz steps, Up/Down 500 Hz | `feat/offset-numeric` |
| 6HL-8 | Roaming On/Off (session, then kept) | Roaming > Automatic = the codeplug's Auto Roaming (`roam auto on\|off`) | Tommi's #47 review |
| 6HL-8 | Up/Down on home step channels (VFO: frequency) | Up/Down: Zone by default; Channel restores the old behaviour | #49 review |
| 6HL-8 | Tools > Key test in the release image | Debug builds only | #48 review |
| 6HL-8 | Settings > GPS > Satellites | GPS > Satellites (3.3) | #48 review |
| 6HL-8 | (pr56's record layout) | Shared fields one byte lower; offset, gains, help text read wrong once | #47 as merged |
