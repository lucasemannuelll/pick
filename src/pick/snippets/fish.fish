# >>> pick >>>
function pck_insert
    set -l cmd (pck)
    if test $status -eq 0 -and -n "$cmd"
        commandline -i -- $cmd
    end
end
bind \ep pck_insert
# <<< pick <<<
