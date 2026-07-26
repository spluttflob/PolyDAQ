"""PyQt5 implementation of the familiar PolyDAQ main window.

Stage 3 keeps the established control grouping and user workflow while replacing
numbered, hand-written channel callbacks with configuration-driven widgets.  The
window uses a Qt timer to invoke the synchronous acquisition session, thereby
keeping all widget access on Qt's GUI thread.
"""
from __future__ import annotations

import time
from pathlib import Path

from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFileDialog, QGridLayout, QGroupBox,
    QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
    QPlainTextEdit, QSpinBox, QVBoxLayout, QWidget,
)

from polydaq.acquisition.models import AcquisitionState
from polydaq.acquisition.session import AcquisitionSession
from polydaq.config.default import build_default_config
from polydaq.gui.plot_widget import LivePlotWidget
from polydaq.gui.presenter import build_main_window_model
from polydaq.hardware.device import PolyDAQDevice
from polydaq.io.csv_writer import CsvDataWriter
from polydaq.simulation.text_protocol import SimulatedTextTransport


class MainWindow(QMainWindow):
    """Present PolyDAQ controls and coordinate a single acquisition session."""

    def __init__(self, *, simulated: bool = True, parent=None):
        """Build the configured interface and prepare, but do not start, hardware."""
        super().__init__(parent)
        self.config = build_default_config()
        self.model = build_main_window_model(self.config)
        self.simulated = simulated
        self.session: AcquisitionSession | None = None
        self.device: PolyDAQDevice | None = None
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._acquire_once)
        self._channel_checks: dict[str, QCheckBox] = {}
        self._channel_names: dict[str, QLineEdit] = {}
        self._value_labels: dict[str, QLabel] = {}
        self._plots: list[LivePlotWidget] = []
        self._build_interface()
        self._set_recording_state(False)

    def _build_interface(self) -> None:
        """Construct the window from the GUI-neutral presentation model."""
        self.setWindowTitle("PolyDAQ modernized prototype — Python 3")
        central = QWidget(self)
        outer = QHBoxLayout(central)
        outer.addLayout(self._build_control_column(), 0)
        outer.addLayout(self._build_plot_column(), 1)
        self.setCentralWidget(central)
        self.resize(1180, 760)

    def _build_control_column(self) -> QVBoxLayout:
        """Create the left-hand settings, channels, timing, and status controls."""
        column = QVBoxLayout()
        column.addWidget(self._build_initial_settings())
        column.addWidget(self._build_channel_box())
        column.addWidget(self._build_time_box())
        column.addWidget(self._build_record_box())
        column.addWidget(self._build_status_box(), 1)
        return column

    def _build_initial_settings(self) -> QGroupBox:
        """Create port and output-file controls."""
        box = QGroupBox("Initial Settings")
        layout = QGridLayout(box)
        self.port_combo = QComboBox()
        self.port_combo.addItems(["Simulator"] if self.simulated else ["Choose Port"])
        self.filename_edit = QLineEdit(time.strftime("%a_%m.%d.%y_%I.%M%p"))
        choose = QPushButton("Choose File")
        choose.clicked.connect(self._choose_file)
        layout.addWidget(QLabel("DAQ Port:"), 0, 0)
        layout.addWidget(self.port_combo, 0, 1)
        layout.addWidget(QLabel("File Name:"), 1, 0)
        layout.addWidget(self.filename_edit, 1, 1)
        layout.addWidget(choose, 2, 0, 1, 2)
        return box

    def _build_channel_box(self) -> QGroupBox:
        """Create channel rows dynamically from the active configuration."""
        box = QGroupBox("Channels to Record")
        layout = QGridLayout(box)
        for row_index, row in enumerate(self.model.channel_rows):
            check = QCheckBox(row.abbreviation)
            edit = QLineEdit(row.default_name)
            value = QLabel("--")
            value.setMinimumWidth(70)
            check.toggled.connect(edit.setEnabled)
            edit.setEnabled(False)
            self._channel_checks[row.command] = check
            self._channel_names[row.command] = edit
            self._value_labels[row.command] = value
            layout.addWidget(check, row_index, 0)
            layout.addWidget(edit, row_index, 1)
            layout.addWidget(value, row_index, 2)
        return box

    def _build_time_box(self) -> QGroupBox:
        """Create sampling interval and optional automatic stop controls."""
        box = QGroupBox("Time Parameters")
        layout = QGridLayout(box)
        self.rate_combo = QComboBox()
        for rate in self.model.sample_rates:
            self.rate_combo.addItem(f"{rate:g} s", rate)
        self.rate_combo.setCurrentText("0.5 s")
        self.auto_stop_check = QCheckBox("Auto Stop")
        self.auto_stop_seconds = QSpinBox()
        self.auto_stop_seconds.setRange(1, 86400)
        self.auto_stop_seconds.setValue(60)
        self.auto_stop_seconds.setEnabled(False)
        self.auto_stop_check.toggled.connect(self.auto_stop_seconds.setEnabled)
        layout.addWidget(QLabel("Data Sampling Time:"), 0, 0)
        layout.addWidget(self.rate_combo, 0, 1)
        layout.addWidget(self.auto_stop_check, 1, 0)
        layout.addWidget(self.auto_stop_seconds, 1, 1)
        return box

    def _build_record_box(self) -> QGroupBox:
        """Create the prominent start and stop controls used in the legacy UI."""
        box = QGroupBox()
        layout = QHBoxLayout(box)
        self.record_button = QPushButton("Record")
        self.stop_button = QPushButton("Stop & Save")
        self.record_button.clicked.connect(self.start_recording)
        self.stop_button.clicked.connect(self.stop_recording)
        layout.addWidget(self.record_button)
        layout.addWidget(self.stop_button)
        return box

    def _build_status_box(self) -> QGroupBox:
        """Create the read-only status log."""
        box = QGroupBox("Status")
        layout = QVBoxLayout(box)
        self.status = QPlainTextEdit()
        self.status.setReadOnly(True)
        self.status.setPlainText("Ready. Simulator selected." if self.simulated else "Ready.")
        layout.addWidget(self.status)
        return box

    def _build_plot_column(self) -> QVBoxLayout:
        """Create one isolated plotting widget for every configured plot."""
        column = QVBoxLayout()
        colors = {row.command: row.color_name for row in self.model.channel_rows}
        for panel in self.model.plot_panels:
            plot = LivePlotWidget(panel, colors)
            self._plots.append(plot)
            column.addWidget(plot, 1)
        return column

    def _selected_channels(self):
        """Return configured channel definitions selected by the user."""
        return tuple(
            channel for channel in self.config.iter_channels()
            if self._channel_checks[channel.command].isChecked()
        )

    def start_recording(self) -> None:
        """Validate settings, initialize the device, and begin timed acquisition."""
        channels = self._selected_channels()
        if not channels:
            QMessageBox.warning(self, "PolyDAQ", "Select at least one channel.")
            return
        try:
            transport = SimulatedTextTransport() if self.simulated else self._real_transport()
            self.device = PolyDAQDevice(transport, self.config.station, self.config.oversampling)
            version = self.device.initialize()
            output = self._output_path()
            output.parent.mkdir(parents=True, exist_ok=True)
            sink = CsvDataWriter(output)
            self.session = AcquisitionSession(
                device=self.device,
                channels=channels,
                sample_interval=float(self.rate_combo.currentData()),
                sink=sink,
                auto_stop_seconds=float(self.auto_stop_seconds.value()) if self.auto_stop_check.isChecked() else None,
            )
            self.session.start()
            for plot in self._plots:
                plot.clear()
                plot.set_visible_seconds(self.config.x_max - self.config.x_min)
            self._timer.start(max(1, round(self.session.sample_interval * 1000)))
            self.status.appendPlainText(f"Connected: {version}")
            self.status.appendPlainText(f"Recording to {output}")
            self._set_recording_state(True)
        except Exception as exc:
            self._report_error("Could not start acquisition", exc)

    def stop_recording(self) -> None:
        """Stop acquisition, close resources, and restore editable controls."""
        self._timer.stop()
        if self.session:
            self.session.stop()
        if self.device:
            self.device.close()
        self.status.appendPlainText("Recording stopped and data file closed.")
        self._set_recording_state(False)

    def _acquire_once(self) -> None:
        """Acquire one sample on the GUI thread and distribute it to the view."""
        if not self.session:
            return
        try:
            sample = self.session.acquire_once()
            values = {channel.command: value for channel, value in zip(self.session.channels, sample.values)}
            for command, value in values.items():
                self._value_labels[command].setText(f"{value:.3f}")
            for plot in self._plots:
                plot.append_values(sample.elapsed_seconds, values)
            if self.session.state is not AcquisitionState.RUNNING:
                self.stop_recording()
        except Exception as exc:
            self._timer.stop()
            self._report_error("Acquisition failed", exc)
            self._set_recording_state(False)

    def _output_path(self) -> Path:
        """Resolve the configured output directory and user-entered file name."""
        name = self.filename_edit.text().strip() or time.strftime("%Y%m%d_%H%M%S")
        suffix = "." + self.model.file_extension.lstrip(".")
        if not name.endswith(suffix):
            name += suffix
        return self.model.default_directory / name

    def _choose_file(self) -> None:
        """Allow the user to choose a destination while retaining the familiar field."""
        chosen, _ = QFileDialog.getSaveFileName(
            self, "Choose PolyDAQ data file", str(self._output_path()), "CSV files (*.csv)"
        )
        if chosen:
            path = Path(chosen)
            self.filename_edit.setText(path.stem)

    def _set_recording_state(self, recording: bool) -> None:
        """Enable or disable controls according to acquisition state."""
        self.record_button.setEnabled(not recording)
        self.stop_button.setEnabled(recording)
        self.port_combo.setEnabled(not recording)
        self.filename_edit.setEnabled(not recording)
        self.rate_combo.setEnabled(not recording)
        self.auto_stop_check.setEnabled(not recording)
        for check in self._channel_checks.values():
            check.setEnabled(not recording)

    def _report_error(self, heading: str, error: Exception) -> None:
        """Record an error in the status panel and display a concise dialog."""
        message = f"{heading}: {error}"
        self.status.appendPlainText(message)
        QMessageBox.critical(self, "PolyDAQ", message)

    @staticmethod
    def _real_transport():
        """Create the real transport in a later Stage 3 hardware integration step."""
        raise NotImplementedError("Real serial-port selection is not connected in this prototype")

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt callback spelling
        """Ensure files and the serial device are closed when the window exits."""
        if self.session and self.session.state is AcquisitionState.RUNNING:
            self.stop_recording()
        event.accept()
