"""Shell integration: snippet generation and optional install."""

import os
import shutil
import sys
from importlib.resources import files
from pathlib import Path

MARKER = "# >>> pick >>>"
END_MARKER = "# <<< pick <<<"


class SetupError(Exception):
    """Raised when shell integration cannot be installed."""


def _ext_path(shell):
    return {
        "bash": "sh",
        "zsh": "zsh",
        "fish": "fish",
        "powershell": "ps1"
    }[shell]


def _snippet_path(shell):
    return files("pick.snippets") / f"{shell}.{_ext_path(shell)}"


def snippet_for(shell):
    return _snippet_path(shell).read_text(encoding="utf-8")


def shell_name():
    shell = Path(os.environ.get("SHELL", "")).name()
    if shell:
        return shell

    if os.environ.get("PSModulePath"):
        return "powershell"

    return "unknown"


def _powershell_profile():
    if shutil.which("pwsh"):
        return (
            Path.home()
            / "Documents"
            / "PowerShell"
            / "Microsoft.PowerShell_profile.ps1"
        )

    return (
        Path.home()
        / "Documents"
        / "WindowsPowerShell"
        / "Microsoft.PowerShell_profile.ps1"
    )


def rc_file(shell):
    home = Path.home()
    return {
        "bash": home / ".bashrc",
        "zsh": home / ".zshrc",
        "fish": home / ".config" / "fish" / "config.fish",
        "powershell": _powershell_profile(),
    }[shell]


SUPPORTED = {"bash", "zsh", "fish", "powershell"}


def print_setup():
    shell = shell_name()
    if shell not in SUPPORTED:
        print(
            f"pck: no auto-install for shell {shell!r}.\n"
            "Supported shells: bash, zsh, fish, powershell.\n"
            "Append the bash snippet below to your shell's rc file, or run\n"
            "`pck --setup` from a supported shell.\n",
        )
        print(snippet_for("bash"))
        return
    print(f"# append to {rc_file(shell)}")
    print()
    print(snippet_for(shell))


def install_setup():
    shell = shell_name()

    if shell not in SUPPORTED:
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
