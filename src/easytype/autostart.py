from __future__ import annotations

import shutil
from pathlib import Path

AUTOSTART_PATH = Path("~/.config/autostart/easytype.desktop").expanduser()

_COMMAND = "easytype-gui"

_DESKTOP_ENTRY = """\
[Desktop Entry]
Type=Application
Name=EasyType
Comment=Local voice dictation (system tray)
Exec={exec}
Icon=easytype
Terminal=false
Categories=Utility;Accessibility;
X-GNOME-Autostart-enabled=true
"""


def _exec_value() -> str:
    """The Exec= value: the full path to easytype-gui when it can be found.

    systemd's XDG autostart generator (used by UWSM sessions such as Hyprland)
    skips any entry whose Exec is not on systemd's own PATH, and a pipx or
    uv tool install lives in ~/.local/bin, which that PATH usually lacks.
    """
    path = shutil.which(_COMMAND)
    if path is None:
        return _COMMAND
    if any(c in path for c in ' \t\n"\'\\><~|&;$*?#()`'):
        escaped = path.replace("\\", "\\\\").replace('"', '\\"').replace("`", "\\`").replace("$", "\\$")
        return f'"{escaped}"'
    return path


def is_enabled(path: Path = AUTOSTART_PATH) -> bool:
    return path.exists()


def set_enabled(on: bool, path: Path = AUTOSTART_PATH) -> None:
    if on:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_DESKTOP_ENTRY.format(exec=_exec_value()))
    elif path.exists():
        path.unlink()
