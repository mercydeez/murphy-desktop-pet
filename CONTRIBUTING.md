# Contributing

Fork the repository, create a branch, and keep pull requests focused on one change. Describe the user-visible behavior and how you checked it.

Useful contributions include macOS hardware testing, pixel-art animation packs, accessibility improvements, and fixes for monitor or taskbar positioning. Search existing issues before opening another one.

Run the regression checks after installing the requirements.

```bash
python -m unittest discover -s tests
```

For changes to tray controls, also launch the app on your OS and exercise Show, Hide, Pause, drag, and Quit. Include your OS, Python and PySide6 versions in bug reports. Review screenshots and logs for personal information before sharing them.

Only contribute art and code you own or have permission to license under MIT. Original sprite packs belong in the existing action-folder format. Keep PNGs aligned at the bottom of a consistent canvas and facing right.

Small, clearly explained changes are welcome. If you enjoy the pet, a GitHub star helps others find the project.
