"""GUI-independent presentation logic for the PolyDAQ main window.

The classes in this module translate the flexible application configuration into
simple view models.  They deliberately contain no Qt imports, which keeps the
layout policy testable on machines where the GUI toolkit is not installed.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from polydaq.models import ApplicationConfig, ChannelDefinition, PlotDefinition


@dataclass(frozen=True, slots=True)
class ChannelRowModel:
    """Describe one selectable channel row in the main window."""

    command: str
    abbreviation: str
    default_name: str
    color_name: str
    plot_name: str


@dataclass(frozen=True, slots=True)
class PlotPanelModel:
    """Describe one plot panel without depending on a plotting toolkit."""

    name: str
    y_label: str
    y_min: float
    y_max: float
    x_label: str | None
    channel_commands: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MainWindowModel:
    """Collect all data required to construct the main PolyDAQ window."""

    channel_rows: tuple[ChannelRowModel, ...]
    plot_panels: tuple[PlotPanelModel, ...]
    sample_rates: tuple[float, ...]
    default_directory: Path
    file_extension: str


def build_main_window_model(config: ApplicationConfig) -> MainWindowModel:
    """Create a GUI-neutral description of the configured PolyDAQ interface.

    The function is intentionally data driven.  Adding a plot or channel to the
    configuration automatically adds the corresponding GUI controls; no numbered
    ``T1``/``T2`` callback methods are required.
    """

    rows: list[ChannelRowModel] = []
    panels: list[PlotPanelModel] = []
    for plot in config.plots:
        panels.append(_plot_model(plot))
        rows.extend(_channel_models(plot))
    return MainWindowModel(
        channel_rows=tuple(rows),
        plot_panels=tuple(panels),
        sample_rates=config.sample_rates,
        default_directory=config.data_directory,
        file_extension=config.data_file_extension,
    )


def _channel_models(plot: PlotDefinition) -> Iterable[ChannelRowModel]:
    """Yield channel rows for one configured plot."""

    for channel in plot.channels:
        yield ChannelRowModel(
            command=channel.command,
            abbreviation=channel.abbreviation,
            default_name=channel.name,
            color_name=channel.color,
            plot_name=plot.name,
        )


def _plot_model(plot: PlotDefinition) -> PlotPanelModel:
    """Convert a domain plot definition to a presentation model."""

    return PlotPanelModel(
        name=plot.name,
        y_label=plot.y_label,
        y_min=plot.y_min,
        y_max=plot.y_max,
        x_label=plot.x_label,
        channel_commands=tuple(channel.command for channel in plot.channels),
    )
