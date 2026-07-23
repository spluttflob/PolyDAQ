from collections import deque

import pytest

from polydaq.hardware.device import (
    DeviceConnectionError,
    InvalidDeviceResponse,
    PolyDAQDevice,
)


class FakeTransport:
    def __init__(self, *, reads=(), lines=()):
        self.timeout = 0.0
        self.reads = deque(reads)
        self.lines = deque(lines)
        self.writes = []
        self.reset_count = 0
        self.closed = False

    def write(self, data: bytes) -> int:
        self.writes.append(data)
        return len(data)

    def read(self, size: int = 1) -> bytes:
        return self.reads.popleft() if self.reads else b""

    def readline(self) -> bytes:
        return self.lines.popleft() if self.lines else b""

    def reset_input_buffer(self) -> None:
        self.reset_count += 1

    def close(self) -> None:
        self.closed = True


def test_initialize_uses_python3_bytes_and_sets_oversampling() -> None:
    transport = FakeTransport(reads=[b"PolyDAQ 2.2\r\n"])
    device = PolyDAQDevice(transport, station=5, oversampling=10)

    assert device.initialize() == "PolyDAQ 2.2"
    assert transport.writes == [b"v", b"O10\n"]
    assert transport.timeout == 0.0


def test_initialize_fails_when_device_is_silent() -> None:
    device = PolyDAQDevice(FakeTransport(), station=5, oversampling=10)
    with pytest.raises(DeviceConnectionError):
        device.initialize()


def test_read_raw_flushes_then_reads_integer() -> None:
    transport = FakeTransport(lines=[b"2048\r\n"])
    device = PolyDAQDevice(transport, station=5, oversampling=10)

    assert device.read_raw("9") == 2048
    assert transport.writes == [b"9"]
    assert transport.reset_count == 1


def test_bad_response_is_explicit_instead_of_corrupting_array() -> None:
    device = PolyDAQDevice(FakeTransport(lines=[b"nonsense\n"]), station=5, oversampling=10)
    with pytest.raises(InvalidDeviceResponse):
        device.read_raw("9")
