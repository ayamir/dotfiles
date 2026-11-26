" Foxberry for Vim, using the palette from the Foxberry project.
set background=light
highlight clear
if exists("syntax_on")
  syntax reset
endif
let g:colors_name = 'foxberry'
highlight Normal       guifg=#3B4252 guibg=#ECEFF4 ctermfg=0 ctermbg=NONE
highlight Comment      guifg=#6A7488 gui=italic ctermfg=7
highlight Constant     guifg=#986393 ctermfg=5
highlight String       guifg=#4E8044 ctermfg=2
highlight Identifier   guifg=#3B4252 ctermfg=0
highlight Function     guifg=#287F92 ctermfg=6
highlight Statement    guifg=#5374B3 gui=bold ctermfg=4
highlight PreProc      guifg=#986393 ctermfg=5
highlight Type         guifg=#36816F ctermfg=6
highlight Special      guifg=#B15E37 ctermfg=3
highlight Error        guifg=#BE525A guibg=#ECEFF4 ctermfg=1 ctermbg=NONE
highlight Todo         guifg=#2E3440 guibg=#EBCB8B ctermfg=0 ctermbg=3
highlight Visual       guibg=#D8DEE9 gui=NONE ctermbg=15
highlight StatusLine   guifg=#2E3440 guibg=#D8DEE9 gui=bold
highlight StatusLineNC guifg=#434C5E guibg=#E5E9F0 gui=NONE
highlight LineNr       guifg=#6A7488 guibg=#ECEFF4
highlight CursorLine   guibg=#E5E9F0
highlight CursorLineNr guifg=#A35E75 guibg=#E5E9F0 gui=bold
highlight Search       guifg=#2E3440 guibg=#EBCB8B
highlight MatchParen   guifg=#2E3440 guibg=#88C0D0
highlight Pmenu        guifg=#3B4252 guibg=#E5E9F0
highlight PmenuSel     guifg=#2E3440 guibg=#D8DEE9
highlight DiffAdd      guifg=#4E8044 guibg=#E5E9F0
highlight DiffChange   guifg=#5374B3 guibg=#E5E9F0
highlight DiffDelete   guifg=#BE525A guibg=#E5E9F0
