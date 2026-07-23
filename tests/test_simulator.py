from polydaq.hardware.device import PolyDAQDevice
from polydaq.simulation import SimulatedTextTransport

def test_simulator_implements_version_oversampling_and_channel_reading() -> None:
    transport = SimulatedTextTransport(source=lambda command, index: 1000 + index)
    device = PolyDAQDevice(transport, station=5, oversampling=10)
    assert device.initialize() == "PolyDAQ 2 simulated"
    assert transport.oversampling == 10
    assert device.read_raw("9") == 1000
    assert device.read_raw("9") == 1001

def test_simulator_can_inject_malformed_firmware_response() -> None:
    transport = SimulatedTextTransport()
    transport.queue_response("9", b"bad\r\n")
    device = PolyDAQDevice(transport, station=5, oversampling=10)
    import pytest
    from polydaq.hardware.device import InvalidDeviceResponse
    with pytest.raises(InvalidDeviceResponse):
        device.read_raw("9")
