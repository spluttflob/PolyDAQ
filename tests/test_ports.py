"""Tests for GUI-neutral device endpoint descriptions."""
from polydaq.hardware.ports import DeviceEndpoint, EndpointKind


def test_simulator_endpoint_is_complete_and_stable() -> None:
    """Keep simulator selection independent of host serial packages."""

    endpoint = DeviceEndpoint.simulator()
    assert endpoint.kind is EndpointKind.SIMULATOR
    assert endpoint.label == "Simulator"
    assert endpoint.address is None
