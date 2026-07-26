# Stage 2 Notes

Stage 2 establishes a complete headless path:

```text
configuration -> simulated or serial transport -> device protocol
              -> calibration -> acquisition session -> CSV writer
```

The GUI and plotting code remain untouched in `legacy/`. The next stage should adapt the existing window workflow to the new configuration and acquisition services before replacing the Qwt plotting implementation.

## Run tests with apt-provided pytest

```bash
PYTHONPATH=src python3 -m pytest
```

No project installation, pip command, or virtual environment is required.
