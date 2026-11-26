-- Foxberry palette adapted to NvChad's base46 theme API.
local theme = vim.deepcopy(require("base46.themes.nord"))
local foxberry = require("foxberry")

theme.type = "light"
theme.base_30 = {
  white = "#2E3440",
  darker_black = "#E5E9F0",
  black = "#ECEFF4",
  black2 = "#E5E9F0",
  one_bg = "#D8DEE9",
  one_bg2 = "#C9D0DC",
  one_bg3 = "#CBD2DE",
  grey = "#6A7488",
  grey_fg = "#6A7488",
  grey_fg2 = "#707B90",
  light_grey = "#737E93",
  red = "#BE525A",
  baby_pink = "#A35E75",
  pink = "#A35E75",
  line = "#C9D0DC",
  green = "#4E8044",
  vibrant_green = "#4E8044",
  blue = "#5374B3",
  nord_blue = "#3F79A8",
  yellow = "#967044",
  sun = "#967044",
  purple = "#986393",
  dark_purple = "#986393",
  teal = "#36816F",
  orange = "#B15E37",
  cyan = "#287F92",
  statusline_bg = "#E5E9F0",
  lightbg = "#D8DEE9",
  pmenu_bg = "#D8DEE9",
  folder_bg = "#5374B3",
}
for key, color in pairs(theme.base_16) do
  local map = (key == "base00" or key == "base01" or key == "base02") and foxberry.BG or foxberry.FG
  theme.base_16[key] = map[color:upper()] or color
end
theme.base_16.base03 = "#6A7488"
theme.polish_hl = {
  treesitter = {
    ["@punctuation.bracket"] = { fg = theme.base_30.white },
    ["@punctuation.delimiter"] = { fg = theme.base_30.white },
  },
}

return require("base46").override_theme(theme, "foxberry")
