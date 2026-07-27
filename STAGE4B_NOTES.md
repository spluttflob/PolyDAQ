# Stage 4B notes — configuration-driven GUI components

Stage 4B continues the GUI migration by replacing parallel per-channel widget
maps with reusable, configuration-driven components.  It does not change the
firmware protocol, calibration equations, CSV format, or plotting behavior.

## Added

- `ChannelRow`, which owns selection, editable naming, and live-value widgets
  for one configured channel.
- `ChannelControlPanel`, which constructs all channel rows from domain
  configuration and exposes collection-level operations.
- `PlotArea`, which owns configured plot widgets and forms the replacement seam
  for the temporary plotting backend.
- A GUI smoke test that constructs and closes the assembled application when
  PyQt5 is available.
- Source-level integration guards preventing a return to numbered channel
  callbacks and parallel widget dictionaries.

## Changed

- `MainWindow` now delegates channel selection, locking, live-value display, and
  plot routing to focused GUI components.
- User-edited channel names remain represented by copied immutable channel
  definitions and continue to propagate into CSV headings.
- The project version is now `0.4.1`.

## Deliberately unchanged

- The familiar grouping and ordering of controls.
- The three configured plot panels.
- The temporary painter-based plotting implementation.
- Acquisition timing, text-protocol behavior, calibration, and CSV output.

## Testing

```bash
sudo apt install python3-pyqt5 python3-serial python3-pytest
PYTHONPATH=src python3 -m pytest
PYTHONPATH=src python3 -m polydaq
```

On systems without PyQt5, the GUI smoke test is skipped while all
hardware-independent tests continue to run.
