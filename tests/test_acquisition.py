from pathlib import Path
import pytest
from polydaq.acquisition import AcquisitionSession, AcquisitionState
from polydaq.config.default import build_default_config
from polydaq.hardware.device import InvalidDeviceResponse, PolyDAQDevice
from polydaq.io import CsvDataWriter
from polydaq.simulation import SimulatedTextTransport

class Clock:
    def __init__(self) -> None: self.value = 100.0
    def __call__(self) -> float: return self.value

def make_session(tmp_path: Path, clock: Clock, *, auto_stop=None):
    config = build_default_config(home=tmp_path)
    channels = tuple(config.iter_channels())[:2]
    transport = SimulatedTextTransport(source=lambda command, index: 1600 + index)
    device = PolyDAQDevice(transport, config.station, config.oversampling)
    sink = CsvDataWriter(tmp_path / "run.csv")
    return AcquisitionSession(device, channels, 0.1, sink, auto_stop, clock)

def test_session_collects_calibrated_samples_and_writes_file(tmp_path: Path) -> None:
    clock = Clock()
    session = make_session(tmp_path, clock)
    session.start()
    clock.value = 100.5
    sample = session.acquire_once()
    session.stop()
    assert session.state is AcquisitionState.STOPPED
    assert sample.elapsed_seconds == pytest.approx(0.5)
    assert len(sample.values) == 2
    assert len(session.samples) == 1
    assert (tmp_path / "run.csv").exists()

def test_auto_stop_closes_session_after_threshold(tmp_path: Path) -> None:
    clock = Clock()
    session = make_session(tmp_path, clock, auto_stop=1.0)
    session.start()
    clock.value = 101.0
    session.acquire_once()
    assert session.state is AcquisitionState.STOPPED

def test_invalid_response_fails_cleanly_instead_of_corrupting_buffer(tmp_path: Path) -> None:
    config = build_default_config(home=tmp_path)
    channel = next(config.iter_channels())
    transport = SimulatedTextTransport()
    transport.queue_response(channel.command, b"nonsense\n")
    session = AcquisitionSession(PolyDAQDevice(transport, 5, 10), (channel,), 0.1)
    session.start()
    with pytest.raises(InvalidDeviceResponse):
        session.acquire_once()
    assert session.state is AcquisitionState.FAILED
    assert session.samples == []
    assert len(session.errors) == 1

def test_session_rejects_no_channels() -> None:
    with pytest.raises(ValueError, match="At least one channel"):
        AcquisitionSession(PolyDAQDevice(SimulatedTextTransport(), 5, 10), (), 0.1)
