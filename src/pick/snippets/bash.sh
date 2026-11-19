# >>> pick >>>
pck_insert() {
    local cmd
    cmd="$(pck)" || return
    [[ -z "$cmd" ]] && return
    READLINE_LINE="${READLINE_LINE:0:READLINE_POINT}${cmd}${READLINE_LINE:READLINE_POINT}"
    READLINE_POINT=$((READLINE_POINT + ${#cmd}))
}
bind -x '"\ep": pck_insert'
# <<< pick <<<
