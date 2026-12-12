# Murphy Desktop Pet

A small, open-source pixel-art desktop companion for **Windows and macOS**, built with Python and PySide6. Murphy walks above your taskbar or Dock, gives paw, licks his nose, and curls up to sleep.

**Bring one transparent PNG to make your own desktop pet**, or enjoy the included animated Labrador with his blue collar.

![Murphy walking, giving paw, sleeping, and showing tray controls](docs/demo.gif)

*Captured from the running Qt app on a plain backdrop. Actions are selected for this short demo. Personal desktop content is excluded.*

[Download Windows app](https://github.com/mercydeez/murphy-desktop-pet/releases/latest) · [Download source ZIP](https://github.com/mercydeez/murphy-desktop-pet/archive/refs/heads/main.zip) · [Contribute](CONTRIBUTING.md) · [MIT license](LICENSE)

## Get started

### Windows app

1. Download `Murphy-Windows.zip` from [Releases](https://github.com/mercydeez/murphy-desktop-pet/releases/latest).
2. Extract the entire ZIP, open the Murphy folder, and double-click `Murphy.exe`.
3. Right-click the dog icon in your system tray for Show, Hide, Pause, and Quit. Look under the tray overflow arrow if needed.

Keep the `_internal` folder beside the executable. The local Windows build is unsigned.

### Run from source

Install Python 3.10 or newer. Download and extract the source ZIP, or clone the repository.

```bash
git clone https://github.com/mercydeez/murphy-desktop-pet.git
cd murphy-desktop-pet
```

Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

macOS Terminal

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

## Your own pet from one image

1. Draw a right-facing pixel-art character on a transparent background. A 64–96 pixel canvas is a good starting point.
2. Export it as **`pet.png`** and put it beside `main.py`, or beside `Murphy.exe` for the Windows app. For a packaged Mac app, place it beside `Murphy.app/Contents/MacOS/Murphy`.
3. Launch the app. It automatically uses your image with a walking bob, idle breathing, a playful hop, and a quiet resting pulse. Pixel edges stay crisp.

You can also specify any transparent PNG when running from source.

```bash
python main.py --image "path/to/my-pet.png"
```

Remove or rename `pet.png` to return to Murphy. Your custom image stays on your device and is ignored by Git by default.

Single-image mode animates the whole character with small shifts and squashes. Detailed leg movement, tongue motion, closed eyes, giving paw, and curled sleeping come from authored sprite frames. Murphy's included pack contains those poses. PNGs must have transparent pixels and visible artwork and be at most 4096 × 4096 pixels.

## Controls

| Control | Behavior |
| --- | --- |
| Tray icon on Windows / menu bar icon on macOS | Show Pet, Hide Pet, Pause Movement, Quit |
| Right-click the pet | Hide or Quit |
| Left-button drag | Move Murphy, including to another monitor |
| Release after dragging | Snap back to that monitor's ground level |
| Pause Movement | Stop walking and action changes while the current animation continues |
| Hide Pet | Hide the pet and stop the animation timer |
| Quit | Remove the tray icon and fully exit the process |

The pet changes actions every six seconds and reverses direction at monitor edges. It stays on the current monitor until dragged elsewhere. It uses the bottom of each screen's available desktop area as the ground.

## Custom animation packs

Add numbered transparent PNGs to the action folders. Frames face right, sort numerically, and flip horizontally when walking left. Missing or empty folders and corrupt frames are skipped. At least one usable action must remain.

```text
main.py
sprites/
  walk/1.png, 2.png, ...
  idle/1.png, 2.png, ...
  lick/1.png, 2.png, ...
  play/1.png, 2.png, ...
  sleep/1.png, 2.png, ...
```

Use matching canvas sizes and align the feet to the bottom. Murphy uses four 96 × 96 frames per action. `play` is his give-paw loop. Delete or rename `pet.png` to enable the folder-based sprite pack.

The runtime is one Python file plus sprites. Edit these constants near the top of `main.py` to change the behavior.

| Setting | Default |
| --- | --- |
| `SCALE` | `2`, a positive integer using nearest-neighbor scaling |
| `ANIMATION_FPS` | `6` frames per second |
| `WALK_SPEED` | `55` logical pixels per second |
| `ACTION_CHANGE_SECONDS` | `6` seconds |

## Build an executable

Build on the target operating system and architecture. From the project folder, after installing the runtime requirements, run these commands.

Windows

```powershell
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6.11,<7"
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm Murphy.spec
```

Launch `dist\Murphy\Murphy.exe`. Share the whole `dist\Murphy` folder together.

macOS

```bash
.venv/bin/python -m pip install 'pyinstaller>=6.11,<7'
.venv/bin/python -m PyInstaller --noconfirm Murphy.spec
open dist/Murphy.app
```

The macOS spec sets `LSUIElement` for menu bar operation. Use an arm64 Python on Apple Silicon or an x86_64 Python on Intel. Distribution to other Macs requires appropriate signing and notarization for normal Gatekeeper handling.

## Platform notes and testing

- Windows source launch, animation, drag, edge reversal, tray-menu controls, process exit, and the packaged executable have been tested with Python 3.12 and PySide6 6.12.
- macOS support is implemented and **awaiting hardware verification**. A prebuilt Mac app is not included in the initial release.
- Multiple-monitor placement has simulated coverage. Physical multi-monitor and mixed-DPI transitions need hardware testing.
- A visible bottom taskbar or Dock sets the ground level. With auto-hide or a side Dock/taskbar, the pet rests at the bottom of the available desktop.
- Qt handles display scaling in logical pixels. Integer OS display scaling gives the most uniform pixel edges.
- Accessibility, Screen Recording, and Input Monitoring permissions are unnecessary for the local tray and window controls. Full-screen apps and macOS Spaces may affect visibility.
- Optional global shortcuts and login startup are outside the current feature set.

Run the regression tests with your environment's Python.

```bash
python -m unittest discover -s tests
```

## Privacy and license

The app runs locally. It has no network calls, analytics, accounts, or image uploads. This repository includes pixel-art sprites derived from owner-supplied reference photos. Original photos and personal desktop captures are excluded. The GIF shows only rendered app content on a plain background.

Project code and included original sprite assets are provided under the [MIT license](LICENSE). Runtime dependencies retain their own licenses. See [third-party notices](THIRD_PARTY_NOTICES.md).

Fork it, draw a companion, and share improvements through a pull request. If Murphy makes your desktop happier, a star helps other pixel-art and desktop-pet fans find the project.

Built with [Qt for Python](https://doc.qt.io/qtforpython-6/) and packaged with [PyInstaller](https://pyinstaller.org/en/stable/).
