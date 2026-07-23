"""Runtime acquisition data structures, independent of Qt and threads."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum, auto

class AcquisitionState(Enum):
    IDLE = auto()
    RUNNING = auto()
    STOPPED = auto()
    FAILED = auto()

@dataclass(frozen=True, slots=True)
class Sample:
    elapsed_seconds: float
    values: tuple[float, ...]

@dataclass(frozen=True, slots=True)
class AcquisitionError:
    elapsed_seconds: float
    command: str
    message: str
