# SCHMERZENCER64

**Version 1.1.1** · [changelog](CHANGELOG.md)

A 64-step, 8-page version of **Pr8ba**, the Max for Live MIDI sequencer by **Maxime Dangles**
(`MDD__Pr8ba_1.2.2.amxd`).

The sequencing engine, step modules, note logic and original look are all Maxime Dangles' work.
This repo only adds the paging on top. It is a fan modification, not an official release, and no licence
is granted here for the original patch: check with the original author before redistributing it.

![SCHMERZENCER64 1.1.0: page 1 of 8 in red, with the back and forward page buttons either side of the sequencer and Follow switched on](docs/screenshot-1.1.0.png)

**Contents:** [What it adds](#what-it-adds) · [Install](#install) · [Quick start](#quick-start) ·
[The layout](#the-layout) · [Paging](#paging) · [Follow](#follow) · [Editing a step](#editing-a-step) ·
[Global controls](#global-controls) · [Velocity view](#velocity-view) · [Scales](#scales-and-the-user-scale) ·
[Saving and automation](#saving-and-automation) · [Troubleshooting](#troubleshooting) · [Rebuild](#rebuild-from-the-original) ·
[Versioning](#versioning)

## What it adds

- **64 steps in 8 pages of 8.** Each page has its own notes, repeats, gate row and velocity sliders.
- **Page selector** (`Page :`) plus big `<` / `>` buttons either side of the sequencer, greyed out at the ends.
- **Now-playing readout** (`Play : page step`) showing the page and step that are sounding.
- **Follow:** click the `Play` row to make the page selector follow the playhead.
- `Steps` now goes up to 64.
- **A colour for each page.** Page 1 is the original red. Pages 2-8 use a warm palette: terracotta, peach, sand,
  blush, rose, wine and brick. The `Page` label and number in the top left take the colour of the page you are
  looking at.
- **A new red / black / off-white colour scheme.** Building with `--classic` keeps the original orange and cyan.
- **A faint SCHMERZPUNKT mark behind the sequencer** that turns on its axis as the sequence plays. Every step has its own fixed angle, and one pass
  through `Steps` is one full turn, so if you stop on a step the mark stays at that step's angle.

Everything else works as in the original.

## Install

1. Download `SCHMERZENCER64_v1.1.1.amxd`. The version is part of the file name, and Live shows the file name as
   the device's title.
2. Copy it into your Ableton User Library (for example its `Devices` folder).
3. In Live, drag **SCHMERZENCER64** onto a **MIDI track**, *before* an instrument (it is a MIDI effect: it
   generates notes, it makes no sound by itself).

Requires Ableton Live with Max for Live. Tried in Live 12.

## Quick start

1. Put an instrument after the device on the same track and press play.
2. With the default `Steps : 8` you hear page 1 only, exactly like the original 8-step sequencer.
3. Raise `Steps` to use more pages: `16` plays pages 1 and 2, `64` plays all eight.
4. Use `<` / `>` (or the `Page` box) to look at another page and edit it while the sequence plays.
5. Turn on **Follow** if you want the display to chase the playhead.

## The layout

See the screenshot above.

- **Left panel:** page controls and the global controls.
- **Sequencer:** the eight steps of the page you are looking at.
- **`<` and `>`:** previous and next page.

## Paging

The 64 steps are split into 8 pages of 8:

| Page | Steps | Page | Steps |
|------|-------|------|-------|
| 1 | 1-8   | 5 | 33-40 |
| 2 | 9-16  | 6 | 41-48 |
| 3 | 17-24 | 7 | 49-56 |
| 4 | 25-32 | 8 | 57-64 |

- **`Page : [ n ]`** is the page you are *editing*. Click and drag it, or type a number (1-8).
- **`<` / `>`** step one page back or forward. `<` greys out on page 1 and `>` greys out on page 8.
- **`Play : [ page ] [ step ]`** shows what is *sounding*: the first number is the page, the second is the
  step (1-64). So `Play : 7 49` means step 49, which is the first step of page 7.
- Looking at a page does not change what plays. Editing and listening are independent, so you can work on
  page 6 while page 2 is playing.
- **`Steps`** sets how many steps play before the sequence wraps back to step 1. It does not have to be a
  multiple of 8: `Steps : 20` plays pages 1 and 2 and the first four steps of page 3.
- The `Page` box is a Live parameter named `Page`, so you can automate it.
- Each page has its own colour, so you can tell which page you are on at a glance:

  | Page | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
  |------|---|---|---|---|---|---|---|---|
  | Colour | red | terracotta | peach | sand | blush | rose | wine | brick |

## Follow

Click anywhere on the **`Play`** row. It lights up and the `Page` box now follows the playing page: each
time the playhead crosses into a new page, the display jumps to that page. Click again to turn it off.

- If you turn Follow on while playing, the display jumps straight to the page that is playing now.
- You can still use `<` / `>` while Follow is on. The display goes back to the playing page the next time
  the playhead changes page, not immediately.
- Follow does not switch itself off when you browse. Turn it off if you want to stay on a page.
- Follow is a saved Live parameter named `Follow`, so it is stored in your Set and can be automated.

## Editing a step

Each step is a column. These controls belong to the original device; every one of the 64 steps has its own.

- **`U` / `D` / `UD` / `R` (top left of the column)** is the step's direction. Each time the step plays it
  moves through its seven notes upwards, downwards, up-and-down, or at random.
- **`R` pill (top right of the column)** randomises this step's seven notes, within the `Random Range`.
- **The seven note rows** are the step's notes. Click and drag a note up or down to change it. Notes snap to
  the scale you have chosen. The highlighted bar marks the note the step is on.
- **`Move Range` (the `%` box)** is a per-step setting that affects how far the `R` (random) direction moves
  between the step's notes.
- **Gate row (the bars under the percentages)** has one cell per step. Click a cell to change that step's
  gate.
- **Repeat (`x1`, `x2` ...)** is how many times the step plays before the sequence moves on. `x1` plays
  once. Drag the number to repeat a step.

## Global controls

These live in the left panel and apply to all 64 steps.

- **Speed** is the step length (for example `16n` for sixteenth notes). It follows Live's tempo.
- **Swing** applies swing timing to the steps, as a percentage.
- **Steps** is how many steps play before the sequence wraps (1-64).
- **Fondamental** is the root note of the scale (shown as a note name, for example `C`).
- **Scale** is the scale the notes snap to. See [Scales](#scales-and-the-user-scale).
- **Random Range** is the lowest and highest note the randomiser may choose (shown as note names, for
  example `C0` to `B6`). Drag the two ends of the slider.
- **Rnd Notes** randomises the notes of every step, on all eight pages, within the Random Range.
  To randomise just one step, use that step's own `R` pill.

## Velocity view

Click **Velocity** (left panel) to swap the sequencer area to velocity sliders, one per step. Drag a slider
to set that step's velocity. Each page has its own set of sliders, and the playing step is shown as a marker
over them. Click **Velocity** again to return to the notes view.

## Scales and the user scale

The `Scale` menu includes the usual modes and pentatonics, blues, whole tone, diminished, harmonic and
melodic minor, several Japanese and Indonesian scales, the Messiaen modes, `Chromatic`, and `User`.

Choosing **User** widens the device to show an extra panel where you define your own scale on a keyboard
(by clicking, or from incoming MIDI). Switch back to any other scale and the panel closes.

## Saving and automation

- The note, direction, gate, repeat and velocity settings are Live parameters, so they should be saved with
  your Live Set. Reopening a Set with all 64 steps intact is not yet confirmed (see [Status](#status)).
- `Page` and `Follow` are Live parameters too, so they are saved and automatable.
- The step position, and where each step is in its cycle of seven notes, are *not* saved: they restart when
  you press play.
- The device exposes about 770 Live parameters (the original had about 200), so Live may load it more
  slowly than the original, and the automation menus are long.

## Troubleshooting

- **I only hear the first 8 steps.** `Steps` defaults to 8. Raise it.
- **I changed a note but it sounds the same.** You are probably on a different page from the one that is
  playing. Check the `Play` readout against the `Page` box.
- **Clicking `<` or `>` does nothing.** It is greyed out at the first and last page.
- **Nothing plays.** The device is a MIDI effect: it needs an instrument after it on the same track, and
  Live's transport has to be running.
- **Something looks wrong after loading an old Set.** Remove the device and add a fresh one. The parameter
  list changed between versions, so Live can restore old values into the wrong controls.

## Status

Built and structure-checked outside Max, then tried by hand in Ableton Live 12: it loads, plays all 64 steps,
pages switch, and Follow works. Not yet confirmed:

- that a saved Live Set reopens with all 64 steps' settings intact;
- that the last-played step's highlight always clears when the playhead leaves a page;
- long runs with a lot of page changes.

Expect rough edges. Issues and notes welcome.

## Notes for tinkerers

- All 64 step modules are real copies of the original module, so about 770 Live parameters are exposed.
- Pages 2-8 are hidden with `script hide/show`. The generator keeps every copy stacked directly behind its
  page 1 original, because this device draws in list order.

## Rebuild from the original

`SCHMERZENCER64.amxd` is generated from the original device, which is not included here:

```
python3 tools/build_schmerzencer64.py path/to/MDD__Pr8ba_1.2.2.amxd
```

This writes `SCHMERZENCER64_v1.1.1.amxd` (the version comes from the script). Give a second argument to choose
a different output name.

Options: `--classic` keeps the original orange and cyan colours instead of the red / black / off-white scheme;
`--no-logo` leaves out the background mark; `--no-spin` keeps the mark still; `--no-page-colours` uses one colour
for every page. The mark itself lives in
`tools/assets/` (`schmerzpunkt_mark.svg`, rendered to the PNG that gets embedded).

Python 3 only, no dependencies. The script unpacks the frozen device, builds the 64 step modules and
page logic, lints the result (unique ids, valid connections, unique parameter names) and repacks it.
`tools/amxd.py` reads and writes the `.amxd` container. The original file is never modified.

## Versioning

Versions follow [semantic versioning](https://semver.org): `MAJOR.MINOR.PATCH`.

- **PATCH** for fixes and visual tweaks that do not change how the device plays.
- **MINOR** for new features that keep existing Sets working.
- **MAJOR** for changes that can break existing Sets, such as a different parameter layout.

The version is set once, in `tools/build_schmerzencer64.py`. It is in the device's file name (Live shows the file
name as the device's title) and in its description (visible in Live's Info View). Each release is tagged in git as `vMAJOR.MINOR.PATCH`, and
[CHANGELOG.md](CHANGELOG.md) lists what changed. Because the parameter list can differ between versions, remove
an old copy of the device from a Set and add a fresh one when you upgrade across a MAJOR version.
