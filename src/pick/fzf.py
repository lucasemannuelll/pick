"""fzf invocation and formatting."""

import subprocess

FZF_ARGS = [
    "--exact",
    "--height=40%",
    "--layout=reverse",
    "--border",
    "--prompt= » ",
    "--delimiter=\t",
    "--with-nth=2,1",
    "--nth=1",
    "--accept-nth=1",
]

MAX_TAGS = 3


class FzfError(Exception):
    pass


def format_tags(tags: list[str]) -> str:
    if not tags:
        return ""

    shown = sorted(tags)[:MAX_TAGS]
    inner = ",".join(shown)

    if len(tags) > MAX_TAGS:
        inner += ",…"

    return f"[{inner}]"

def build_lines(entries: list[dict]) -> str:
    out = []
    for e in entries:
        tags = format_tags(e.get("tags", []))
        out.append(f"{e['command']}\t{tags}")

    return "\n".join(out)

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