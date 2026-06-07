# linecount-cli

A small command line tool that walks a directory tree and reports how many
lines of each file are code, comments, or blank. Handy for a quick size
check without pulling in a dependency.

## Quick start

```
python -m src.linecount src/ --ext py,sh
```

Sample output:

```
file                                              code comment  blank
------------------------------------------------ -------- ------- ------
src/linecount.py                                   104      12     18
src/report.py                                       31       4      8
------------------------------------------------ -------- ------- ------
total                                              135      16     26
```

## Flags

| Flag | Default | What it does |
| --- | --- | --- |
| `paths` | required | One or more files or directories to scan. |
| `--ext` | empty | Comma separated list such as `py,sh`. Empty scans every file. |
| `--json` | off | Print per-file counts as JSON instead of a table. |
| `--quiet` | off | Hide per-file rows and print only the totals. |

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Scan finished and the report was printed. |
| 2 | A path was missing or unreadable; nothing was scanned. |

## How lines are classified

- Blank: the line is empty after stripping whitespace.
- Comment: a Python line starting with `#`, a shell, TOML or YAML line
  starting with `#`, or a C style line starting with `//`, `/*` or `*`.
- Code: everything else.

Directories such as `.git`, `node_modules`, `build` and `__pycache__` are
skipped while walking.

## Tests

```
python -m unittest discover -s tests
```
