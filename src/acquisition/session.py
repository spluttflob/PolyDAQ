"""Behavior-preserving acquisition session with no GUI dependencies."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Iterable, Protocol

from polydaq.acquisition.models import AcquisitionError, AcquisitionState, Sample
from polydaq.hardware.device import InvalidDeviceResponse, PolyDAQDevice
from polydaq.models import ChannelDefinition

class SampleSink(Protocol):
    def start(self, channels: tuple[ChannelDefinition, ...]) -> None: ...
    def write(self, sample: Sample) -> None: ...
    def close(self) -> None: ...

@dataclass(slots=True)
class AcquisitionSession:
    device: PolyDAQDevice
    channels: tuple[ChannelDefinition, ...]
    sample_interval: float
    sink: SampleSink | None = None
    auto_stop_seconds: float | None = None
    clock: Callable[[], float] = __import__("time").monotonic
    state: AcquisitionState = field(init=False, default=AcquisitionState.IDLE)
    samples: list[Sample] = field(init=False, default_factory=list)
    errors: list[AcquisitionError] = field(init=False, default_factory=list)
    _start_time: float | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        if not self.channels:
            raise ValueError("At least one channel must be selected")
        if self.sample_interval <= 0:
            raise ValueError("Sample interval must be positive")
        if self.auto_stop_seconds is not None and self.auto_stop_seconds <= 0:
            raise ValueError("Auto-stop duration must be positive")

    def start(self) -> None:
        if self.state is AcquisitionState.RUNNING:
            raise RuntimeError("Acquisition is already running")
        self.samples.clear()
        self.errors.clear()
        self._start_time = self.clock()
        if self.sink:
            self.sink.start(self.channels)
        self.state = AcquisitionState.RUNNING

    def acquire_once(self) -> Sample:
        if self.state is not AcquisitionState.RUNNING or self._start_time is None:
            raise RuntimeError("Acquisition is not running")
        elapsed = self.clock() - self._start_time
        values: list[float] = []
        for channel in self.channels:
            try:
                values.append(self.device.read_calibrated(channel.command))
            except InvalidDeviceResponse as exc:
                self.errors.append(AcquisitionError(elapsed, channel.command, str(exc)))
                self.state = AcquisitionState.FAILED
                self._close_sink()
                raise
        sample = Sample(elapsed, tuple(values))
        self.samples.append(sample)
        if self.sink:
            self.sink.write(sample)
        if self.auto_stop_seconds is not None and elapsed >= self.auto_stop_seconds:
            self.stop()
        return sample

    def stop(self) -> None:
        if self.state is AcquisitionState.RUNNING:
            self.state = AcquisitionState.STOPPED
            self._close_sink()

    def _close_sink(self) -> None:
        if self.sink:
            self.sink.close()
