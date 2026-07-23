from pathlib import Path

import pytest

from polydaq.config.default import build_default_config


def test_default_layout_matches_current_polydaq() -> None:
    config = build_default_config(home=Path("/home/pi"))

    assert config.station == 5
    assert config.baud_rate == 115200
    assert config.oversampling == 10
    assert config.data_directory == Path("/home/pi/Desktop/PolyDAQ_Data_Files")
    assert [plot.name for plot in config.plots] == [
        "Thermocouples (Type K)",
        "Voltages (-8 to +8V)",
        "Millivoltages (0 to +30mV)  POSITIVE V ONLY",
    ]
    assert [channel.command for channel in config.iter_channels()] == list("9876ABEF")
    assert [channel.abbreviation for channel in config.iter_channels()] == [
        "T1", "T2", "T3", "T4", "V1", "V2", "M1", "M2"
    ]


def test_layout_can_select_another_station_without_gui_changes() -> None:
    assert build_default_config(station=1).station == 1


def test_invalid_station_is_rejected() -> None:
    with pytest.raises(ValueError):
        build_default_config(station=0)
