"""fzf invocation and formatting."""

import subprocess

FZF_ARGS = [
    "--exact",
    "--height=40%",
    "--layout=reverse",
    "--border",
    "--prompt= » ",
]


class FzfError(Exception):
    pass


def build_lines(entries):
    return "\n".join(e["command"] for e in entries)


def select(entries):
    try:
        result = subprocess.run(
            ["fzf", *FZF_ARGS],
            input=build_lines(entries),
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError as e:
        raise FzfError("fzf not found") from e

    if result.returncode == 130:
        return None
    if result.returncode != 0:
        raise FzfError(f"fzf exited with error: {result.returncode}")

    picked = result.stdout.strip()
    if not picked:
        return None

    for e in entries:
        if e["command"] == picked:
            return e

    raise FzfError(f"selected command not found in list: {picked!r}")
