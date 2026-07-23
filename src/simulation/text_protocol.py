"""In-memory simulator of the current firmware text protocol."""
from __future__ import annotations
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Callable, Iterable

RawSource = Callable[[str, int], int]

@dataclass(slots=True)
class SimulatedTextTransport:
    version: str = "PolyDAQ 2 simulated"
    source: RawSource | None = None
    timeout: float | None = 0.0
    oversampling: int = 1
    closed: bool = False
    writes: list[bytes] = field(default_factory=list)
    _read_buffer: bytearray = field(default_factory=bytearray)
    _line_buffer: deque[bytes] = field(default_factory=deque)
    _counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    _queued: dict[str, deque[bytes]] = field(default_factory=lambda: defaultdict(deque))

    def queue_response(self, command: str, response: bytes) -> None:
        self._queued[command].append(response)

    def write(self, data: bytes) -> int:
        if self.closed:
            raise OSError("Simulated device is disconnected")
        self.writes.append(data)
        text = data.decode("ascii", errors="strict").strip()
        if not text:
            return len(data)
        if text == "v":
            self._read_buffer.extend((self.version + "\r\n").encode("ascii"))
        elif text.startswith("O"):
            self.oversampling = int(text[1:])
        elif len(text) == 1:
            command = text
            if self._queued[command]:
                reply = self._queued[command].popleft()
            else:
                index = self._counts[command]
                self._counts[command] += 1
                value = self.source(command, index) if self.source else self._default_value(command, index)
                reply = f"{value}\r\n".encode("ascii")
            self._line_buffer.append(reply)
        return len(data)

    def read(self, size: int = 1) -> bytes:
        result = bytes(self._read_buffer[:size])
        del self._read_buffer[:size]
        return result

    def readline(self) -> bytes:
        return self._line_buffer.popleft() if self._line_buffer else b""

    def reset_input_buffer(self) -> None:
        self._line_buffer.clear()

    def close(self) -> None:
        self.closed = True

    @staticmethod
    def _default_value(command: str, index: int) -> int:
        bases = {"9": 1600, "8": 1610, "7": 1620, "6": 1630, "A": 1726, "B": 1800, "E": 1000, "F": 1200}
        return bases.get(command, 2048) + (index % 20)
