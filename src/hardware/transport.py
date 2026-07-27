"""Transport boundary for real hardware and protocol-level simulation."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class Transport(Protocol):
    """Specify the byte-oriented operations required by ``PolyDAQDevice``."""

    timeout: float | None

    def write(self, data: bytes) -> int: ...
    def read(self, size: int = 1) -> bytes: ...
    def readline(self) -> bytes: ...
    def reset_input_buffer(self) -> None: ...
    def close(self) -> None: ...


class SerialTransport:
    """Adapt a ``pyserial.Serial`` instance to the PolyDAQ transport protocol."""

    def __init__(self, port: str, baud_rate: int, *, timeout: float = 0.0) -> None:
        """Open one serial port using the settings expected by the firmware."""

        try:
            import serial
        except ImportError as exc:  # pragma: no cover - environment-specific
            raise RuntimeError(
                "Real hardware access requires the apt package python3-serial."
            ) from exc

        self._serial = serial.Serial(
            port=port,
            baudrate=baud_rate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=timeout,
        )

    @property
    def timeout(self) -> float | None:
        """Return the current pyserial read timeout."""

        return self._serial.timeout

    @timeout.setter
    def timeout(self, value: float | None) -> None:
        """Update the pyserial read timeout."""

        self._serial.timeout = value

    def write(self, data: bytes) -> int:
        """Write protocol bytes to the serial adapter."""

        return self._serial.write(data)

    def read(self, size: int = 1) -> bytes:
        """Read up to ``size`` bytes from the serial adapter."""

        return self._serial.read(size)

    def readline(self) -> bytes:
        """Read one firmware response terminated by a line ending."""

        return self._serial.readline()

    def reset_input_buffer(self) -> None:
        """Discard stale bytes before issuing a channel command."""

        self._serial.reset_input_buffer()

    def close(self) -> None:
        """Close the underlying operating-system serial device."""

        self._serial.close()
