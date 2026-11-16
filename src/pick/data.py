"""Load and validate the curated commands file."""

import json
from pathlib import Path

DEFAULT_CONFIG = Path.home() / ".config" / "pick" / "commands.json"
EMPTY_DOC = {"commands": []}


class DataError(Exception):
    """Raised when the commands file is missing or malformed."""


def load_commands(path: Path) -> list[dict]:
    if not path.exists():
        raise DataError(
            f"file not found: {path}\n"
            "hint: run 'pck --create to create it'"
        )

    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise DataError(f"invalid JSON in {path}: {e}") from e

    if not isinstance(doc, dict) or "commands" not in doc:
        raise DataError(f"{path}: missing top-level 'commands' key")

    entries = doc["commands"]
    if not isinstance(entries, list):
        raise DataError(f"{path}: 'commands' must be a list")

    seen = set()

    for i, entry in enumerate(entries):
        if not isinstance(entry, dict) or "command" not in entry:
            raise DataError(f"{path}: entry {i} is missing 'command'")

        cmd = entry["command"]
        if not isinstance(cmd, str) or not cmd:
            raise DataError(f"{path}: entry {i} has empty/invalid 'command'")

        seen.add(cmd)
        tags = entry.get("tags", [])
        if not isinstance(tags, list) or not all(
            isinstance(t, str) for t in tags
        ):
            raise DataError(f"{path}: entry {i} 'tags' must be a list of strings")

        entry["tags"] = tags

    return entries


def create_empty(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise DataError(f"file already exists: {path}")

    path.write_text(json.dumps(EMPTY_DOC, indent=2) + "\n", encoding="utf-8")
