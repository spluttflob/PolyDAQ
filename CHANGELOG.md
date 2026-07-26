# Changelog

## Stage 3.1

- Corrected the GUI import and construction of `CsvDataWriter`.
- Improved startup diagnostics so internal application import failures are not
  reported as missing PyQt5 installations.
- Added regression checks for Stage 3 module wiring.

## Unreleased

### Added

- Synchronous, GUI-independent acquisition session.
- Optional background acquisition runner.
- Legacy-compatible CSV writer with automatic data-directory creation.
- Text-protocol hardware simulator with deterministic data and fault injection.
- Stage 2 acquisition, writer, simulator, and error-path tests.
- Design notes and architectural decision records.

### Changed

- Acquisition errors are explicit and cannot corrupt sample arrays with the legacy invalid-list operation.
- Auto-stop is implemented in the acquisition service rather than a GUI callback.

### Preserved

- Existing firmware text protocol.
- Channel calibration behavior.
- CSV heading and selected-channel order.

## 0.3.0 - Stage 3

- Added a runnable PyQt5 main-window prototype backed by the text-protocol simulator.
- Generated channel rows and plot panels from configuration data.
- Added a small isolated live plotting widget.
- Added Python-native documentation conventions and a minimal Sphinx/MyST skeleton.
- Added presenter tests that do not require Qt.
