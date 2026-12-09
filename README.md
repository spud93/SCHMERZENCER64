# SCHMERZENCER64

A 64-step, 8-page version of **Pr8ba**, the Max for Live MIDI sequencer by **Maxime Dangles**
(`MDD__Pr8ba_1.2.2.amxd`).

The sequencing engine, step modules, note logic and original look are all Maxime Dangles' work.
This repo only adds the paging on top. It is a fan modification, not an official release, and no licence
is granted here for the original patch: check with the original author before redistributing it.

## What it adds

- **64 steps in 8 pages of 8.** Each page has its own notes, repeats, gate row and velocity sliders.
- **Page selector** (`Page :`) plus big `<` / `>` buttons either side of the sequencer, greyed out at the ends.
- **Now-playing readout** (`Play : page step`) showing the page and step that are sounding.
- **Follow:** click the `Play` row to make the page selector follow the playhead.
  The setting is a saved Live parameter (`Follow`).
- `Steps` now goes up to 64.

Everything else (Speed, Swing, Scale, Fondamental, Rnd Notes, Velocity view, user scale) works as in the original.

## Install

Copy `SCHMERZENCER64.amxd` into your Ableton User Library (for example its `Devices` folder), then load it on a MIDI track.

## Rebuild from the original

`SCHMERZENCER64.amxd` is generated from the original device, which is not included here:

```
python3 tools/build_schmerzencer64.py path/to/MDD__Pr8ba_1.2.2.amxd SCHMERZENCER64.amxd
```

Python 3 only, no dependencies. The script unpacks the frozen device, builds the 64 step modules and
page logic, lints the result (unique ids, valid connections, unique parameter names) and repacks it.
`tools/amxd.py` reads and writes the `.amxd` container. The original file is never modified.

## Status

Built and structure-checked outside Max, then tried by hand in Ableton Live 12: it loads, plays all 64 steps,
pages switch, and Follow works. Not yet confirmed:

- that a saved Live Set reopens with all 64 steps' settings intact;
- every corner of the page switching during long runs.

Expect rough edges. Issues and notes welcome.

## Notes for tinkerers

- All 64 step modules are real copies of the original module, so about 770 Live parameters are exposed. Live
  may load it noticeably slower than the original.
- Pages 2-8 are hidden with `script hide/show`. The generator keeps every copy stacked directly behind its
  page 1 original, because this device draws in list order.
