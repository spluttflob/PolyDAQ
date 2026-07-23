import pytest

from polydaq.calibration import CalibrationError, calibrate


@pytest.mark.parametrize("station", range(1, 6))
@pytest.mark.parametrize("command", list("9876ABEF"))
@pytest.mark.parametrize("reading", [0, 100, 150, 151, 2048, 4095])
def test_all_current_calibrations_return_numbers(station, command, reading) -> None:
    assert isinstance(calibrate(reading, command, station), float)


def test_known_station_5_thermocouple_equation() -> None:
    expected = 2048 * 3.3 / 4095 / 0.005 - 1.25375 / 0.005
    assert calibrate(2048, "9", 5) == pytest.approx(expected)


def test_millivoltage_boundary_uses_low_equation_at_150() -> None:
    low = -6.5858e-6 * 150**2 + 0.009567 * 150 - 0.25476
    high = 1.9942e-9 * 151**2 + 0.0080173 * 151 - 0.15493
    assert calibrate(150, "E", 5) == pytest.approx(low)
    assert calibrate(151, "E", 5) == pytest.approx(high)


def test_unknown_command_is_explicit_error() -> None:
    with pytest.raises(CalibrationError):
        calibrate(100, "X", 5)
