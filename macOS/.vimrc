source $VIMRUNTIME/defaults.vim

" Match the system appearance at startup.
if exists('+termguicolors')
  set termguicolors
endif
let s:appearance = empty($FOXBERRY_APPEARANCE) && has('macunix')
      \ ? trim(system('/usr/bin/defaults read -g AppleInterfaceStyle 2>/dev/null'))
      \ : $FOXBERRY_APPEARANCE
if tolower(s:appearance) ==# 'dark'
  colorscheme nord
else
  colorscheme foxberry
endif
