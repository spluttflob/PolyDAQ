"""GUI-independent coordination of recording sessions.

The controller translates user intentions into operations on the device,
acquisition session, and CSV writer.  Qt widgets and timers remain in the view;
serial protocol details remain in the hardware package.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import Callable

from polydaq.acquisition.models import AcquisitionState, Sample
from polydaq.acquisition.session import AcquisitionSession
from polydaq.hardware.device import PolyDAQDevice
from polydaq.hardware.ports import DeviceEndpoint, EndpointKind
from polydaq.hardware.transport import SerialTransport, Transport
from polydaq.io.csv_writer import CsvDataWriter
from polydaq.models import ApplicationConfig, ChannelDefinition
from polydaq.simulation.text_protocol import SimulatedTextTransport


class RecordingState(Enum):
    """Represent the application-level recording lifecycle."""

    DISCONNECTED = auto()
    READY = auto()
    RECORDING = auto()
    STOPPING = auto()
    ERROR = auto()


@dataclass(frozen=True, slots=True)
class StartRecordingRequest:
    """Collect validated settings needed to begin one recording."""

    endpoint: DeviceEndpoint
    channels: tuple[ChannelDefinition, ...]
    sample_interval: float
    output_path: Path
    auto_stop_seconds: float | None = None


TransportFactory = Callable[[DeviceEndpoint, int], Transport]


class AcquisitionController:
    """Coordinate a single recording without depending on Qt classes."""

    def __init__(
        self,
        config: ApplicationConfig,
        *,
        transport_factory: TransportFactory | None = None,
    ) -> None:
        """Prepare a controller for the supplied instrument configuration."""

        self.config = config
        self._transport_factory = transport_factory or self._default_transport_factory
        self.state = RecordingState.READY
        self.session: AcquisitionSession | None = None
        self.device: PolyDAQDevice | None = None
        self.last_error: Exception | None = None

    @property
    def sample_interval(self) -> float | None:
        """Return the active sampling interval, if recording has started."""

        return self.session.sample_interval if self.session else None

    def start(self, request: StartRecordingRequest) -> str:
        """Open the selected source and start a CSV-backed acquisition session.

        Returns
        -------
        str
            Firmware version text, or a simulator version string.
        """

        if self.state is RecordingState.RECORDING:
            raise RuntimeError("A recording is already in progress")
        if not request.channels:
            raise ValueError("At least one channel must be selected")

        self.last_error = None
        try:
            request.output_path.parent.mkdir(parents=True, exist_ok=True)
            transport = self._transport_factory(request.endpoint, self.config.baud_rate)
            self.device = PolyDAQDevice(
                transport=transport,
                station=self.config.station,
                oversampling=self.config.oversampling,
            )
            version = self.device.initialize()
            self.session = AcquisitionSession(
                device=self.device,
                channels=request.channels,
                sample_interval=request.sample_interval,
                sink=CsvDataWriter(request.output_path),
                auto_stop_seconds=request.auto_stop_seconds,
            )
            self.session.start()
            self.state = RecordingState.RECORDING
            return version
        except Exception as exc:
            self.last_error = exc
            self.state = RecordingState.ERROR
            self._close_device()
            raise

    def acquire_once(self) -> Sample:
        """Acquire one complete sample from all selected channels."""

        if self.state is not RecordingState.RECORDING or self.session is None:
            raise RuntimeError("Acquisition is not recording")
        try:
            sample = self.session.acquire_once()
            if self.session.state is not AcquisitionState.RUNNING:
                self.stop()
            return sample
        except Exception as exc:
            self.last_error = exc
            self.state = RecordingState.ERROR
            self._close_device()
            raise

    def stop(self) -> None:
        """Stop the active session and release its transport safely."""

        if self.state is RecordingState.RECORDING:
            self.state = RecordingState.STOPPING
        if self.session is not None:
            self.session.stop()
        self._close_device()
        self.state = RecordingState.READY

    def reset_error(self) -> None:
        """Return an error-state controller to the ready state."""

        if self.state is RecordingState.ERROR:
            self.last_error = None
            self.state = RecordingState.READY

    def _close_device(self) -> None:
        """Close the active device and clear runtime references."""

        if self.device is not None:
            self.device.close()
        self.device = None
        self.session = None

    @staticmethod
    def _default_transport_factory(endpoint: DeviceEndpoint, baud_rate: int) -> Transport:
        """Construct the transport corresponding to a selected endpoint."""

        if endpoint.kind is EndpointKind.SIMULATOR:
            return SimulatedTextTransport()
        if endpoint.kind is EndpointKind.SERIAL and endpoint.address:
            return SerialTransport(endpoint.address, baud_rate)
        raise ValueError(f"Unsupported or incomplete device endpoint: {endpoint!r}")
