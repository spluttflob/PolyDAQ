"""Pure calibration functions extracted from the legacy configuration module."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


class CalibrationError(ValueError):
    """Raised when a station or channel has no calibration definition."""


@dataclass(frozen=True, slots=True)
class Quadratic:
    a: float
    b: float
    c: float

    def __call__(self, reading: int | float) -> float:
        return self.a * reading**2 + self.b * reading + self.c


_TC_OFFSETS: dict[str, tuple[float, ...]] = {
    "9": (1.24974, 1.2539, 1.25475, 1.25475, 1.25375),
    "8": (1.2522, 1.24965, 1.249, 1.25397, 1.249),
    "7": (1.25, 1.25015, 1.246, 1.250615, 1.24885),
    "6": (1.24775, 1.2534, 1.25125, 1.252265, 1.252),
}

_MV_LOW: dict[str, tuple[Quadratic, ...]] = {
    "E": (
        Quadratic(-1.71396e-5, 0.01136, -0.1793),
        Quadratic(-1.80897e-5, 0.011422, -0.1881),
        Quadratic(-9.0919e-6, 0.010041, -0.20884),
        Quadratic(-1.42525e-5, 0.010877, -0.1957),
        Quadratic(-6.5858e-6, 0.009567, -0.25476),
    ),
    "F": (
        Quadratic(-1.03404e-5, 0.010282, -0.21979),
        Quadratic(-1.95506e-5, 0.011726, -0.18104),
        Quadratic(-1.2052e-5, 0.01053, -0.19212),
        Quadratic(-1.75013e-5, 0.011398, -0.17914),
        Quadratic(-2.37306e-5, 0.012318, -0.16209),
    ),
}

_MV_HIGH: dict[str, tuple[Quadratic, ...]] = {
    "E": (
        Quadratic(-4.5337e-9, 0.008051, -0.04801),
        Quadratic(2.0686e-9, 0.0080179, -0.030353),
        Quadratic(1.6738e-9, 0.0080214, -0.09074),
        Quadratic(1.791559e-9, 0.0080229, -0.05407),
        Quadratic(1.9942e-9, 0.0080173, -0.15493),
    ),
    "F": (
        Quadratic(-3.72858e-9, 0.008067, -0.13588),
        Quadratic(5.69066e-10, 0.008031, -0.02149),
        Quadratic(1.57139e-9, 0.008028, -0.06840),
        Quadratic(1.24726e-9, 0.008034, -0.03039),
        Quadratic(1.39109e-9, 0.008028, 0.02078),
    ),
}


def calibrate(reading: int | float, command: str, station: int) -> float:
    """Convert a raw 12-bit A/D reading to engineering units.

    The equations intentionally reproduce `new_config.calibrationEquation`.
    """
    if station not in range(1, 6):
        raise CalibrationError(f"Unsupported station: {station}")

    index = station - 1
    if command in _TC_OFFSETS:
        return reading * 3.3 / 4095 / 0.005 - _TC_OFFSETS[command][index] / 0.005
    if command in {"A", "B"}:
        return reading * 0.00513 - 8.8537
    if command in {"E", "F"}:
        equations = _MV_LOW if reading <= 150 else _MV_HIGH
        return equations[command][index](reading)

    raise CalibrationError(f"Unsupported channel command: {command!r}")
