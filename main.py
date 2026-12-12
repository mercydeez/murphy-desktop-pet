"""Murphy, a tray-controlled pixel pet. Run with Python 3.10+ and PySide6."""

import argparse
import ctypes
import logging
import os
from pathlib import Path
import random
import sys
import time

from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QAction, QIcon, QPainter, QPixmap, QRegion, QTransform
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon, QWidget


PET_NAME = "Murphy"
SCALE = 2  # Positive integer. The supplied frames are 96 x 96 pixels.
ANIMATION_FPS = 6
WALK_SPEED = 55  # Logical screen pixels per second.
ACTION_CHANGE_SECONDS = 6
TICK_MS = 16
ACTIONS = ("walk", "idle", "lick", "play", "sleep")
SPRITES_DIR = Path(__file__).resolve().parent / "sprites"
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent


def single_image_frames(path):
    """Turn a transparent image into simple whole-sprite motion loops."""
    image = QPixmap(str(path))
    if image.isNull() or image.width() > 4096 or image.height() > 4096:
        raise ValueError("Choose a readable PNG no larger than 4096 x 4096 pixels.")
    mask = QRegion(image.mask())
    if not image.hasAlphaChannel() or mask.isEmpty() or mask == QRegion(image.rect()):
        raise ValueError("Use a PNG with a transparent background and a visible character.")
    image = image.scaled(88, 88, Qt.AspectRatioMode.KeepAspectRatio,
                         Qt.TransformationMode.FastTransformation)
    motions = {
        "walk": ((1, 0), (1, 2), (1, 0), (1, 2)),
        "idle": ((1, 0), (0.98, 0), (1, 0), (1, 0)),
        "play": ((1, 0), (0.94, 0), (1, 7), (1, 3)),
        "sleep": ((0.94, 0), (0.92, 0), (0.94, 0), (0.94, 0)),
    }
    actions = {}
    for action, poses in motions.items():
        actions[action] = []
        for height_scale, lift in poses:
            pose = image.scaled(image.width(), round(image.height() * height_scale),
                                Qt.AspectRatioMode.IgnoreAspectRatio,
                                Qt.TransformationMode.FastTransformation)
            canvas = QPixmap(96, 96)
            canvas.fill(Qt.GlobalColor.transparent)
            painter = QPainter(canvas)
            painter.drawPixmap((96 - pose.width()) // 2, 96 - pose.height() - lift, pose)
            painter.end()
            actions[action].append(canvas.scaled(96 * SCALE, 96 * SCALE,
                                                  Qt.AspectRatioMode.IgnoreAspectRatio,
                                                  Qt.TransformationMode.FastTransformation))
    return actions


def load_frames(root):
    """Ignore missing folders and invalid PNGs, sort frame numbers numerically."""
    actions = {}
    for action in ACTIONS:
        folder = root / action
        if not folder.is_dir():
            continue
        paths = sorted(
            (p for p in folder.iterdir() if p.suffix.lower() == ".png" and p.stem.isdecimal()),
            key=lambda p: (int(p.stem), p.name),
        )
        frames = []
        for path in paths:
            frame = QPixmap(str(path))
            if frame.isNull() or (frame.hasAlphaChannel() and QRegion(frame.mask()).isEmpty()):
                logging.warning("Skipping unreadable or empty sprite %s", path)
                continue
            frames.append(frame.scaled(
                frame.width() * SCALE, frame.height() * SCALE,
                Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.FastTransformation,
            ))
        if frames:
            actions[action] = frames
    return actions


def hide_macos_dock_icon():
    """Make a source-run Qt app an accessory app, using macOS's public API."""
    if sys.platform != "darwin":
        return
    objc = ctypes.CDLL("/usr/lib/libobjc.A.dylib")
    objc.objc_getClass.argtypes = [ctypes.c_char_p]
    objc.objc_getClass.restype = ctypes.c_void_p
    objc.sel_registerName.argtypes = [ctypes.c_char_p]
    objc.sel_registerName.restype = ctypes.c_void_p
    pointer_call = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(
        ("objc_msgSend", objc)
    )
    policy_call = ctypes.CFUNCTYPE(
        ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long
    )(("objc_msgSend", objc))
    ns_app = pointer_call(
        objc.objc_getClass(b"NSApplication"), objc.sel_registerName(b"sharedApplication")
    )
    policy_call(ns_app, objc.sel_registerName(b"setActivationPolicy:"), 1)


class Pet(QWidget):
    def __init__(self, app, frames):
        super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
                         | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.app = app
        self.frames = frames
        self.setWindowTitle(f"{PET_NAME} Desktop Pet")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_MacAlwaysShowToolWindow)
        all_frames = [frame for action in frames.values() for frame in action]
        self.setFixedSize(max(f.width() for f in all_frames), max(f.height() for f in all_frames))
        self.screen = app.primaryScreen()
        self.direction = 1
        self.action = "idle" if "idle" in frames else next(iter(frames))
        self.frame_index = 0
        self.frame_elapsed = 0.0
        self.action_elapsed = 0.0
        self.drag_offset = None
        self.paused = False
        self.menu_open = False
        self.quitting = False
        self.last_tick = time.monotonic()
        self.x_position = float(self.screen.availableGeometry().center().x() - self.width() // 2)
        self.timer = QTimer(self)
        self.timer.setInterval(TICK_MS)
        self.timer.timeout.connect(self.tick)
        self.make_menus()
        self.refresh_frame()
        self.land()
        for screen in app.screens():
            self.watch_screen(screen)
        app.screenAdded.connect(self.watch_screen)
        app.screenRemoved.connect(self.screen_removed)
        app.aboutToQuit.connect(self.cleanup)

    def make_menus(self):
        icon = QIcon(self.frames.get("idle", next(iter(self.frames.values())))[0])
        self.app.setWindowIcon(icon)
        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip(f"{PET_NAME} — right-click for controls")
        self.tray_menu = QMenu()
        self.show_action = self.tray_menu.addAction("Show Pet", self.show_pet)
        self.hide_action = self.tray_menu.addAction("Hide Pet", self.hide_pet)
        self.pause_action = QAction("Pause Movement", self.tray_menu)
        self.pause_action.setCheckable(True)
        self.pause_action.toggled.connect(self.set_paused)
        self.tray_menu.addAction(self.pause_action)
        self.tray_menu.addSeparator()
        self.quit_action = self.tray_menu.addAction("Quit", self.quit_app)
        self.tray.setContextMenu(self.tray_menu)
        self.pet_menu = QMenu()
        self.pet_menu.addAction("Hide", self.hide_pet)
        self.pet_menu.addAction("Quit", self.quit_app)
        for menu in (self.tray_menu, self.pet_menu):
            menu.aboutToShow.connect(lambda: self.set_menu_open(True))
            menu.aboutToHide.connect(lambda: self.set_menu_open(False))
        self.tray.show()

    def set_menu_open(self, opened):
        self.menu_open = opened
        self.last_tick = time.monotonic()

    def watch_screen(self, screen):
        screen.availableGeometryChanged.connect(self.reposition)
        screen.geometryChanged.connect(self.reposition)

    def screen_removed(self, screen):
        # QScreen is destroyed after this signal, so release our reference now.
        if self.screen == screen:
            self.screen = None
        QTimer.singleShot(0, self.reposition)

    def reposition(self, *_):
        if self.drag_offset is None:
            self.land()

    def land(self):
        screens = self.app.screens()
        if self.screen not in screens:
            self.screen = self.app.primaryScreen()
        area = self.screen.availableGeometry()
        right = max(area.left(), area.right() + 1 - self.width())
        self.x_position = max(area.left(), min(self.x_position, right))
        y = max(area.top(), area.bottom() + 1 - self.height())
        self.move(round(self.x_position), y)

    def refresh_frame(self):
        frame = self.frames[self.action][self.frame_index]
        if self.direction < 0:
            frame = frame.transformed(QTransform().scale(-1, 1))
        self.current_frame = frame
        self.frame_origin = QPoint((self.width() - frame.width()) // 2, self.height() - frame.height())
        # Transparent pixels should pass clicks through to the desktop below.
        self.setMask(QRegion(frame.mask()).translated(self.frame_origin))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        painter.drawPixmap(self.frame_origin, self.current_frame)

    def choose_action(self):
        choices = [action for action in self.frames if action != self.action]
        self.action = random.choice(choices or list(self.frames))
        if self.action == "walk":
            self.direction = random.choice((-1, 1))
        self.frame_index = 0
        self.frame_elapsed = 0.0
        self.action_elapsed = 0.0
        self.refresh_frame()

    def tick(self):
        now = time.monotonic()
        elapsed = min(now - self.last_tick, 0.1)  # Avoid a jump after system sleep.
        self.last_tick = now
        if self.drag_offset is not None or self.menu_open or not self.isVisible():
            return
        self.frame_elapsed += elapsed
        if self.frame_elapsed >= 1 / ANIMATION_FPS:
            self.frame_elapsed %= 1 / ANIMATION_FPS
            self.frame_index = (self.frame_index + 1) % len(self.frames[self.action])
            self.refresh_frame()
        if not self.paused:
            self.action_elapsed += elapsed
            if self.action_elapsed >= ACTION_CHANGE_SECONDS:
                self.choose_action()
            if self.action == "walk":
                if self.screen not in self.app.screens():
                    self.land()
                area = self.screen.availableGeometry()
                right = max(area.left(), area.right() + 1 - self.width())
                self.x_position += self.direction * WALK_SPEED * elapsed
                if self.x_position <= area.left():
                    self.direction = 1
                    self.refresh_frame()
                elif self.x_position >= right:
                    self.direction = -1
                    self.refresh_frame()
                self.land()

    def set_paused(self, paused):
        # Keep breathing/blinking, freeze movement and random action changes.
        self.paused = paused
        self.last_tick = time.monotonic()

    def show_pet(self):
        self.land()
        self.show()
        self.show_action.setEnabled(False)
        self.hide_action.setEnabled(True)
        self.last_tick = time.monotonic()
        self.timer.start()

    def hide_pet(self):
        self.drag_offset = None
        self.timer.stop()
        self.hide()
        self.show_action.setEnabled(True)
        self.hide_action.setEnabled(False)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_offset = event.globalPosition().toPoint() - self.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self.drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.drag_offset is not None:
            self.drag_offset = None
            self.unsetCursor()
            self.screen = self.app.screenAt(event.globalPosition().toPoint()) or self.app.primaryScreen()
            self.x_position = float(self.x())
            self.land()
            self.last_tick = time.monotonic()
            event.accept()

    def contextMenuEvent(self, event):
        self.pet_menu.popup(event.globalPos())

    def closeEvent(self, event):
        if self.quitting:
            event.accept()
        else:
            self.hide_pet()
            event.ignore()

    def cleanup(self):
        self.timer.stop()
        self.tray.hide()

    def quit_app(self):
        self.quitting = True
        self.cleanup()
        self.pet_menu.close()
        self.tray_menu.close()
        self.close()
        self.app.quit()


def main():
    parser = argparse.ArgumentParser(description="A tiny pixel-art desktop pet for Windows and macOS.")
    parser.add_argument("--image", type=Path, help="Animate a transparent PNG with simple motion loops")
    args = parser.parse_args()
    if SCALE < 1 or not isinstance(SCALE, int) or min(ANIMATION_FPS, ACTION_CHANGE_SECONDS) <= 0:
        raise ValueError("SCALE must be a positive integer and timing constants must be positive.")
    if sys.platform == "darwin":
        os.environ["QT_MAC_DISABLE_FOREGROUND_APPLICATION_TRANSFORM"] = "1"
    app = QApplication(sys.argv)
    app.setApplicationName(PET_NAME)
    app.setQuitOnLastWindowClosed(False)
    hide_macos_dock_icon()
    image_path = args.image or APP_DIR / "pet.png"
    try:
        frames = single_image_frames(image_path) if args.image or image_path.exists() else load_frames(SPRITES_DIR)
    except ValueError as error:
        QMessageBox.critical(None, "Cannot load pet image", str(error))
        return 1
    if not frames:
        QMessageBox.critical(None, f"{PET_NAME} cannot start", f"No usable numbered PNGs found in\n{SPRITES_DIR}")
        return 1
    if not QSystemTrayIcon.isSystemTrayAvailable():
        QMessageBox.critical(None, f"{PET_NAME} cannot start", "A system tray or menu bar is required for Show, Hide and Quit.")
        return 1
    pet = Pet(app, frames)
    pet.show_pet()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
