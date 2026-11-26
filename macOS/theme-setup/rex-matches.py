"""Exit successfully when Rex already selects both imported Ghostty palettes."""

import json
from pathlib import Path
import plistlib
import re
import subprocess


def rgb(value):
    return "#" + "".join(f"{round(value[channel] * 255):02x}"
                         for channel in ("red", "green", "blue"))


def matches():
    result = subprocess.run(["defaults", "export", "com.superlogical.rex", "-"],
                            capture_output=True, check=False)
    if result.returncode:
        return False
    prefs = plistlib.loads(result.stdout)
    themes = {t["id"]: t for t in json.loads(prefs.get("Workspace.customThemes", b"[]"))}
    for mode, name in (("light", "Foxberry"), ("dark", "Nord")):
        theme = themes.get(prefs.get(f"Workspace.{mode}ThemeID"), {})
        if theme.get("source", {}).get("ghosttyFile", {}).get("fileName") != name:
            return False
        palette = theme["palette"]
        source = (Path.home() / ".config/ghostty/themes" / name).read_text().lower()
        colors = dict(re.findall(r"(?m)^palette\s*=\s*(\d+)=(#[a-f0-9]{6})", source))
        if len(colors) != 16 or any(rgb(palette["ansi"][i]) != colors[str(i)] for i in range(16)):
            return False
        for role in ("background", "foreground"):
            if rgb(palette[role]) != re.search(rf"(?m)^{role}\s*=\s*(#[a-f0-9]{{6}})", source)[1]:
                return False
    return True


if __name__ == "__main__":
    raise SystemExit(0 if matches() else 1)
