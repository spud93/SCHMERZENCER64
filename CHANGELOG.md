# Changelog

All notable changes to SCHMERZENCER64 are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[semantic versioning](https://semver.org).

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

[1.0.0]: https://github.com/spud93/SCHMERZENCER64/releases/tag/v1.0.0
