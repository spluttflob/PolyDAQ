# Stage 4A notes

Stage 4A begins migration from a GUI-owned prototype to a composed application.
It intentionally leaves the temporary plotting widget unchanged.

## Added

- `PolyDAQApplication` as the composition root.
- `AcquisitionController` as a Qt-independent recording coordinator.
- Explicit application recording states.
- Real serial-port discovery through the apt-provided `python3-serial` package.
- Simulator and physical serial endpoints in the same GUI selector.
- User-edited channel names propagated into CSV channel definitions.
- Resource cleanup when the main window closes.
- Integration tests that guard the GUI/controller wiring.

## Still deferred

- Qwt-equivalent zoom, pan, and curve-property behavior.
- Debian packaging and desktop launchers.
- Configuration-file selection and validation UI.
- A decision on whether the file chooser may override the configured directory.
- Hardware validation on a Raspberry Pi and physical PolyDAQ board.

## Run

```bash
sudo apt install python3-pyqt5 python3-serial python3-pytest
PYTHONPATH=src python3 -m pytest
PYTHONPATH=src python3 -m polydaq
```

The simulator remains available even when `python3-serial` is not installed.
