"""Source-level integration guards for GUI wiring unavailable in headless CI."""
from pathlib import Path


def test_main_window_delegates_recording_to_controller() -> None:
    """Prevent serial and CSV responsibilities from returning to the view."""

    source = Path("src/polydaq/gui/main_window.py").read_text(encoding="utf-8")
    assert "self.controller.start(request)" in source
    assert "self.controller.acquire_once()" in source
    assert "SerialTransport" not in source
    assert "CsvDataWriter" not in source


def test_application_is_the_composition_root() -> None:
    """Ensure the entry point builds the application rather than the window."""

    entry = Path("src/polydaq/__main__.py").read_text(encoding="utf-8")
    application = Path("src/polydaq/application.py").read_text(encoding="utf-8")
    assert "PolyDAQApplication" in entry
    assert "MainWindow" not in entry
    assert "AcquisitionController" in application
    assert "MainWindow" in application
