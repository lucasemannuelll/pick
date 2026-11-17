"""Run-count bookkeeping. Only this module mutates stats.json."""

import json
import os
from pathlib import Path

DEFAULT_STATS = Path.home() / ".config" / "pick" / "stats.json"


def load_stats(path):
    if not path.exists():
        return {}

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def increment(path, command):
    stats = load_stats(path)
    entry = stats.setdefault(command, {"run_count": 0})
    entry["run_count"] = entry.get("run_count", 0) + 1
    _save(path, stats)


def _save(path, stats):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(
        json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    os.replace(tmp, path)
