## pick

A tiny CLI that bookmarks your most-used shell commands and drops the one you pick right at your readline cursor — no copying, no pasting, no retyping.

`pick` opens an [fzf](https://github.com/junegunn/fzf) menu of curated commands stored in a JSON file, ordered by how often you've used each one. Selecting an entry inserts it directly into your current prompt, so you can edit it and hit enter.

## Features

- **Fuzzy selection** of bookmarked commands via `fzf`
- **Usage-ranked ordering** — commands you pick most often float to the top
- **Inline insertion** at the readline cursor for `bash` and `zsh`
- **Minimal, editable storage** — a plain `commands.json` you own
- **Atomic stats writes** so a crash never corrupts your usage data
- **Zero runtime dependencies** beyond `fzf` itself

## Requirements

- Python **3.14+**
- [`fzf`](https://github.com/junegunn/fzf) on your `PATH`
- `bash` or `zsh` (for the shell integration)

## Installation

This project is managed with [uv](https://docs.astral.sh/uv/). Install `uv` first if you don't already have it.

Then, from a checkout of the repository:

```sh
uv sync
uv pip install -e .
```

This installs the `pck` entry point into your uv-managed environment. To make it available globally, either add the environment's `bin` directory to your `PATH` or install as a tool:

```sh
uv tool install .
```

## Setup

Create your commands file and wire up the shell integration.

### 1. Create the commands file

```sh
pck --create
```

This writes an empty document to `~/.config/pick/commands.json`.

### 2. Add some commands

Edit the file and add entries like so:

```json
{
  "commands": [
    { "command": "git rebase -i HEAD~3", "tags": ["git"] },
    { "command": "docker compose up -d --build", "tags": ["docker"] },
    { "command": "rg --hidden --glob '!.git' ''" }
  ]
}
```

Only `command` is required; `tags` is optional.

### 3. Install shell integration

Print the snippet for your shell and append it manually:

```sh
pck --setup
```

Or let `pick` append it to your `~/.bashrc` / `~/.zshrc` automatically:

```sh
pck --setup --install
```

The integration binds the picker to **`Alt+P`** (`\ep` in bash, `^[p` in zsh), which opens `fzf` and inserts your selection at the cursor.

> Auto-install is supported only for `bash` and `zsh`. Other shells will get a printed snippet to adapt.

## Usage

With the shell integration active, press `Alt+P` at any prompt:

```
$ » 
```

Pick a command, and it appears inline:

```
$ git rebase -i HEAD~3
```

You can also drive the picker directly:

```sh
# Print the selected command to stdout (used by the shell integration)
pck --print

# Use an alternate commands file
pck --print --file ./my-commands.json
```

### Commands

| Flag                | Description                                                         |
| ------------------- | ------------------------------------------------------------------- |
| `--print`           | Open the picker and print the selected command to stdout            |
| `--create`          | Create an empty `commands.json` (errors if it already exists)       |
| `--setup`           | Print the shell integration snippet                                 |
| `--install`         | With `--setup`, append the snippet to your rc file                  |
| `--file PATH`       | Path to the commands file (default: `~/.config/pick/commands.json`) |
| `--stats-file PATH` | Path to the stats file (default: `~/.config/pick/stats.json`)       |

## How it works

`pick` is intentionally small:

- **`data.py`** loads and validates `commands.json` (the source of truth for what you can pick)
- **`stats.py`** tracks a per-command `run_count` in `stats.json`, written atomically via a temp file
- **`fzf.py`** formats entries and shells out to `fzf`, returning the chosen command
- **`output.py`** writes the selected command to stdout, which the shell integration splices into the readline buffer
- **`setup.py`** generates and optionally installs the bash/zsh snippets
- **`cli.py`** ties it all together behind the `pck` entry point

Commands are sorted by usage count before being handed to `fzf`, so muscle-memory favorites stay near the top.

### Files

| Path                           | Purpose                  |
| ------------------------------ | ------------------------ |
| `~/.config/pick/commands.json` | Your curated commands    |
| `~/.config/pick/stats.json`    | Per-command usage counts |

Both paths can be overridden with `--file` and `--stats-file`.

## Development

```sh
# Install the project and its dev environment
uv sync

# Run the CLI from source
uv run pck --help

# Run as a module
uv run python -m pick --help
```

To add a feature, edit the relevant module under `src/pick/` — the pieces are deliberately decoupled so each can be tested in isolation.
