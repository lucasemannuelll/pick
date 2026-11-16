"""Shell integration: snippet generation and optional install."""

import os
import sys
from pathlib import Path

MARKER = "# >>> pick >>>"
END_MARKER = "# <<< pick <<<"

BASH_SNIPPET = f"""
{MARKER}
pck_insert() {{
    local cmd
    cmd="$(pck --print)" || return
    [[ -z "$cmd" ]] && return
    READLINE_LINE="${{READLINE_LINE:0:READLINE_POINT}}${{cmd}}${{READLINE_LINE:READLINE_POINT}}"
    READLINE_POINT=$((READLINE_POINT + ${{#cmd}}))
}}
bind -x '"\\ep": pck_insert'
{END_MARKER}
"""

ZSH_SNIPPET = f"""{MARKER}
pck_insert() {{
    local cmd
    cmd="$(pck --print)" || return
    [[ -z "$cmd" ]] && return
    LBUFFER="${{LBUFFER}}${{cmd}}"
}}
pck-insert() {{ pck_insert; }}
zle -N pck-insert
bindkey '^[p' pck-insert
{END_MARKER}
"""

class SetupError(Exception):
    """Raised when shell integration cannot be installed."""

def shell_name():
    return Path(os.environ.get("SHELL", "")).name

def rc_file(shell):
    home = Path.home()
    return {
        "bash": home / ".bashrc",
        "zsh": home / ".zshrc",
    }[shell]

def snippet_for(shell):
    return {"bash": BASH_SNIPPET, "zsh": ZSH_SNIPPET}[shell]

def print_setup():
    shell = shell_name()
    if shell not in ("bash", "zsh"):
        print(
            f"pck: no auto-install for shell {shell!r}.\n"
            "bash users: append the snippet below to ~/.bashrc\n"
            "zsh users:  append the snippet below to ~/.zshrc\n",
        )
        print(BASH_SNIPPET)
        return
    rc = rc_file(shell)
    print(f"# append to {rc}")
    print()
    print(snippet_for(shell))

def install_setup():
    shell = shell_name()

    if shell not in ("bash", "zsh"):
        raise SetupError(
            f"--install not supported for shell {shell!r}; "
            "run `pck --setup` and install manually"
        )

    rc = rc_file(shell)
    existing = rc.read_text(encoding="utf-8") if rc.exists() else ""

    if MARKER in existing:
        print(f"pck: already installed in {rc}", file=sys.stderr)
        return

    with rc.open("a", encoding="utf-8") as f:
        f.write("\n" + snippet_for(shell))

    print(f"pck: installed in {rc}", file=sys.stderr)
