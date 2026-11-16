import argparse
import sys
from pathlib import Path

from . import data, fzf, output, setup, stats

def build_parser():
    p = argparse.ArgumentParser(prog="pck", description="place a bookmarked cmd at cursor")
    
    p.add_argument("--print", action="store_true", help="print selected command on stdout")
    p.add_argument("--create", action="store_true", help="create empty commands.json")
    p.add_argument("--setup", action="store_true", help="print shell snippet")
    p.add_argument("--install", action="store_true", help="append shell script")
    p.add_argument("--file", type=Path, default=data.DEFAULT_CONFIG, help=f"command file: {data.DEFAULT_CONFIG}")
    p.add_argument("--stats-file", type=Path, default=stats.DEFAULT_STATS, help=f"stats file: {stats.DEFAULT_STATS}")
    
    return p

def _sort_key(entry, stats_map):
    return stats_map.get(entry["command"], {}).get("run_count", 0)

def main(argv):
    args = build_parser().parse_args(argv)
    
    if args.install and not args.setup:
        print("pck: --install requires --setup", file=sys.stderr)
        return 1
    
    if args.create:
        try:
            data.create_empty(args.file)
        except data.DataError as e:
            print(f"pck: {e}", file=sys.stderr)
            return 1
        print(args.file, file=sys.stderr)
        return 0
    
    if args.setup:
        try:
            if args.install:
                setup.install_setup()
            else:
                setup.print_setup()
        except setup.SetupError as e:
            print(f"pck: {e}", file=sys.stderr)
            return 1
        return 0
    
    try:
        entries = data.load_commands(args.file)
    except data.DataError as e:
        print(f"pck: {e}", file=sys.stderr)
        return 1
    
    if not entries:
        print("pck: no commands in file", file=sys.stderr)
        return 1
    
    stats_map = stats.load_stats(args.stats_file)
    
    ordered = sorted(entries, key=lambda e: _sort_key(e, stats_map), reverse=True)
    
    try:
        picked = fzf.select(ordered)
    except fzf.FzfError as e:
        print(f"pck: {e}", file=sys.stderr)
        return 1
    
    if picked is None:
        return 0
    
    output.emit_command(args.stats_file, picked["command"])
    
    try:
        stats.increment(args.stats_file, picked["command"])
    except OSError as e:
        print(f"pck: warning: stats not saved: {e}", file=sys.stderr)
        
    return 0

def cli():
    sys.exit(main(sys.argv[1:]))

if __name__ == "__main__":
    cli()
