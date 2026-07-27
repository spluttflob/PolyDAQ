# PolyDAQ modernization

This branch modernizes the established PolyDAQ Raspberry Pi application while
preserving its laboratory workflow, calibration behavior, CSV output, and
existing firmware text protocol.

Stage 4 adds a composed application, a GUI-independent acquisition controller,
and selection between the built-in protocol simulator and real serial ports.
The plotting widget remains an intentionally limited interim implementation.

## Linux Mint / Raspberry Pi OS packages

```bash
sudo apt install python3-pyqt5 python3-serial python3-pytest
```

## Run tests

```bash
PYTHONPATH=src python3 -m pytest
```

## Run PolyDAQ

```bash
PYTHONPATH=src python3 -m polydaq
```

Choose **Simulator** to exercise the complete acquisition and CSV path without
hardware. Physical ports reported by `python3-serial` appear in the same list.
See [Stage 4 notes](STAGE4_NOTES.md) and the
[developer design notes](docs/developer/design-notes.md) for current scope and
architecture.
