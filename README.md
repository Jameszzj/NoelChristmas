# NOËL Christmas Desktop Ornament

Windows desktop Christmas ornament with:
- Four selectable tree constructions: traditional tree, wine bottles, model cars, LEGO-style bricks.
- Four procedurally generated original instrumental loops with an independent music toggle.
- Transparent floating window, always-on-top, animated snow and star shimmer.
- Optional mouse click-through (Ctrl+Alt+T), music toggle (Ctrl+Alt+M), right-click menu and system tray.
- Offline operation.

## Build
GitHub Actions builds a standalone Windows x64 EXE on every push to main/master and on manual dispatch.
Open **Actions → Build NoelChristmas EXE** and download the **NoelChristmas-Windows-x64** artifact after the run succeeds.

The EXE is packaged with PyInstaller. Windows Defender may show a first-run reputation warning for unsigned personal builds.
