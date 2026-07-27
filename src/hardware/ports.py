"""Discovery and description of PolyDAQ data sources.

The GUI consumes :class:`DeviceEndpoint` objects rather than raw serial-port
strings.  This keeps presentation details (labels shown to users) separate from
the values required to open a device and leaves room for future transports.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class EndpointKind(str, Enum):
    """Identify the transport represented by a device endpoint."""

    SIMULATOR = "simulator"
    SERIAL = "serial"


@dataclass(frozen=True, slots=True)
class DeviceEndpoint:
    """Describe one selectable source of PolyDAQ measurements."""

    kind: EndpointKind
    label: str
    address: str | None = None

    @classmethod
    def simulator(cls) -> "DeviceEndpoint":
        """Return the built-in protocol simulator endpoint."""

        return cls(EndpointKind.SIMULATOR, "Simulator")


def discover_serial_endpoints() -> tuple[DeviceEndpoint, ...]:
    """Return serial devices currently reported by ``pyserial``.

    Returns
    -------
    tuple[DeviceEndpoint, ...]
        Endpoints sorted by device path.  An empty tuple is normal when no USB
        serial adapter is attached.

    Raises
    ------
    RuntimeError
        If the Raspberry Pi OS / Debian package ``python3-serial`` is absent.
    """

    try:
        from serial.tools import list_ports
    except ImportError as exc:  # pragma: no cover - depends on host packages
        raise RuntimeError(
            "Serial-port discovery requires the apt package python3-serial."
        ) from exc

    endpoints = []
    for port in sorted(list_ports.comports(), key=lambda item: item.device):
        description = port.description or "Serial device"
        endpoints.append(
            DeviceEndpoint(
                kind=EndpointKind.SERIAL,
                label=f"{port.device} — {description}",
                address=port.device,
            )
        )
    return tuple(endpoints)
