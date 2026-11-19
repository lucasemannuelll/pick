# >>> pick >>>
pck_insert() {
    local cmd
    cmd="$(pck)" || return
    [[ -z "$cmd" ]] && return
    LBUFFER="${LBUFFER}${cmd}"
}
pck-insert() { pck_insert; }
zle -N pck-insert
bindkey '^[p' pck-insert
# <<< pick <<<
