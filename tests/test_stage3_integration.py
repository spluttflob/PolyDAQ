"""Regression tests retained from the Stage 3 startup wiring defect."""
from pathlib import Path


def test_csv_writer_is_imported_by_controller_not_gui() -> None:
    """Guard both the writer name and the Stage 4 responsibility boundary."""

    gui_source = Path("src/polydaq/gui/main_window.py").read_text(encoding="utf-8")
    controller_source = Path("src/polydaq/controller.py").read_text(encoding="utf-8")
    assert "CsvDataWriter" not in gui_source
    assert "from polydaq.io.csv_writer import CsvDataWriter" in controller_source
    assert "sink=CsvDataWriter(request.output_path)" in controller_source
    assert "LegacyCsvWriter" not in gui_source + controller_source


def test_entry_point_distinguishes_qt_and_application_import_errors() -> None:
    """Keep internal import failures from masquerading as missing PyQt5."""

    source = Path("src/polydaq/__main__.py").read_text(encoding="utf-8")
    assert source.count("except ImportError as exc:") == 2
    assert "application module failed to import" in source
