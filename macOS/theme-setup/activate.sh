#!/usr/bin/env bash
set -euo pipefail

setup_dir=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HOME/.local/state"
backup_dir=$(mktemp -d "$HOME/.local/state/foxberry-native-XXXXXX")

if command -v bat >/dev/null 2>&1; then
  bat cache --build
fi

if command -v code >/dev/null 2>&1; then
  extensions=$(code --list-extensions)
  if ! grep -Fxiq arcticicestudio.nord-visual-studio-code <<< "$extensions"; then
    code --install-extension arcticicestudio.nord-visual-studio-code
  fi
  if ! grep -Fxiq foxberry.foxberry <<< "$extensions"; then
    package_dir=$(mktemp -d)
    trap 'rm -rf "$package_dir"' EXIT
    (cd "$setup_dir/vscode-foxberry" && npx --yes @vscode/vsce package \
      --allow-missing-repository --skip-license --out "$package_dir/foxberry.vsix")
    code --install-extension "$package_dir/foxberry.vsix"
  fi
fi

if [[ -d /System/Applications/Utilities/Terminal.app ]]; then
  defaults export com.apple.Terminal "$backup_dir/com.apple.Terminal.plist" 2>/dev/null || true
  swift "$setup_dir/terminal.swift" "$setup_dir/terminal-profiles.plist"
fi

if [[ -d /Applications/Typora.app || -d "$HOME/Applications/Typora.app" ]]; then
  defaults export abnerworks.Typora "$backup_dir/abnerworks.Typora.plist" 2>/dev/null || true
  defaults write abnerworks.Typora theme -string Foxberry
  defaults write abnerworks.Typora darkTheme -string Nord
  defaults write abnerworks.Typora useSeparateDarkTheme -bool true
fi

rex_cli=$(command -v rex || true)
if [[ -z "$rex_cli" ]]; then
  for app in '/Applications/Rex Beta.app' '/Applications/Rex.app'; do
    candidate="$app/Contents/Helpers/Rex Server.rex/Contents/MacOS/rex"
    if [[ -x "$candidate" ]]; then
      rex_cli=$candidate
      break
    fi
  done
fi
if [[ -n "$rex_cli" ]]; then
  rex_client=$( { "$rex_cli" --autostart=false client ls --json 2>/dev/null || printf '{}\n'; } | python3 -c '
import json, os, sys
try:
    clients = json.load(sys.stdin)["clients"]
except (ValueError, KeyError):
    clients = []
local_pids = {int(pid) for pid in os.popen("pgrep -x Rex").read().split()}
print(next((c["client_id"] for c in clients if c.get("connection_state") == "connected"
            and c.get("info", {}).get("kind") == "app"
            and c.get("principal", {}).get("transport") == "unix"
            and c.get("principal", {}).get("pid") in local_pids), ""))
')
  if [[ -n "$rex_client" ]]; then
    defaults export com.superlogical.rex "$backup_dir/com.superlogical.rex.plist" 2>/dev/null || true
    if ! python3 "$setup_dir/rex-matches.py"; then
      "$rex_cli" -C "$rex_client" do client.theme.import "path=$HOME/.config/ghostty/themes/Foxberry"
      "$rex_cli" -C "$rex_client" do client.theme.import "path=$HOME/.config/ghostty/themes/Nord"
    fi
    "$rex_cli" -C "$rex_client" do client.setting.interface.appearance.scheme value=auto
  else
    printf '%s\n' 'Skip Rex import: no connected local Rex app.'
  fi
fi

if command -v paseo >/dev/null 2>&1; then
  paseo_source="$HOME/.config/foxberry/paseo-theme"
  if paseo plugin ls foxberry-nord --json | python3 -c '
import json, sys
try:
    items = json.load(sys.stdin)
except ValueError:
    sys.exit(2)
sys.exit(0 if items else 1)
'; then
    paseo plugin reload foxberry-nord
  else
    paseo plugin install "$paseo_source"
  fi
fi

printf 'Native preference backups: %s\n' "$backup_dir"
