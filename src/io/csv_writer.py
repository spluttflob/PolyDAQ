"""Legacy-compatible PolyDAQ CSV writer."""
from __future__ import annotations
import csv
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, TextIO
from polydaq.acquisition.models import Sample
from polydaq.models import ChannelDefinition

@dataclass(slots=True)
class CsvDataWriter:
    path: Path
    now: Callable[[], datetime] = datetime.now
    _file: TextIO | None = field(init=False, default=None)
    _writer: csv.writer | None = field(init=False, default=None)

    def start(self, channels: tuple[ChannelDefinition, ...]) -> None:
        if self._file is not None:
            raise RuntimeError("CSV writer is already open")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._file = self.path.open("w", newline="", encoding="utf-8")
        self._writer = csv.writer(self._file, lineterminator="\n")
        begun = self.now().strftime("%m/%d/%y at %I:%M%p").lower()
        self._file.write(f"PolyDAQ data collection, begun:,{begun}\n")
        self._writer.writerow(["time (s)", *(channel.name for channel in channels)])
        self._file.flush()

    def write(self, sample: Sample) -> None:
        if self._writer is None or self._file is None:
            raise RuntimeError("CSV writer has not been started")
        self._writer.writerow([sample.elapsed_seconds, *sample.values])
        self._file.flush()

    def close(self) -> None:
        if self._file is not None:
            self._file.close()
            self._file = None
            self._writer = None
