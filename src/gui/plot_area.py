"""Configuration-driven collection of live PolyDAQ plots.

The plot area owns plot widgets and routes readings by channel command.  This
keeps plot construction and update fan-out out of the main window and provides
one compact seam for replacing the temporary painter-based plotting backend.
"""
from __future__ import annotations

from typing import Iterable, Mapping

from PyQt5.QtWidgets import QVBoxLayout, QWidget

from polydaq.gui.plot_widget import LivePlotWidget
from polydaq.gui.presenter import PlotPanelModel


class PlotArea(QWidget):
    """Create and coordinate one live plot for each configured panel."""

    def __init__(
        self,
        panels: Iterable[PlotPanelModel],
        color_names: Mapping[str, str],
        parent: QWidget | None = None,
    ) -> None:
        """Construct plot widgets in configuration order."""

        super().__init__(parent)
        self._plots: list[LivePlotWidget] = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        for panel in panels:
            plot = LivePlotWidget(panel, color_names, self)
            self._plots.append(plot)
            layout.addWidget(plot, 1)

    @property
    def plot_count(self) -> int:
        """Return the number of configured plot panels."""

        return len(self._plots)

    def begin_recording(self, visible_seconds: float) -> None:
        """Clear previous curves and set the shared visible time span."""

        for plot in self._plots:
            plot.clear()
            plot.set_visible_seconds(visible_seconds)

    def append_values(self, elapsed_seconds: float, values: Mapping[str, float]) -> None:
        """Send one acquired instant to each plot.

        Individual plot widgets select only commands listed in their panel
        models, so this method can safely broadcast the complete reading map.
        """

        for plot in self._plots:
            plot.append_values(elapsed_seconds, values)
