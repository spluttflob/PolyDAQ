# Stage 1 design notes

## Decisions made

1. `PolyDAQ_config.txt` is no longer part of the target design.
2. Configuration is immutable domain data, with no import of Qt.
3. Plot/channel counts are not hard-coded into the models. A later GUI builder can
   generate rows, live-value fields, and plot widgets by iterating over `plots`.
4. Calibration is a pure function and can be tested without Qt, serial hardware,
   Raspberry Pi OS, or a display server.
5. Serial communication uses bytes explicitly, as required by Python 3 pyserial.
6. Hardware I/O sits behind a small `Transport` protocol, allowing replay and fake
   devices in tests.

## Deliberate behavior choices requiring later confirmation

- Invalid serial responses now raise `InvalidDeviceResponse`. The legacy line
  `self.data_array[index] += -999e9` is invalid Python list usage and appears to be
  an unintended bug. The acquisition controller will later decide whether to log,
  display, skip, or store a sentinel value.
- The calibration equations are preserved exactly, including the threshold at raw
  reading 150 and all station-specific constants.
- The degree symbol in the model is plain Unicode rather than HTML. A GUI adapter
  may render it directly or convert it for a particular widget toolkit.

## Next stage

Extract acquisition state/control and CSV writing from the main window, then add a
simulated data source. This provides a runnable headless acquisition path before
replacing PyQt4/Qwt.
