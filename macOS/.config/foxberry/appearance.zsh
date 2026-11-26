# Interactive colors for the macOS appearance.
_foxberry_mode() {
  case ${FOXBERRY_APPEARANCE:-$(/usr/bin/defaults read -g AppleInterfaceStyle 2>/dev/null)} in
    [Dd]ark) print -r -- dark ;;
    *) print -r -- light ;;
  esac
}

typeset -g FOXBERRY_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/foxberry"
if [[ $(_foxberry_mode) == light ]]; then
  source "$FOXBERRY_DIR/shell/foxberry.zsh"
  typeset -A _foxberry_syntax=(
    comment '#6A7488' command '#5374B3' builtin '#5374B3'
    function '#287F92' reserved-word '#986393' alias '#5374B3'
    path '#36816F' single-quoted-argument '#4E8044'
    double-quoted-argument '#4E8044' unknown-token '#BE525A'
  )
else
  export LS_COLORS='di=34:ln=36:ex=32:or=31:mi=31'
  export EZA_COLORS='di=34:ln=36:ex=32'
  zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
  export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS:+$FZF_DEFAULT_OPTS }--color=fg:#d8dee9,bg:-1,fg+:#eceff4,bg+:#3b4252,hl:#88c0d0,hl+:#8fbcbb,info:#81a1c1,prompt:#88c0d0,pointer:#88c0d0,marker:#a3be8c,spinner:#b48ead,header:#ebcb8b,border:#4c566a,gutter:#2e3440"
  ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#8191AD'
  typeset -A _foxberry_syntax=(
    comment '#8191AD' command '#88C0D0' builtin '#88C0D0'
    function '#8FBCBB' reserved-word '#B48EAD' alias '#88C0D0'
    path '#8FBCBB' single-quoted-argument '#A3BE8C'
    double-quoted-argument '#A3BE8C' unknown-token '#BF616A'
  )
fi
if (( ${+ZSH_HIGHLIGHT_STYLES} )); then
  for _foxberry_key in ${(k)_foxberry_syntax}; do
    ZSH_HIGHLIGHT_STYLES[$_foxberry_key]=fg=${_foxberry_syntax[$_foxberry_key]}
  done
fi
unset _foxberry_key _foxberry_syntax

codex() {
  local selected=foxberry
  [[ $(_foxberry_mode) == dark ]] && selected=nord
  command codex -c "tui.theme=\"$selected\"" "$@"
}

claude() {
  local selected=foxberry arg
  for arg in "$@"; do
    case $arg in
      --settings|--settings=*) command claude "$@"; return ;;
    esac
  done
  [[ $(_foxberry_mode) == dark ]] && selected=nord
  command claude --settings "{\"theme\":\"custom:$selected\"}" "$@"
}

delta() {
  local mode=$(_foxberry_mode) selected=Foxberry
  [[ $mode == dark ]] && selected=Nord
  BAT_THEME="$selected" command delta --syntax-theme "$selected" "--$mode" "$@"
}

lazygit() {
  local arg config_dir
  for arg in "$@"; do
    case $arg in
      -ucf|--use-config-file*|-ucd|--use-config-dir*) command lazygit "$@"; return ;;
    esac
  done
  [[ -n $LG_CONFIG_FILE ]] && { command lazygit "$@"; return; }
  config_dir=$(command lazygit --print-config-dir) || return
  command lazygit --use-config-file "$config_dir/config.yml,$FOXBERRY_DIR/lazygit-$(_foxberry_mode).yml" "$@"
}

export ATUIN_THEME__NAME="foxberry-$(_foxberry_mode)"
