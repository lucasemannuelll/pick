# >>> pick >>>
function pck_insert {
    $cmd = & pck
    if ($LASTEXITCODE -eq 0 -and $cmd) {
        [Microsoft.PowerShell.PSConsoleReadLine]::Insert($cmd)
    }
}
Set-PSReadLineKeyHandler -Chord 'Alt+p' -ScriptBlock { pck_insert }
# <<< pick <<<
