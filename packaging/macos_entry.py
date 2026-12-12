"""Portable Mac app entry point. Its sprites folder lives beside the .app."""

from pathlib import Path
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

import main as engine


if getattr(sys, "frozen", False):
    bundle = next(parent for parent in Path(sys.executable).resolve().parents if parent.suffix == ".app")
    engine.APP_DIR = bundle.parent
    engine.SPRITES_DIR = bundle.parent / "sprites"
engine.PET_NAME = "Cat"


if "--smoke-test" in sys.argv:
    sys.argv.remove("--smoke-test")
    original_exec = QApplication.exec

    def checked_exec(self):
        def check_controls():
            pet = next(widget for widget in self.topLevelWidgets()
                       if isinstance(widget, engine.Pet))
            try:
                assert pet.isVisible() and pet.tray.isVisible()
                assert len(pet.frames) == 5
                pet.pause_action.trigger()
                assert pet.paused
                pet.pause_action.trigger()
                assert not pet.paused
                pet.hide_action.trigger()
                assert not pet.isVisible() and not pet.timer.isActive()
                pet.show_action.trigger()
                assert pet.isVisible() and pet.timer.isActive()
                pet.quit_action.trigger()
                assert pet.quitting and not pet.tray.isVisible()
            except BaseException:
                pet.cleanup()
                self.exit(2)
                raise

        QTimer.singleShot(700, check_controls)
        return original_exec()

    QApplication.exec = checked_exec


sys.exit(engine.main())
