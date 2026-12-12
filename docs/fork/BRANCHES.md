# Branches not in oh6hl-main

State 2026-12-12, after the clean-up listed at the end. From
`git branch -a --no-merged oh6hl-main` (upstream's own `upstream/*`
branches left out). "Behind" = commits of upstream `main` (0.26.0,
ddc36f69) not in the branch. "In oh6hl-main" compares by patch-id
(`git cherry`), by subject and, where those miss, by reading the code.
Local and `origin/` copies are one row when they point at the same
commit.

## Recommendations

| Branch | What it has | Behind | In oh6hl-main? | Do |
| --- | --- | --- | --- | --- |
| `rtc-cal` + origin | PR #20 (draft): RTC read to the millisecond, rate correction, calibration against GPS (5 commits on 0.22) | 185 | Yes, rewritten as `feat/clock-cal` (963fae3b, 9f8a0fc7, e43cc3fb, + UTC display) | **Upstream**: refresh #20 from `feat/clock-cal`'s clock part on upstream main, or close #20 |
| `feat/rtty` + origin | Text mode: RTTY send/receive, keypad text entry, macros, loopback (36 commits on `fork/base` 6HL-6) | 104 | No | **Keep** (on Henri's todo list); when resumed, move its 36 commits onto `oh6hl-main` as a new `feat/rtty` (from upstream main if it may go upstream) |
| `release/aprs-web` + origin | Release line `0.26.0-aprs.1` for the web flasher: `aprs` + `feat/web-boot-slot` + 2 commits (release suffix) | 0 | Everything but the 2 release commits | **Keep** while that release is offered; delete when #21 is merged |
| `pr-images` + origin | Simulator pictures for the PR texts (#48, #49, #50, #21); unrelated history | 374 | No (pictures only) | **Keep** until #21 and #50 are merged, then delete |
| `fork/base` (5153c6ff) / `origin/fork/base` (5796f1fe) | The old fork line to 0.24.0-6HL-6: own menu, standby screen, `DMMP` record, P2 activity pages | 104 | Its features, rewritten for upstream's menu and record (`feat/activity`, `feat/clock-cal`, `feat/plug-editor`, the stack) | Tag `archive/fork-base-6HL-6` (5153c6ff), then **delete** both |
| `feat/mic-gain` + origin | First microphone gain (on `fork/base`) | 104 | Yes, as `feat/mic-gain-db` (#50) | **Delete** |
| `trial` + origin | 0.20.3-6HL-25 trial line | 227 | Rewritten (plug editor, menu, home screen) | Same commit as tag `archive/trial-6HL-25`: **delete** |
| `plug-edit` + origin | Codeplug editor, 0.20.3 form (2 commits past `trial`: field names, letter tapping) | 227 | Yes, `feat/plug-editor` (letter tapping across a release in `plug_screens.cpp`) | **Delete** |
| `ui-redesign` + origin | 0.20.3 menu concept C, working/transmit screens, P2 activity pages | 227 | Contained in `trial` and `fork/base`; rewritten upstream (#48, #49) and in `feat/activity` | **Delete** |
| `menu-concepts`, `ui-concepts` + origins | `tools/ui_concepts`: concept pictures of menus and plug editing (never in a build) | 230 | No | Tag `archive/menu-concepts`, **delete** |
| `pr-preview`, `pr-preview-test` + origins | 0.22.0-PR-1…5 preview images (upstream + open PRs) | 185 | Their PRs merged upstream or in oh6hl-main | **Delete** |
| `pr/56` | Local copy of Tommi's PR #56 (listen-first roaming) | 66 | Merged upstream as 0.25.0 | **Delete** |
| `test/oh6hl-next` | Generated trial of `branches.next.txt` (= 6HL-9's list) | 0 | Same content (no own commits) | **Delete** (no more regeneration) |
| `test/rtty-2` + origin | 6HL-6 build (78c6e5ec) + `feat/rtty` for the rtty-2/3 images | 104 | No (rtty) | Tag `v0.24.0-6HL-6` at 78c6e5ec, then **delete** (rtty lives in `feat/rtty`) |
| `test/oh6hl-pr56`, `test/pr56-glue` (same commit) | 0.25.0-6HL-7-pr56 test image | 66 | PR #56 upstream; glue in `feat/test-tools` | Tag `v0.25.0-6HL-7-pr56` if wanted, **delete** |
| `test/autoroam`, `test/review-1` … `-4`, `-6`, `-7`, `test/review-aprs`, `test/stack-loader` | Throwaway merges for review images | 0-104 | Yes (no own commits left, or patch-equal) | **Delete** |
| `dev-oh6hl` + origin, `freq-offset` + origin, `roaming-test`, `roaming-beacons`, `roaming-beacons-old` / `origin/roaming-beacons`, `roaming-before-0.22`, `cps-before-0.22`, `cps-dev`, `rtc` + origin, `rtc-cal-before-0.22`, `rtc-cal-dev`, `gps-power`, `gps-setup` + origin | The 0.18-0.20 lines (old `dev`, `dev-oh6hl`, pre-0.22 PR copies) | 220-311 | Merged upstream (#19, #22, #31, #32) or rewritten (offset, clock-cal); all contained in `fork/base`/`trial`/`archive/feat/aprs-mode` | **Delete** |
| `beacon-roaming-old`, `beacon-roaming-before-0.22` | Pre-0.22 copies of #32 | 227-230 | #32 merged upstream; 2 commits (made-up frequencies in docs/tests) superseded | **Delete** |
| `backup/*` (10 local branches: flasher, gps ×3, loader-3caadc1, main-before-split, roaming, beacon-roaming ×2, rtc-cal-wip) | Snapshots before rebases (Oct 26-Nov 1) | 104-338 | Their work is upstream or in oh6hl-main (PTT+PF1 loader key is in `docs/loader.md`) | **Delete** |
| `origin/battery-save`, `origin/board-specifics`, `origin/ci`, `origin/fm-rx-tuning`, `origin/tones`, `origin/tx-audio` | Upstream's topic branches pushed to the fork | 338-358 | Patch-equal in upstream main | **Delete on origin** |

Also: the `refs/backup/pre-*/…` namespace (not branches; snapshots
before the stack rebases and merges of #47/#48 and 6HL-8) can go after
the tags below exist.

**Untagged builds.** 0.25.0-6HL-8 (596f35aa, the rollback image on the
radio, and f5239d77, where its image was built) is in no branch or tag,
only in `oh6hl-main`'s reflog, which expires; tag it now:
`git tag v0.25.0-6HL-8 596f35aa`. 0.24.0-6HL-6 (78c6e5ec) is only kept
by `test/rtty-2` and `archive/test/mem-diet-oh6hl`.

## In oh6hl-main (for reference)

| Branch | Behind | Own commits | PR |
| --- | --- | --- | --- |
| `fork/base2` | 0 | 9 | fork |
| `aprs` (= origin/aprs) | 0 | 9 | #21 draft |
| `feat/web-boot-slot` | 0 | 3 | #91 |
| `feat/loader` | 59 | 9 | #51 (`feat/web-loader` = it + the slot, 0 behind) |
| `feat/mic-gain-db` | 23 | 26 (with #49's stack) | #50 draft |
| `feat/offset-numeric` / `-0.26` | 23 / 0 | 34 | none (stacked on #50) |
| `feat/frequency-offset` | 23 | 33 | inside `feat/offset-numeric` |
| `feat/test-tools` | 104 | 24 | fork |
| `fork/offset-2khz`, `feat/fork-prefs`, `feat/activity`, `feat/clock-cal`, `feat/plug-editor`, `feat/fork-aprs-glue(-activity)` | 0 | fork | fork |

`feat/activity` differs from origin (P2 → activity pages in progress).

## Deleted 2026-12-12 (Henri's decisions)

| Branches | Why |
| --- | --- |
| `feat/home-screen` (#49), `feat/menu` (#48), `feat/settings-store` (#47), `feat/write-stall` (#46), `feat/ui-stack` (#45), `ci-warnings` (#39), `contact-id-table` (#37), `sim-led-order` (#36), `beacon-roaming` (#32), `roaming` (#31), `cps` (#22), `gps` (#19), `flasher` (#18), `small-fixes` (#17); local and origin | Merged upstream; each head was the merged PR's head |
| `feat/aprs-board`, `feat/aprs-probe`, `feat/aprs-mcu-rx`, `feat/aprs-rx-mode`, `feat/aprs-mode`, `feat/aprs-rx`, `feat/aprs-adc-probe`, `aprs-probe`, `aprs-dev`, `aprs-before-rebase-0.22`, `backup/aprs-0.22-local`, `feat/aprs-pr` (duplicate of `aprs`) | Board APRS is obsolete: the BT+APRS board decodes poorly, MCU decoding (#21) is good. Heads kept as tags `archive/<name>` |
| `feat/mem-diet`, `test/mem-diet-image`, `test/mem-diet-oh6hl`, `test/mem-diet-stack`, `test/mem-diet-stack-image` | Taught nothing worth keeping; tags `archive/<name>` |
| `feat/status-pages` | Empty |
