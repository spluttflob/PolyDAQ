"""Application composition for PolyDAQ.

This module is the composition root: the one place where configuration,
controller, and GUI objects are assembled.  Keeping object construction here
prevents the main window from becoming the application itself.
"""
from __future__ import annotations

from PyQt5.QtWidgets import QApplication

from polydaq.config.default import build_default_config
from polydaq.controller import AcquisitionController
from polydaq.gui.main_window import MainWindow


class PolyDAQApplication:
    """Own the top-level objects required by one PolyDAQ process."""

    def __init__(self, qt_application: QApplication) -> None:
        """Construct the default configuration, controller, and main window."""

        self.qt_application = qt_application
        self.config = build_default_config()
        self.controller = AcquisitionController(self.config)
        self.main_window = MainWindow(
            config=self.config,
            controller=self.controller,
        )

    def run(self) -> int:
        """Show the main window and enter Qt's event loop."""

        self.main_window.show()
        return self.qt_application.exec_()
