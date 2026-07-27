"""Command-line entry point for the modernized PolyDAQ application."""
from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    """Create the Qt process and run the composed PolyDAQ application."""

    del argv  # Reserved for future command-line configuration selection.
    try:
        from PyQt5.QtWidgets import QApplication
    except ImportError as exc:
        print(
            "PolyDAQ GUI requires the apt package python3-pyqt5.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 2

    try:
        from polydaq.application import PolyDAQApplication
    except ImportError as exc:
        print(
            "PolyDAQ could not start because an application module failed to import.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 3

    qt_application = QApplication(sys.argv)
    application = PolyDAQApplication(qt_application)
    return application.run()


if __name__ == "__main__":
    raise SystemExit(main())
