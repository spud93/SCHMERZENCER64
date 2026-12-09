# Changelog

All notable changes to SCHMERZENCER64 are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[semantic versioning](https://semver.org).

## [1.1.1] - 2026-12-09

### Changed

- Each step now has one fixed orientation of the logo: step N sits at (N - 1) / `Steps` of a turn, so one pass
  through the sequence is one full turn. Stopping on a step leaves the logo at that step's angle instead of
  snapping back to face-on. There is no free-running clock any more: one redraw per step tick, capped at 20 a
  second, so it is a lighter load while playing. Not yet measured in Live, and it looks stepped rather than smooth.

## [1.1.0] - 2026-12-09

### Added

- A colour for each page. Page 1 is the original red; pages 2-8 are terracotta, peach, sand, blush, rose, wine and
  brick, taken from a four-colour palette plus a blend between each neighbouring pair. The note names,
  selected-note bar, gate row, velocity sliders, dividers and the sequencer border all take the page's colour.
  Page 1 is unchanged.
- The `Page` label and number in the top left change to the colour of the page being viewed.
- The version is now in the device's file name (`SCHMERZENCER64_v1.1.0.amxd`), so Live shows it as the device title.
- `--no-page-colours` build option. The build script now chooses the versioned file name by default.

### Changed

- The device file is larger (about 5.5 MB, was 2.7 MB), because each page now has its own copy of the step
  module in its colour.

### Not yet confirmed

- That the sequencer border, dividers and the `Page` label and number change colour when the page changes. They
  are recoloured by messages, which has not been tried in Live.
- That neighbouring pages are easy enough to tell apart. The palette has only four colours, so four of the eight
  pages are blends and some neighbours are close (for example rose, wine and brick).

## [1.0.0] - 2026-12-09

First release. Built on **Pr8ba 1.2.2** by Maxime Dangles.

### Added

- 64 steps in 8 pages of 8. Every step is a full copy of the original step module, so each has its own notes,
  direction, move range, repeat, gate and velocity. `Steps` now goes up to 64.
- Page selector (`Page :`) and big `<` / `>` buttons either side of the sequencer, greyed out at the first and
  last page.
- Now-playing readout (`Play : page step`).
- Follow: click the `Play` row to make the page selector follow the playhead. Saved as the `Follow` parameter.
- Red / black / off-white colour scheme. Build with `--classic` for the original orange and cyan.
- A faint SCHMERZPUNKT mark behind the sequencer that turns slowly on its axis while Live plays. Build with
  `--no-logo` or `--no-spin` to leave it out or keep it still.
- A generator (`tools/build_schmerzencer64.py`) that builds the device from the original and lints the result.

### Changed

- The original credit label in the left panel was replaced by the page controls. Credit to Maxime Dangles is in
  the README.
- About 770 Live parameters are exposed (the original had about 200), so Live may load it more slowly.

### Not yet confirmed

- That a saved Live Set reopens with all 64 steps' settings intact.
- That the last-played step's highlight always clears when the playhead leaves a page, in both the gate row
  and the velocity sliders.
- The logo spin resizes a picture about 20 times a second. Its smoothness and CPU cost have not been measured.

[1.1.0]: https://github.com/spud93/SCHMERZENCER64/releases/tag/v1.1.0
[1.0.0]: https://github.com/spud93/SCHMERZENCER64/releases/tag/v1.0.0
