#!/usr/bin/env python3
"""Install the macOS Foxberry/Nord assets and merge the related preferences."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

SETUP = Path(__file__).resolve().parent
MACOS = SETUP.parent
APP_SUPPORT = Path("Library/Application Support")
JSON_TRIVIA = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/')
TMUX_THEME = """if-shell '/usr/bin/defaults read -g AppleInterfaceStyle 2>/dev/null | /usr/bin/grep -qx Dark' {
  source-file ~/.config/tmux/nord.conf
} {
  source-file ~/.config/tmux/foxberry.conf
}
set-hook -g 'client-light-theme[50]' 'source-file ~/.config/tmux/foxberry.conf'
set-hook -g 'client-dark-theme[50]' 'source-file ~/.config/tmux/nord.conf'"""
HERDR_THEME = {
    "name": "nord", "auto_switch": True, "light_name": "terminal", "dark_name": "nord",
}
HERDR_LIGHT = {
    "sidebar_bg": "#ECEFF4", "panel_bg": "#E5E9F0", "active_row_bg": "#D8DEE9",
    "selection_bg": "#C9D0DC", "text": "#3B4252", "accent": "#A35E75",
    "green": "#4E8044", "blue": "#5374B3", "red": "#BE525A", "yellow": "#967044",
}


def merge_jsonc(source, fields):
    """Replace top-level values without discarding comments or other settings."""
    def mask(match):
        return match[0] if match[0][0] == '"' else re.sub(r"[^\n]", " ", match[0])

    clean = JSON_TRIVIA.sub(mask, source)
    # Trailing commas are legal in VS Code, Zed and Sublime settings.
    clean = re.sub(r'"(?:\\.|[^"\\])*"|,(?=\s*[}\]])',
                   lambda match: " " if match[0] == "," else match[0], clean)
    parsed = json.loads(clean)
    if not isinstance(parsed, dict):
        raise ValueError("expected a settings object")
    decoder = json.JSONDecoder()
    edits = []
    remaining = dict(fields)
    whitespace = re.compile(r"\s*")
    pos = clean.index("{") + 1
    while (pos := whitespace.match(clean, pos).end()) < len(clean) and clean[pos] != "}":
        key, pos = decoder.raw_decode(clean, pos)
        start = whitespace.match(clean, clean.index(":", pos) + 1).end()
        _, pos = decoder.raw_decode(clean, start)
        if key in remaining:
            value = remaining.pop(key)
            if parsed[key] != value:
                edits.append((start, pos, json.dumps(value, ensure_ascii=False)))
        pos = whitespace.match(clean, pos).end()
        if clean[pos] == ",":
            pos += 1

    if remaining:
        start = clean.index("{") + 1
        additions = ",\n".join(
            f"  {json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}"
            for key, value in remaining.items()
        )
        edits.append((start, start, "\n" + additions + ("," if parsed else "\n")))
    for start, end, value in reversed(sorted(edits)):
        source = source[:start] + value + source[end:]
    return source


def merge_toml(source, section, fields):
    header = f"[{section}]" if section else ""
    headers = list(re.finditer(r"(?m)^\[[^\n]+\][ \t]*(?:#.*)?$", source))
    if section:
        match = next((m for m in headers if m[0].split("#")[0].strip() == header), None)
        if match is None:
            source = source.rstrip() + ("\n\n" if source.strip() else "") + header + "\n"
            start = end = len(source)
        else:
            start = match.end() + 1
            if start > len(source):
                source += "\n"
            end = next((m.start() for m in headers if m.start() > match.start()), len(source))
    else:
        start, end = 0, headers[0].start() if headers else len(source)
    body = source[start:end]
    for key, value in fields.items():
        entry = f"{key} = {json.dumps(value, ensure_ascii=False)}"
        body, count = re.subn(rf"(?m)^[ \t]*{re.escape(key)}[ \t]*=[^\n]*$",
                              lambda _: entry, body, count=1)
        if not count:
            body = body.rstrip("\n") + ("\n" if body.strip() else "") + entry + "\n"
    if end < len(source) and not body.endswith("\n"):
        body += "\n"
    return source[:start] + body + source[end:]


class Installer:
    def __init__(self, home, dry_run):
        self.home = home
        self.dry_run = dry_run
        self.pending = {}
        self.backup = None

    def read(self, relative, default="", *, staged=True):
        if staged and relative in self.pending:
            return self.pending[relative].decode()
        path = self.home / relative
        return path.read_text() if path.is_file() else default

    def stage(self, relative, contents):
        self.pending[str(relative)] = contents.encode() if isinstance(contents, str) else contents

    def copy(self, source, relative):
        self.stage(relative, source.read_bytes())

    def json(self, path, fields):
        path = str(path)
        self.stage(path, merge_jsonc(self.read(path, "{}\n"), fields))

    def toml(self, path, section, fields):
        self.stage(path, merge_toml(self.read(path), section, fields))

    def save_backup(self, path, relative):
        if self.backup is None:
            root = self.home / ".local/state"
            root.mkdir(parents=True, exist_ok=True)
            self.backup = Path(tempfile.mkdtemp(prefix="foxberry-dotfiles-", dir=root))
        saved = self.backup / relative
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, saved)
        saved.chmod(0o600)

    def write(self):
        for relative, data in sorted(self.pending.items()):
            target = self.home / relative
            if target.is_file() and target.read_bytes() == data:
                continue
            print(f"{'Would write' if self.dry_run else 'Write'} {target}")
            if self.dry_run:
                continue
            if target.is_file():
                self.save_backup(target, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        if self.backup:
            print(f"Backups: {self.backup}")

    def neo_vim(self):
        config = self.home / ".config/nvim"
        patch = SETUP / "nvim.patch"
        if not (config / "lua/chadrc.lua").is_file():
            print("Skip NvChad integration: no ~/.config/nvim/lua/chadrc.lua")
            return
        with tempfile.TemporaryDirectory() as temp:
            tree = Path(temp)
            (tree / "lua").mkdir()
            for name in ("init.lua", "lua/chadrc.lua"):
                shutil.copyfile(config / name, tree / name)

            def apply(*args):
                return subprocess.run(["git", "apply", *args, str(patch)], cwd=tree,
                                      capture_output=True, check=False)

            if apply("--reverse", "--check").returncode:
                if apply("--check").returncode:
                    print("Skip NvChad integration: configuration differs from the patch base")
                    return
                apply().check_returncode()
                for name in ("init.lua", "lua/chadrc.lua"):
                    self.copy(tree / name, f".config/nvim/{name}")
        for source in (SETUP / "nvim").rglob("*.lua"):
            self.copy(source, Path(".config/nvim") / source.relative_to(SETUP / "nvim"))

    def settings(self):
        ghostty = ".config/ghostty/config"
        source = self.read(ghostty, (MACOS / ghostty).read_text())
        value = "theme = light:Foxberry,dark:Nord"
        matches = re.findall(r"(?m)^[ \t]*theme[ \t]*=[^\n]*$", source)
        if len(matches) == 1:
            source = re.sub(r"(?m)^[ \t]*theme[ \t]*=[^\n]*$", value, source)
        else:
            source = re.sub(r"(?m)^[ \t]*theme[ \t]*=[^\n]*\n?", "", source).rstrip()
            source += ("\n\n" if source else "") + value + "\n"
        self.stage(ghostty, source)
        kitty = ".config/kitty/kitty.conf"
        source = self.read(kitty, (MACOS / kitty).read_text())
        self.stage(kitty, re.sub(r"(?m)^[ \t]*include[ \t]+(?:vscode-(?:light|dark)|current-theme)\.conf[ \t]*\n", "", source))

        tmux = self.read(".tmux.conf", (MACOS / ".tmux.conf").read_text())
        if TMUX_THEME not in tmux:
            old = r'(?m)^if-shell "grep -q light [^\n]*\n[^\n]*rose-pine-dawn.conf[^\n]*\n[^\n]*mocha.conf[^\n]*'
            tmux, count = re.subn(old, lambda _: TMUX_THEME, tmux, count=1)
            if not count:
                tmux = tmux.rstrip() + "\n\n" + TMUX_THEME + "\n"
        self.stage(".tmux.conf", tmux)

        shell_hook = ('[[ -r "${XDG_CONFIG_HOME:-$HOME/.config}/foxberry/appearance.zsh" ]]'
                      ' && source "${XDG_CONFIG_HOME:-$HOME/.config}/foxberry/appearance.zsh"')
        zsh = self.read(".zshrc.local")
        if shell_hook not in zsh:
            self.stage(".zshrc.local", zsh.rstrip() + ("\n\n" if zsh.strip() else "") + shell_hook + "\n")

        if (self.home / ".vimrc").exists():
            vim_lines = (MACOS / ".vimrc").read_text().splitlines(keepends=True)[1:]
            vim = self.read(".vimrc", staged=False).rstrip()
            if "".join(vim_lines).strip() not in vim:
                self.stage(".vimrc", vim + "\n" + "".join(vim_lines))
            else:
                self.pending.pop(".vimrc", None)

        self.json(APP_SUPPORT / "Code/User/settings.json", {
            "workbench.colorTheme": "Nord" if system_dark(self.home) else "Foxberry",
            "window.autoDetectColorScheme": True, "workbench.preferredLightColorTheme": "Foxberry",
            "workbench.preferredDarkColorTheme": "Nord",
        })
        self.json(".config/zed/settings.json", {
            "theme": {"mode": "system", "light": "Foxberry", "dark": "Nord Dark"},
        })
        self.json(APP_SUPPORT / "Sublime Text/Packages/User/Preferences.sublime-settings", {
            "theme": "Adaptive.sublime-theme", "color_scheme": "auto",
            "light_color_scheme": "Packages/User/Foxberry.tmTheme",
            "dark_color_scheme": "Packages/User/Nord.sublime-color-scheme",
        })
        self.json(APP_SUPPORT / "Tern/settings.json", {
            "theme": "System", "theme_light": "foxberry", "theme_dark": "nord",
        })
        self.json(".config/tty7/config.json", {
            "theme_follow_system": True, "theme_preset_light": "foxberry", "theme_preset_dark": "nord",
        })
        herdr_pair = {"light": "foxberry", "dark": "nord"}
        self.json(".config/herdr-app/settings.json", {"theme": herdr_pair})
        layout = ".config/herdr-app/layouts/terminals.json"
        if (self.home / layout).is_file():
            source = self.read(layout)
            settings = json.loads(source)
            if settings.get("theme") == "graphite" and settings.get("background") == "#131619":
                settings.pop("background")
                colors = settings.get("colors", {})
                if colors == {
                    "background": "#131619", "surface": "#17191c", "raised": "#202225",
                    "hover": "#ffffff0d", "border": "#25282c", "accent": "#3b82f6",
                    "foreground": "#e8e9eb", "terminal_foreground": "#e6e7e9",
                    "muted": "#a9adb3", "dim": "#8b8f95", "selection": "#264f78",
                }:
                    settings.pop("colors")
                source = json.dumps(settings, indent=2) + "\n"
            self.stage(layout, merge_jsonc(source, {"theme": herdr_pair}))
        self.json(".claude/settings.json", {"theme": "custom:foxberry"})
        self.toml(".codex/config.toml", "tui", {"theme": "foxberry"})
        self.toml(".config/herdr/config.toml", "theme", HERDR_THEME)
        self.toml(".config/herdr/config.toml", "theme.custom.light", HERDR_LIGHT)
        self.toml(".config/yazi/theme.toml", "flavor", {"light": "foxberry", "dark": "nord"})
        themes = self.home / ".config/herdr/themes"
        self.toml(".config/herdr/config-gpui.local.toml", "", {
            "theme": f"light:{themes}/Foxberry,dark:{themes}/Nord",
        })
        bat = ".config/bat/config"
        if (self.home / bat).is_file():
            source = re.sub(r"(?m)^[ \t]*--theme(?:-light|-dark)?(?:=|[ \t]+)[^\n]*\n?",
                            "", self.read(bat, staged=False)).rstrip()
            self.stage(bat, (source + "\n" if source else "") + (MACOS / bat).read_text())

    def assets(self):
        directories = (
            ".claude/themes", ".codex/themes", ".vim/colors", "Library",
            ".config/atuin/themes", ".config/bat/themes", ".config/foxberry",
            ".config/ghostty/themes", ".config/herdr-app/themes", ".config/herdr/themes",
            ".config/tty7/themes", ".config/yazi/flavors", ".config/zed/themes",
        )
        for directory in directories:
            for source in (MACOS / directory).rglob("*"):
                path = source.relative_to(MACOS)
                if source.is_file():
                    self.copy(source, path)
        for path in (".config/tmux/foxberry.conf", ".config/tmux/nord.conf", ".config/bat/config"):
            self.copy(MACOS / path, path)
        for source in (MACOS / ".config/kitty").glob("*-theme.auto.conf"):
            self.copy(source, source.relative_to(MACOS))
        self.copy(MACOS / ".vimrc", ".vimrc")
        for source in (SETUP / "vscode-foxberry").rglob("*"):
            if source.is_file():
                path = Path(".vscode/extensions/foxberry.foxberry-1.0.0")
                self.copy(source, path / source.relative_to(SETUP / "vscode-foxberry"))


def system_dark(home):
    if home != Path.home() or not Path("/usr/bin/defaults").exists():
        return False
    result = subprocess.run(["/usr/bin/defaults", "read", "-g", "AppleInterfaceStyle"],
                            text=True, capture_output=True, check=False)
    return result.stdout.strip() == "Dark"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--home", type=Path, default=Path.home(), help="stage files in another home")
    parser.add_argument("--activate", action="store_true",
                        help="also run CLI installers and import native application preferences")
    args = parser.parse_args()
    home = args.home.expanduser().resolve()
    if args.activate and home != Path.home():
        parser.error("--activate requires the current user's home")
    installer = Installer(home, args.dry_run)
    installer.assets()
    installer.settings()
    installer.neo_vim()
    installer.write()
    if args.activate:
        action = ["/bin/bash", str(SETUP / "activate.sh")]
        if args.dry_run:
            print("Would run", *action)
        else:
            subprocess.run(action, check=True)


if __name__ == "__main__":
    main()
