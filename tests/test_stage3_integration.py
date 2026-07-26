"""Regression tests for Stage 3 module wiring."""
from pathlib import Path


def test_main_window_uses_the_available_csv_writer() -> None:
    """Guard against renaming drift between the GUI and CSV module."""
    source = Path("src/polydaq/gui/main_window.py").read_text(encoding="utf-8")
    assert "from polydaq.io.csv_writer import CsvDataWriter" in source
    assert "sink = CsvDataWriter(output)" in source
    assert "LegacyCsvWriter" not in source


def test_entry_point_distinguishes_qt_and_application_import_errors() -> None:
    """Keep internal import failures from masquerading as missing PyQt5."""
    source = Path("src/polydaq/__main__.py").read_text(encoding="utf-8")
    assert source.count("except ImportError as exc:") == 2
    assert "application module failed to import" in source
