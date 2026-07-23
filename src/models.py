"""Qt-independent domain models for PolyDAQ configuration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True, slots=True)
class ChannelDefinition:
    command: str
    name: str
    abbreviation: str
    color: str

    def __post_init__(self) -> None:
        if len(self.command) != 1:
            raise ValueError("A channel command must be exactly one character")
        if not self.name.strip():
            raise ValueError("A channel name must not be empty")
        if not self.abbreviation.strip():
            raise ValueError("A channel abbreviation must not be empty")


@dataclass(frozen=True, slots=True)
class PlotDefinition:
    name: str
    y_label: str
    y_min: float
    y_max: float
    channels: tuple[ChannelDefinition, ...]
    x_label: str | None = None

    def __post_init__(self) -> None:
        if self.y_min >= self.y_max:
            raise ValueError(f"Invalid Y range for {self.name!r}")
        if not self.channels:
            raise ValueError(f"Plot {self.name!r} must contain at least one channel")


@dataclass(frozen=True, slots=True)
class ApplicationConfig:
    station: int
    baud_rate: int
    oversampling: int
    data_directory: Path
    data_file_extension: str
    sample_rates: tuple[float, ...]
    x_min: float
    x_max: float
    x_label: str
    plots: tuple[PlotDefinition, ...]

    def __post_init__(self) -> None:
        if self.station not in range(1, 6):
            raise ValueError("Station must be in the range 1..5")
        if self.baud_rate <= 0:
            raise ValueError("Baud rate must be positive")
        if not 0 <= self.oversampling <= 99:
            raise ValueError("Oversampling must be in the range 0..99")
        if self.x_min >= self.x_max:
            raise ValueError("Invalid X-axis range")
        if not self.sample_rates or any(rate <= 0 for rate in self.sample_rates):
            raise ValueError("Sample rates must all be positive")

        commands = [channel.command for channel in self.iter_channels()]
        if len(commands) != len(set(commands)):
            raise ValueError("Channel commands must be unique")

    def iter_channels(self) -> Iterable[ChannelDefinition]:
        for plot in self.plots:
            yield from plot.channels

    def channel_for_command(self, command: str) -> ChannelDefinition:
        for channel in self.iter_channels():
            if channel.command == command:
                return channel
        raise KeyError(command)
