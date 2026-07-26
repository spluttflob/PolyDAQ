# Running the Stage 3 prototype

Install runtime packages through apt:

```bash
sudo apt install python3-pyqt5 python3-pytest
```

From the repository root:

```bash
PYTHONPATH=src python3 -m polydaq
```

Stage 3 starts with the protocol simulator. Select one or more channels, choose a
sampling interval, and press **Record**. CSV files are written to the configured
PolyDAQ data directory.
