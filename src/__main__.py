"""Command-line entry point for the modernized PolyDAQ application."""
from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    """Start the Qt application, using simulated hardware by default.

    Importing Qt is kept separate from importing PolyDAQ's GUI modules.  This
    distinction matters because a failure inside the application should not be
    misreported as a missing PyQt5 installation.
    """
    parser = argparse.ArgumentParser(description="Run PolyDAQ")
    parser.add_argument(
        "--real-hardware",
        action="store_true",
        help="use the physical serial device",
    )
    args = parser.parse_args(argv)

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
        from polydaq.gui.main_window import MainWindow
    except ImportError as exc:
        print(
            "PolyDAQ could not start because an application module failed to import.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 3

    app = QApplication(sys.argv)
    window = MainWindow(simulated=not args.real_hardware)
    window.show()
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
