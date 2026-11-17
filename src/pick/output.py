"""The single output backend: raw stdout for readline insertion."""

import sys


def emit_command(command):
    sys.stdout.write(command)
    sys.stdout.flush()
