"""Threaded scheduler for AcquisitionSession; the session itself remains synchronous."""
from __future__ import annotations
import threading
import time
from dataclasses import dataclass, field
from polydaq.acquisition.models import AcquisitionState
from polydaq.acquisition.session import AcquisitionSession

@dataclass(slots=True)
class AcquisitionRunner:
    session: AcquisitionSession
    _thread: threading.Thread | None = field(init=False, default=None)
    _stop_event: threading.Event = field(init=False, default_factory=threading.Event)

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            raise RuntimeError("Runner is already active")
        self._stop_event.clear()
        self.session.start()
        self._thread = threading.Thread(target=self._run, name="polydaq-acquisition", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 2.0) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout)
        self.session.stop()

    def _run(self) -> None:
        next_sample = time.monotonic()
        while not self._stop_event.is_set() and self.session.state is AcquisitionState.RUNNING:
            now = time.monotonic()
            if now >= next_sample:
                self.session.acquire_once()
                next_sample += self.session.sample_interval
                if next_sample < now:
                    next_sample = now + self.session.sample_interval
            self._stop_event.wait(max(0.0, min(self.session.sample_interval / 20.0, next_sample - time.monotonic())))
