# The fork's records

Henri's line (`oh6hl-main`, versions `<upstream>-6HL-<N>`) lost features
between builds without anyone noticing. These files keep track:

| File | What |
| --- | --- |
| `FEATURES.md` | Every fork-only feature in the current build: use on the radio, console, preferences bytes, branch, upstream PR, first build |
| `CHANGES.md` | What each build changed, newest first |
| `LOST-IN-6HL-9.md` | What 6HL-9 lost against 6HL-8 (and the P2 status page lost at 6HL-7) |
| `BRANCHES.md` | Branches not in `oh6hl-main`, with a recommendation each |
| `inventory/<version>.txt` | What a build offers, read from its sources by `fork_inventory.py` |
| `fork_inventory.py` | The inventory script (Python 3, standard library) |

## With every build

1. Before building, write the inventory of the commit to be built and
   diff it against the previous build's:

   ```sh
   python3 docs/fork/fork_inventory.py HEAD --out docs/fork/inventory/<ver>-6HL-<N>.txt
   diff -u docs/fork/inventory/<previous>.txt docs/fork/inventory/<ver>-6HL-<N>.txt
   ```

   Every `-` line (a menu row, a key rule, a view, a console command, an
   activity page, a preferences byte) is either intended, and then goes
   into `CHANGES.md` and the try list, or it is a loss to fix before
   flashing. A record field that moves also needs a line in the try list
   on what to set again.
2. Add the build to `CHANGES.md` (date, commit, base, what changed on
   the radio) and update `FEATURES.md` (new features, first build, PR
   numbers, preferences bytes).
3. Commit the inventory and the records with the version bump, tag the
   flashed commit `v<ver>-6HL-<N>` right away, and keep the tag: a build
   without a tag (6HL-8) survives only in the reflog.

The script reads a git ref without building:

```sh
python3 docs/fork/fork_inventory.py <ref> [--repo <path>] [--out <file>]
```

Sections: version and commit; source files; the menu tree with row
numbers (release image; debug-only rows as `menu-variant`); views; key
hints (home screen hint bars and list hints); key handling (every if or
case in the key and knob handlers of `ui.cpp` and `menu.cpp`, with the
conditions around it, in source order under one context); dedicated
mode key uses; activity pages and events; console help texts and the
words the parsers match; the preferences record's byte places and
fields. It also reads the older `fork/base` menu inside `ui.cpp`. Its
key rules come from a brace scanner, not a compiler: read the code when
a rule looks odd. `inventory/upstream-0.26.0.txt` is upstream main for
comparison.

## Branch model (from 6HL-10 on)

`oh6hl-main` becomes a normal long-lived branch. No more regeneration
from `branches.txt` with `scripts/rebuild-oh6hl.sh`.

- **Upstream**: `main` mirrors upstream (fast-forward only). When
  upstream moves, merge `upstream/main` into `oh6hl-main` (a merge, not
  a rebase), resolve once, build, run the inventory diff.
- **Fork features**: a `feat/<name>` branch from `oh6hl-main` (or from
  upstream main if it may go upstream). When it works on the radio,
  merge it into `oh6hl-main` once (`--no-ff`); later fixes go on
  `oh6hl-main` or on the branch and are merged again. Delete the branch
  when it has nothing more to give.
- **PR branches** (`aprs`, `feat/loader`, `feat/web-boot-slot`,
  `feat/mic-gain-db`, `rtc-cal`, …) stay separate and on upstream main
  for Tommi: they keep their names (GitHub ties the PR to them). Merge
  them into `oh6hl-main` when they change; when upstream merges one,
  the next upstream merge brings it and the branch is deleted.
- **This radio only**: values for this radio (the +2 kHz default) are
  commits on `oh6hl-main`, never on a PR branch.
- `fork/base2` stays the docs and release-number line until the switch;
  after it, the release bump and try list are commits on `oh6hl-main`.
- Throwaway integration branches (`test/*`, review images) are deleted
  after their image is tested; a build that went on the radio gets its
  tag instead.
