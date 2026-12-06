# macOS 主题

亮色使用 Foxberry，暗色使用 Nord。主题文件按用户目录结构放在本目录，安装时把主题设置合并到已有应用配置。

```sh
python3 macOS/theme-setup/install.py --dry-run --activate
python3 macOS/theme-setup/install.py --activate
```

- 默认安装主题文件和设置。加上 `--activate` 会重建 bat 缓存、安装 VS Code 扩展、导入 Apple Terminal 和 Rex 主题、设置 Typora 亮暗主题，并安装或重载 Paseo 插件。Rex 导入需要已打开的本机客户端。已有文件和原生应用偏好设置的备份分别保存在 `~/.local/state/foxberry-dotfiles-*` 和 `~/.local/state/foxberry-native-*`。
- Ghostty、Kitty、tmux、Tern、Herdr、tty7、Zed、Sublime Text、Typora、Vim、Yazi、bat、Atuin、fzf、eza、zsh 高亮、Delta、Lazygit、Codex CLI 和 Claude Code 的主题文件及设置都在这里。Codex CLI 和 Claude Code 从交互式 zsh 启动时选用当时的系统外观。NvChad 补丁适用于这次使用的配置版本，安装器会先核对补丁能否应用。已包含这次改动的配置也可直接运行安装器。
- Paseo 的两个主题在 **Settings → Appearance** 手动选择。Apple Terminal 在 macOS 当前外观下设定默认描述文件，之后可从描述文件菜单切换。Ego Lite 的 **Device** 外观使用浏览器设置，Ego Lite 没有独立的 Foxberry 和 Nord 自定义主题设置。

Foxberry 文件来自 [miskiewiczm/foxberry](https://github.com/miskiewiczm/foxberry)。许可证和第三方声明见 [theme-setup](./theme-setup)。Nord 的 Zed 和 Sublime Text 版本分别来自 [zed-nord-theme](https://github.com/mikasius/zed-nord-theme/tree/d0b459c49797aec598622bed992537e4a83688da) 和 [nordtheme/sublime-text](https://github.com/nordtheme/sublime-text/tree/91eae63dc83ed501aa133d8f3266c301ab0cbf68)。

## Tern 配置

[settings.json](./tern/settings.json) 是本机 Tern 设置快照，包含以 `Ctrl+b` 为前缀的窗格和标签页键位。Tern 在 macOS 上从 `~/Library/Application Support/Tern/settings.json` 读取设置。同步后在 Tern 命令面板运行 **Reload settings**。

部分键位调用 Smart Splits 配套插件。本机还加载了 Projects Dashboard。可从各自的仓库安装。

```sh
tern plugin install github.com/ayamir/smart-splits-backend-tern
tern plugin install github.com/ayamir/tern-projects/tern-plugin
```
