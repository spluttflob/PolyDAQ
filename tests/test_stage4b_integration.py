"""Integration checks for Stage 4B configuration-driven GUI components."""
from __future__ import annotations

import os
from pathlib import Path

import pytest


def test_main_window_uses_collection_widgets() -> None:
    """The main window must not return to parallel per-channel widget maps."""

    source = Path("src/polydaq/gui/main_window.py").read_text(encoding="utf-8")
    assert "ChannelControlPanel" in source
    assert "PlotArea" in source
    assert "_channel_checks" not in source
    assert "_channel_names" not in source
    assert "_value_labels" not in source
    assert "self._channel_panel.update_values(values)" in source
    assert "self._plot_area.append_values" in source


def test_channel_panel_is_configuration_driven() -> None:
    """Channel controls must be created by iterating domain definitions."""

    source = Path("src/polydaq/gui/channel_controls.py").read_text(encoding="utf-8")
    assert "for row_index, channel in enumerate(channels)" in source
    assert "replace(self.channel, name=" in source
    for legacy_name in ("T1_editFinished", "T2_editFinished", "V1_editFinished"):
        assert legacy_name not in source


def test_plot_area_is_the_plot_backend_seam() -> None:
    """Plot routing should be isolated from the main-window implementation."""

    source = Path("src/polydaq/gui/plot_area.py").read_text(encoding="utf-8")
    assert "LivePlotWidget" in source
    assert "def append_values" in source
    assert "def begin_recording" in source


@pytest.mark.gui
def test_application_window_can_be_constructed_and_closed() -> None:
    """Construct the assembled GUI when PyQt5 is available.

    This test is skipped on minimal headless environments.  On Linux systems
    with PyQt5 installed it uses Qt's offscreen backend and catches import and
    composition errors before a user launches the program manually.
    """

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PyQt5")
    from PyQt5.QtWidgets import QApplication

    from polydaq.application import PolyDAQApplication

    qt_application = QApplication.instance() or QApplication([])
    application = PolyDAQApplication(qt_application)
    assert application.main_window._channel_panel.commands == (
        "9", "8", "7", "6", "A", "B", "E", "F"
    )
    assert application.main_window._plot_area.plot_count == 3
    application.main_window.close()
