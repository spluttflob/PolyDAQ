"""Configuration-driven channel controls for the PolyDAQ main window.

The original application represented each physical input with separately named
widgets and callbacks (``T1``, ``T2``, and so forth).  This module replaces that
pattern with reusable objects created from :class:`ChannelDefinition` values.
Consequently, adding, removing, or regrouping channels is a configuration
change rather than a main-window code change.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Iterable, Mapping

from PyQt5.QtWidgets import QCheckBox, QGridLayout, QGroupBox, QLabel, QLineEdit, QWidget

from polydaq.models import ChannelDefinition


class ChannelRow(QWidget):
    """Present selection, editable name, and live value for one channel.

    A row owns all widgets associated with one configured channel.  The main
    window therefore interacts with channels as domain objects instead of
    coordinating parallel dictionaries of check boxes, line edits, and labels.
    """

    def __init__(self, channel: ChannelDefinition, parent: QWidget | None = None) -> None:
        """Create a row initialized from a channel definition."""

        super().__init__(parent)
        self.channel = channel
        self.select_check = QCheckBox(channel.abbreviation)
        self.name_edit = QLineEdit(channel.name)
        self.value_label = QLabel("--")
        self.value_label.setMinimumWidth(70)

        layout = QGridLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.select_check, 0, 0)
        layout.addWidget(self.name_edit, 0, 1)
        layout.addWidget(self.value_label, 0, 2)

        self.select_check.toggled.connect(self._selection_changed)
        self._selection_changed(False)

    @property
    def command(self) -> str:
        """Return the firmware command identifying this channel."""

        return self.channel.command

    def selected_channel(self) -> ChannelDefinition | None:
        """Return an edited channel definition when the row is selected.

        User-entered names affect display and CSV headings but never alter the
        command, calibration, plot membership, or other instrument metadata.
        """

        if not self.select_check.isChecked():
            return None
        edited_name = self.name_edit.text().strip()
        return replace(self.channel, name=edited_name or self.channel.name)

    def set_recording_locked(self, locked: bool) -> None:
        """Prevent selection and naming changes while acquisition is active."""

        self.select_check.setEnabled(not locked)
        self.name_edit.setEnabled(not locked and self.select_check.isChecked())

    def set_value(self, value: float) -> None:
        """Display a calibrated channel value using legacy-compatible precision."""

        self.value_label.setText(f"{value:.3f}")

    def clear_value(self) -> None:
        """Restore the placeholder shown before a reading is available."""

        self.value_label.setText("--")

    def _selection_changed(self, selected: bool) -> None:
        """Enable channel-name editing only for a selected, unlocked row."""

        self.name_edit.setEnabled(selected and self.select_check.isEnabled())


class ChannelControlPanel(QGroupBox):
    """Own all configured channel rows and expose collection-level operations."""

    def __init__(
        self,
        channels: Iterable[ChannelDefinition],
        parent: QWidget | None = None,
    ) -> None:
        """Build one row for every channel, preserving configuration order."""

        super().__init__("Channels to Record", parent)
        self._rows: dict[str, ChannelRow] = {}
        layout = QGridLayout(self)

        for row_index, channel in enumerate(channels):
            if channel.command in self._rows:
                raise ValueError(f"Duplicate channel command: {channel.command!r}")
            row = ChannelRow(channel, self)
            self._rows[channel.command] = row
            layout.addWidget(row, row_index, 0)

    @property
    def commands(self) -> tuple[str, ...]:
        """Return configured commands in their visual order."""

        return tuple(self._rows)

    def selected_channels(self) -> tuple[ChannelDefinition, ...]:
        """Return selected channel definitions in configuration order."""

        selected = (
            row.selected_channel()
            for row in self._rows.values()
        )
        return tuple(channel for channel in selected if channel is not None)

    def set_recording_locked(self, locked: bool) -> None:
        """Apply the recording lock state to every channel row."""

        for row in self._rows.values():
            row.set_recording_locked(locked)

    def update_values(self, values: Mapping[str, float]) -> None:
        """Route calibrated values to matching channel rows.

        Unknown commands are ignored because a sample may originate from a
        broader configuration than the panel currently displays.
        """

        for command, value in values.items():
            row = self._rows.get(command)
            if row is not None:
                row.set_value(value)

    def clear_values(self) -> None:
        """Clear all live-value displays."""

        for row in self._rows.values():
            row.clear_value()
