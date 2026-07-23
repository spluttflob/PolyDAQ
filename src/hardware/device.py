"""PolyDAQ device protocol, independent of threads and GUI code."""

from __future__ import annotations

from dataclasses import dataclass

from polydaq.calibration import calibrate
from polydaq.hardware.transport import Transport


class DeviceConnectionError(RuntimeError):
    pass


class InvalidDeviceResponse(ValueError):
    pass


@dataclass(slots=True)
class PolyDAQDevice:
    transport: Transport
    station: int
    oversampling: int

    def initialize(self) -> str:
        self.transport.timeout = 0.5
        self.transport.write(b"v")
        response = self.transport.read(32)
        self.transport.timeout = 0.0
        if not response:
            raise DeviceConnectionError("No response from PolyDAQ")
        self.transport.write(f"O{self.oversampling}\n".encode("ascii"))
        return response.decode("ascii", errors="replace").strip()

    def read_raw(self, command: str) -> int:
        if len(command) != 1:
            raise ValueError("Channel command must be one character")
        self.transport.timeout = 0.2
        self.transport.reset_input_buffer()
        self.transport.write(command.encode("ascii"))
        response = self.transport.readline()
        self.transport.timeout = 0.0
        try:
            return int(response.strip())
        except (TypeError, ValueError) as exc:
            raise InvalidDeviceResponse(
                f"Invalid response for channel {command!r}: {response!r}"
            ) from exc

    def read_calibrated(self, command: str) -> float:
        return calibrate(self.read_raw(command), command, self.station)

    def close(self) -> None:
        self.transport.close()
