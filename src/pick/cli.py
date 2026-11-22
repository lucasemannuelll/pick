import argparse
import sys

from . import data, fzf, output, setup, stats


def build_parser():
    p = argparse.ArgumentParser(
        prog="pck", description="place a bookmarked cmd at cursor"
    )

    p.add_argument(
        "--create", action="store_true", help="create empty commands.json"
    )

    p.add_argument("--setup", action="store_true", help="print shell snippet")

    p.add_argument(
        "--install", action="store_true", help="append shell script"
    )

    return p


def _sort_key(entry, stats_map):
    return stats_map.get(entry["command"], {}).get("run_count", 0)


def _err(msg):
    print(f"pck: {msg}", file=sys.stderr)


def _handle_create(args):
    try:
        data.create_empty(data.DEFAULT_CONFIG)
    except data.DataError as e:
        _err(e)
        return 1
    print(args.file, file=sys.stderr)
    return 0


def _handle_setup(args):
    try:
        if args.install:
            setup.install_setup()
        else:
            setup.print_setup()
    except setup.SetupError as e:
        _err(e)
        return 1
    return 0


def _load_and_order(args):
    entries = data.load_commands(data.DEFAULT_CONFIG)
    if not entries:
        raise data.DataError("no commands in file")
    stats_map = stats.load_stats(stats.DEFAULT_STATS)
    return sorted(entries, key=lambda e: _sort_key(e, stats_map), reverse=True)


def _handle_select(args):
    try:
        ordered = _load_and_order(args)
    except data.DataError as e:
        _err(e)
        return 1

    try:
        picked = fzf.select(ordered)
    except fzf.FzfError as e:
        _err(e)
        return 1

    if picked is None:
        return 0

    output.emit_command(picked["command"])

    try:
        stats.increment(
            stats.DEFAULT_STATS, picked["command"], picked.get("tags", [])
        )
    except OSError as e:
        print(f"pck: warning: stats not saved: {e}", file=sys.stderr)

    return 0


def main(argv):
    args = build_parser().parse_args(argv)

    if args.install and not args.setup:
        _err("--install requires --setup")
        return 1

    if args.create:
        return _handle_create(args)

    if args.setup:
        return _handle_setup(args)

    return _handle_select(args)


def cli():
    sys.exit(main(sys.argv[1:]))


if __name__ == "__main__":
    cli()
