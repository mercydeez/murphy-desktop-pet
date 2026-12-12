# Third-party software

The MIT license covers this project's code and included original pixel-art sprites. Dependencies are licensed separately.

- PySide6, Shiboken6 and Qt are provided by The Qt Company and contributors. The community distribution used here offers LGPL v3 / GPL v3 licensing options, with some modules having different terms. This app uses the dynamically linked Qt Core, GUI and Widgets libraries. Review the license texts included with your installed Qt distribution and retain applicable notices when redistributing binaries. [Qt for Python licensing](https://doc.qt.io/qtforpython-6/licenses.html)
- CPython is distributed under the Python Software Foundation license. PyInstaller bundles retain Python's runtime license. [Python license](https://docs.python.org/3/license.html)
- PyInstaller uses the GPL with an exception permitting distribution of bundled applications under their own license. [PyInstaller license](https://pyinstaller.org/en/stable/license.html)

The build spec includes PySide6 and Shiboken package metadata and their available license files. Windows packaging keeps dynamically linked libraries in a separate `_internal` folder. Dependency source and installation instructions are available through their upstream projects.
