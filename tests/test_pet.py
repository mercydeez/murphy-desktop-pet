"""Headless regression checks. Run with python -m unittest discover -s tests."""

import os
from pathlib import Path
import time
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication

import main


class PetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setQuitOnLastWindowClosed(False)

    def setUp(self):
        self.frames = main.load_frames(main.SPRITES_DIR)

    def test_supplied_frames(self):
        self.assertEqual({k: len(v) for k, v in self.frames.items()},
                         {action: 4 for action in main.ACTIONS})
        for frames in self.frames.values():
            self.assertEqual(frames[0].width(), 96 * main.SCALE)

    def test_missing_folders(self):
        self.assertEqual(main.load_frames(main.SPRITES_DIR / "missing"), {})

    def test_single_image_motion(self):
        frames = main.single_image_frames(main.SPRITES_DIR / "idle" / "1.png")
        self.assertEqual(set(frames), {"walk", "idle", "play", "sleep"})
        self.assertNotEqual(frames["walk"][0].toImage(), frames["walk"][1].toImage())
        self.assertNotEqual(frames["play"][0].toImage(), frames["play"][2].toImage())
        self.assertNotEqual(frames["sleep"][0].toImage(), frames["sleep"][1].toImage())
        for loop in frames.values():
            self.assertEqual(len(loop), 4)
            self.assertTrue(all(frame.hasAlphaChannel() for frame in loop))

    def test_invalid_image(self):
        with self.assertRaises(ValueError):
            main.single_image_frames(main.SPRITES_DIR / "missing.png")
        opaque = QPixmap(20, 20)
        opaque.fill(Qt.GlobalColor.red)
        with patch.object(main, "QPixmap", return_value=opaque):
            with self.assertRaises(ValueError):
                main.single_image_frames(Path("opaque.png"))

    def test_controls_movement_and_edges(self):
        pet = main.Pet(self.app, self.frames)
        try:
            pet.show_pet()
            self.assertTrue(pet.isVisible())
            self.assertTrue(pet.timer.isActive())
            area = pet.screen.availableGeometry()
            self.assertEqual(pet.y() + pet.height(), area.bottom() + 1)
            pet.action = "walk"
            pet.x_position = area.left()
            pet.direction = -1
            pet.last_tick = time.monotonic() - 0.05
            pet.tick()
            self.assertEqual(pet.direction, 1)
            pet.x_position = area.right() + 1 - pet.width()
            pet.last_tick = time.monotonic() - 0.05
            pet.tick()
            self.assertEqual(pet.direction, -1)
            pet.pause_action.trigger()
            x = pet.x_position
            pet.last_tick = time.monotonic() - 0.05
            pet.tick()
            self.assertEqual(pet.x_position, x)
            pet.hide_action.trigger()
            self.assertFalse(pet.isVisible())
            self.assertFalse(pet.timer.isActive())
            pet.show_action.trigger()
            self.assertTrue(pet.isVisible())
        finally:
            pet.quit_action.trigger()
            self.assertTrue(pet.quitting)
            self.assertFalse(pet.tray.isVisible())
            self.assertFalse(pet.timer.isActive())

    def test_negative_monitor_coordinates(self):
        pet = main.Pet(self.app, self.frames)
        class Screen:
            def availableGeometry(self):
                return QRect(-1600, -200, 1600, 1000)
        screen = Screen()
        try:
            with patch.object(self.app, "screens", return_value=[screen]):
                pet.screen = screen
                pet.x_position = -9999
                pet.land()
                self.assertEqual(pet.x(), -1600)
                self.assertEqual(pet.y() + pet.height(), 800)
                pet.x_position = 9999
                pet.land()
                self.assertEqual(pet.x() + pet.width(), 0)
            pet.land()
            self.assertEqual(pet.screen, self.app.primaryScreen())
        finally:
            pet.quit_app()


if __name__ == "__main__":
    unittest.main()
