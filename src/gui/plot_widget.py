"""Small Qt plot widget used during the behavior-preserving GUI migration.

This widget intentionally implements only live line display and fixed axis ranges.
It isolates plotting behind a compact API so that a later Qwt-compatible or other
plotting backend can replace it without changing the main window.
"""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Mapping

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import QSizePolicy, QWidget

from polydaq.gui.presenter import PlotPanelModel


class LivePlotWidget(QWidget):
    """Display recent values for all channels belonging to one configured plot."""

    def __init__(self, model: PlotPanelModel, color_names: Mapping[str, str], parent=None):
        """Initialize an empty plot using configuration-derived axes and colors."""
        super().__init__(parent)
        self.model = model
        self._color_names = dict(color_names)
        self._series: dict[str, deque[tuple[float, float]]] = defaultdict(lambda: deque(maxlen=2000))
        self._visible_seconds = 60.0
        self.setMinimumHeight(150)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def clear(self) -> None:
        """Remove all displayed samples."""
        self._series.clear()
        self.update()

    def append_values(self, elapsed: float, values: Mapping[str, float]) -> None:
        """Append one acquisition instant and repaint the graph."""
        for command in self.model.channel_commands:
            if command in values:
                self._series[command].append((elapsed, values[command]))
        self.update()

    def set_visible_seconds(self, seconds: float) -> None:
        """Set the horizontal time window represented by the graph."""
        self._visible_seconds = max(0.001, float(seconds))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt callback spelling
        """Paint axes, labels, and channel curves using Qt's basic painter API."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        canvas = QRectF(58, 20, max(10, self.width() - 78), max(10, self.height() - 48))
        painter.fillRect(self.rect(), QColor("black"))
        painter.setPen(QPen(QColor("white"), 1))
        painter.drawRect(canvas)
        painter.drawText(8, 18, self.model.name)
        painter.drawText(4, int(canvas.center().y()), self.model.y_label)
        painter.drawText(int(canvas.left()), self.height() - 7, self.model.x_label or "Time (s)")
        painter.drawText(10, int(canvas.top()) + 5, f"{self.model.y_max:g}")
        painter.drawText(10, int(canvas.bottom()), f"{self.model.y_min:g}")

        latest = max((points[-1][0] for points in self._series.values() if points), default=0.0)
        x_min = max(0.0, latest - self._visible_seconds)
        y_span = self.model.y_max - self.model.y_min
        for command, points in self._series.items():
            visible = [(x, y) for x, y in points if x >= x_min]
            if len(visible) < 2:
                continue
            path = QPainterPath()
            for index, (x, y) in enumerate(visible):
                px = canvas.left() + ((x - x_min) / self._visible_seconds) * canvas.width()
                py = canvas.bottom() - ((y - self.model.y_min) / y_span) * canvas.height()
                point = QPointF(px, py)
                path.moveTo(point) if index == 0 else path.lineTo(point)
            painter.setPen(QPen(QColor(self._color_names.get(command, "white")), 1.5))
            painter.drawPath(path)
