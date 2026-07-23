"""Current PolyDAQ station and channel layout.

This replaces the split `PolyDAQ_config.txt`/`new_config.py` arrangement.  It is
ordinary Qt-independent Python data and can later be loaded from another source
without changing GUI or hardware code.
"""

from __future__ import annotations

from pathlib import Path

from polydaq.models import ApplicationConfig, ChannelDefinition, PlotDefinition


def build_default_config(*, station: int = 5, home: Path | None = None) -> ApplicationConfig:
    home = Path.home() if home is None else Path(home)

    thermocouples = PlotDefinition(
        name="Thermocouples (Type K)",
        y_label="Temperature (°C)",
        y_min=0.0,
        y_max=100.0,
        channels=(
            ChannelDefinition("9", "Thermocouple 1", "T1", "yellow"),
            ChannelDefinition("8", "Thermocouple 2", "T2", "green"),
            ChannelDefinition("7", "Thermocouple 3", "T3", "red"),
            ChannelDefinition("6", "Thermocouple 4", "T4", "cyan"),
        ),
    )
    voltages = PlotDefinition(
        name="Voltages (-8 to +8V)",
        y_label="Voltage (V)",
        y_min=-10.0,
        y_max=10.0,
        channels=(
            ChannelDefinition("A", "Voltage 1", "V1", "darkyellow"),
            ChannelDefinition("B", "Voltage 2", "V2", "magenta"),
        ),
    )
    millivoltages = PlotDefinition(
        name="Millivoltages (0 to +30mV)  POSITIVE V ONLY",
        y_label="Voltage (mV)",
        y_min=0.0,
        y_max=30.0,
        x_label="Time (s)",
        channels=(
            ChannelDefinition("E", "Millivoltage 1", "M1", "red"),
            ChannelDefinition("F", "Millivoltage 2", "M2", "cyan"),
        ),
    )

    return ApplicationConfig(
        station=station,
        baud_rate=115200,
        oversampling=10,
        data_directory=home / "Desktop" / "PolyDAQ_Data_Files",
        data_file_extension="csv",
        sample_rates=(0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0),
        x_min=0.0,
        x_max=60.0,
        x_label="Time (s)",
        plots=(thermocouples, voltages, millivoltages),
    )


DEFAULT_CONFIG = build_default_config()
