"""Tests for Stage 4 application-level acquisition coordination."""
from __future__ import annotations

from dataclasses import replace

from polydaq.config.default import build_default_config
from polydaq.controller import AcquisitionController, RecordingState, StartRecordingRequest
from polydaq.hardware.ports import DeviceEndpoint
from polydaq.simulation.text_protocol import SimulatedTextTransport


def _simulator_factory(endpoint, baud_rate):
    """Return a deterministic simulator while recording factory arguments."""

    assert endpoint == DeviceEndpoint.simulator()
    assert baud_rate == 115200
    return SimulatedTextTransport()


def test_controller_records_one_sample_and_returns_to_ready(tmp_path) -> None:
    """Exercise configuration through protocol simulation and CSV output."""

    config = build_default_config()
    channel = replace(next(config.iter_channels()), name="Renamed temperature")
    controller = AcquisitionController(config, transport_factory=_simulator_factory)
    request = StartRecordingRequest(
        endpoint=DeviceEndpoint.simulator(),
        channels=(channel,),
        sample_interval=0.5,
        output_path=tmp_path / "sample.csv",
    )

    version = controller.start(request)
    sample = controller.acquire_once()
    controller.stop()

    assert "PolyDAQ" in version
    assert len(sample.values) == 1
    assert controller.state is RecordingState.READY
    output = (tmp_path / "sample.csv").read_text(encoding="utf-8")
    assert "Renamed temperature" in output


def test_controller_enters_error_state_when_transport_creation_fails(tmp_path) -> None:
    """Make connection failures explicit rather than leaving partial state."""

    config = build_default_config()

    def fail(endpoint, baud_rate):
        raise OSError("serial adapter unavailable")

    controller = AcquisitionController(config, transport_factory=fail)
    request = StartRecordingRequest(
        endpoint=DeviceEndpoint.simulator(),
        channels=(next(config.iter_channels()),),
        sample_interval=1.0,
        output_path=tmp_path / "unused.csv",
    )

    try:
        controller.start(request)
    except OSError:
        pass
    else:  # pragma: no cover - assertion aid
        raise AssertionError("Expected transport failure")

    assert controller.state is RecordingState.ERROR
    assert isinstance(controller.last_error, OSError)
    controller.reset_error()
    assert controller.state is RecordingState.READY
