"""PyQt5 implementation of the familiar PolyDAQ main window.

The window is intentionally a view rather than the application itself.  It
constructs controls from configuration, collects user choices, delegates
recording operations to :class:`polydaq.controller.AcquisitionController`, and
renders samples returned by that controller.
"""
from __future__ import annotations

import time
from dataclasses import replace
from pathlib import Path

from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QCloseEvent
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from polydaq.controller import AcquisitionController, RecordingState, StartRecordingRequest
from polydaq.gui.plot_widget import LivePlotWidget
from polydaq.gui.presenter import build_main_window_model
from polydaq.hardware.ports import DeviceEndpoint, discover_serial_endpoints
from polydaq.models import ApplicationConfig, ChannelDefinition


class MainWindow(QMainWindow):
    """Present PolyDAQ controls while delegating application logic."""

    def __init__(
        self,
        *,
        config: ApplicationConfig,
        controller: AcquisitionController,
        parent=None,
    ) -> None:
        """Build a main window from injected configuration and services."""

        super().__init__(parent)
        self.config = config
        self.model = build_main_window_model(config)
        self.controller = controller
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._acquire_once)
        self._channel_checks: dict[str, QCheckBox] = {}
        self._channel_names: dict[str, QLineEdit] = {}
        self._value_labels: dict[str, QLabel] = {}
        self._plots: list[LivePlotWidget] = []
        self._build_interface()
        self.refresh_device_list()
        self._apply_recording_state()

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
        """Create settings, channel, timing, recording, and status groups."""

        column = QVBoxLayout()
        column.addWidget(self._build_initial_settings())
        column.addWidget(self._build_channel_box())
        column.addWidget(self._build_time_box())
        column.addWidget(self._build_record_box())
        column.addWidget(self._build_status_box(), 1)
        return column

    def _build_initial_settings(self) -> QGroupBox:
        """Create selectable data-source and output-file controls."""

        box = QGroupBox("Initial Settings")
        layout = QGridLayout(box)
        self.port_combo = QComboBox()
        self.refresh_ports_button = QPushButton("Refresh Ports")
        self.refresh_ports_button.clicked.connect(self.refresh_device_list)
        self.filename_edit = QLineEdit(time.strftime("%a_%m.%d.%y_%I.%M%p"))
        choose = QPushButton("Choose File")
        choose.clicked.connect(self._choose_file)
        layout.addWidget(QLabel("DAQ Port:"), 0, 0)
        layout.addWidget(self.port_combo, 0, 1)
        layout.addWidget(self.refresh_ports_button, 0, 2)
        layout.addWidget(QLabel("File Name:"), 1, 0)
        layout.addWidget(self.filename_edit, 1, 1, 1, 2)
        layout.addWidget(choose, 2, 0, 1, 3)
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
        """Create sampling interval and optional automatic-stop controls."""

        box = QGroupBox("Time Parameters")
        layout = QGridLayout(box)
        self.rate_combo = QComboBox()
        for rate in self.model.sample_rates:
            self.rate_combo.addItem(f"{rate:g} s", rate)
        default_index = self.rate_combo.findData(0.5)
        if default_index >= 0:
            self.rate_combo.setCurrentIndex(default_index)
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
        """Create the prominent start and stop controls from the legacy UI."""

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
        """Create the read-only operational status log."""

        box = QGroupBox("Status")
        layout = QVBoxLayout(box)
        self.status = QPlainTextEdit()
        self.status.setReadOnly(True)
        self.status.setPlainText("Ready.")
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

    def refresh_device_list(self) -> None:
        """Refresh simulator and serial-port choices without losing selection."""

        previous = self.current_endpoint()
        endpoints = [DeviceEndpoint.simulator()]
        try:
            endpoints.extend(discover_serial_endpoints())
        except RuntimeError as exc:
            # Simulator operation remains useful without pyserial, so absence of
            # python3-serial is informative rather than fatal at startup.
            self.status.appendPlainText(str(exc))

        self.port_combo.clear()
        for endpoint in endpoints:
            self.port_combo.addItem(endpoint.label, endpoint)

        if previous is not None:
            for index in range(self.port_combo.count()):
                candidate = self.port_combo.itemData(index)
                if candidate == previous:
                    self.port_combo.setCurrentIndex(index)
                    break

    def current_endpoint(self) -> DeviceEndpoint | None:
        """Return the endpoint selected in the data-source combo box."""

        endpoint = self.port_combo.currentData()
        return endpoint if isinstance(endpoint, DeviceEndpoint) else None

    def selected_channels(self) -> tuple[ChannelDefinition, ...]:
        """Return selected channels with any user-edited display names applied."""

        selected: list[ChannelDefinition] = []
        for channel in self.config.iter_channels():
            if not self._channel_checks[channel.command].isChecked():
                continue
            edited_name = self._channel_names[channel.command].text().strip()
            selected.append(replace(channel, name=edited_name or channel.name))
        return tuple(selected)

    def start_recording(self) -> None:
        """Validate view settings and ask the controller to begin recording."""

        endpoint = self.current_endpoint()
        if endpoint is None:
            QMessageBox.warning(self, "PolyDAQ", "Choose a data source.")
            return
        channels = self.selected_channels()
        if not channels:
            QMessageBox.warning(self, "PolyDAQ", "Select at least one channel.")
            return

        output = self._output_path()
        request = StartRecordingRequest(
            endpoint=endpoint,
            channels=channels,
            sample_interval=float(self.rate_combo.currentData()),
            output_path=output,
            auto_stop_seconds=(
                float(self.auto_stop_seconds.value())
                if self.auto_stop_check.isChecked()
                else None
            ),
        )
        try:
            version = self.controller.start(request)
            for plot in self._plots:
                plot.clear()
                plot.set_visible_seconds(self.config.x_max - self.config.x_min)
            interval = self.controller.sample_interval
            assert interval is not None
            self._timer.start(max(1, round(interval * 1000)))
            self.status.appendPlainText(f"Connected: {version}")
            self.status.appendPlainText(f"Recording to {output}")
        except Exception as exc:
            self._report_error("Could not start acquisition", exc)
        finally:
            self._apply_recording_state()

    def stop_recording(self) -> None:
        """Stop acquisition, close resources, and restore editable controls."""

        self._timer.stop()
        self.controller.stop()
        self.status.appendPlainText("Recording stopped and data file closed.")
        self._apply_recording_state()

    def _acquire_once(self) -> None:
        """Acquire one sample and distribute its values to labels and plots."""

        try:
            session = self.controller.session
            sample = self.controller.acquire_once()
            if session is None:
                raise RuntimeError("Controller lost the active acquisition session")
            values = {
                channel.command: value
                for channel, value in zip(session.channels, sample.values)
            }
            for command, value in values.items():
                self._value_labels[command].setText(f"{value:.3f}")
            for plot in self._plots:
                plot.append_values(sample.elapsed_seconds, values)
            if self.controller.state is not RecordingState.RECORDING:
                self._timer.stop()
                self.status.appendPlainText("Automatic stop completed; data file closed.")
                self._apply_recording_state()
        except Exception as exc:
            self._timer.stop()
            self._report_error("Acquisition failed", exc)
            self._apply_recording_state()

    def _output_path(self) -> Path:
        """Resolve the configured output directory and entered file name."""

        name = self.filename_edit.text().strip() or time.strftime("%Y%m%d_%H%M%S")
        suffix = "." + self.model.file_extension.lstrip(".")
        if not name.endswith(suffix):
            name += suffix
        return self.model.default_directory / name

    def _choose_file(self) -> None:
        """Allow selection of a destination path through a standard dialog."""

        chosen, _ = QFileDialog.getSaveFileName(
            self,
            "Choose PolyDAQ data file",
            str(self._output_path()),
            "CSV files (*.csv)",
        )
        if chosen:
            path = Path(chosen)
            # The legacy interface exposes only a file-name field.  For now the
            # configured directory remains authoritative and the chosen stem is
            # copied into that field; destination flexibility is tracked for a
            # later UI-preservation decision.
            self.filename_edit.setText(path.stem)

    def _apply_recording_state(self) -> None:
        """Enable and disable controls based on the controller state."""

        recording = self.controller.state is RecordingState.RECORDING
        self.record_button.setEnabled(not recording)
        self.stop_button.setEnabled(recording)
        self.port_combo.setEnabled(not recording)
        self.refresh_ports_button.setEnabled(not recording)
        self.filename_edit.setEnabled(not recording)
        self.rate_combo.setEnabled(not recording)
        self.auto_stop_check.setEnabled(not recording)
        self.auto_stop_seconds.setEnabled(
            not recording and self.auto_stop_check.isChecked()
        )
        for command, check in self._channel_checks.items():
            check.setEnabled(not recording)
            self._channel_names[command].setEnabled(
                not recording and check.isChecked()
            )

    def _report_error(self, heading: str, error: Exception) -> None:
        """Log an error and display a concise message to the user."""

        message = f"{heading}: {error}"
        self.status.appendPlainText(message)
        QMessageBox.critical(self, "PolyDAQ", message)

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt API name
        """Release recording resources before accepting a window close."""

        self._timer.stop()
        self.controller.stop()
        event.accept()
