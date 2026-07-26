# Stage 3 notes

Stage 3 introduces a runnable PyQt5 simulator-backed GUI while preserving the legacy
control grouping and three-plot layout. Channel controls and plot panels are generated
from configuration data. Acquisition, calibration, simulation, and CSV writing continue
to use the Stage 2 services.

## Deliberate limitations

- Real serial-port discovery is not wired into this prototype yet.
- The temporary Qt painter plot supports live curves but not the full Qwt zoom, pan,
  visibility, and curve-property feature set.
- Pixel-perfect matching is not an objective at this stage.

These limitations keep Stage 3 reviewable and allow the GUI architecture to be studied
before hardware and advanced plotting are added.
