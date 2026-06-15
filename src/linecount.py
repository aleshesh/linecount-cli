"""Count code, comment and blank lines for selected file extensions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.report import format_table, summarize

SKIP_DIRS = {
    ".git",
    ".hg",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "build",
    "dist",
}

HASH_COMMENT_EXTS = {"py", "sh", "bash", "rb", "yml", "yaml", "toml", "pl"}
SLASH_COMMENT_EXTS = {"c", "h", "js", "ts", "go", "rs", "java", "sol", "css", "kt"}


def parse_extensions(raw: str) -> set[str]:
    """Turn ``"py, .SH"`` into ``{"py", "sh"}``."""
    if not raw:
        return set()
    parts = (piece.strip().lstrip(".").lower() for piece in raw.split(","))
    return {piece for piece in parts if piece}


def classify_line(line: str, ext: str) -> str:
    """Return ``blank``, ``comment`` or ``code`` for a single raw line."""
    stripped = line.strip()
    if not stripped:
        return "blank"
    if ext in HASH_COMMENT_EXTS and stripped.startswith("#"):
        return "comment"
    if ext in SLASH_COMMENT_EXTS:
        if stripped.startswith("//") or stripped.startswith("/*"):
            return "comment"
        if stripped.startswith("*"):
            return "comment"
    return "code"


def count_file(path: Path, ext: str | None = None) -> dict[str, int]:
    """Count the lines of one file, tolerating undecodable bytes."""
    suffix = ext or path.suffix.lstrip(".").lower()
    counts = {"code": 0, "comment": 0, "blank": 0}
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return counts
    for line in text.splitlines():
        counts[classify_line(line, suffix)] += 1
    return counts


def iter_files(root: Path, extensions: set[str]):
    """Yield matching files below ``root``, skipping vendored directories."""
    if root.is_file():
        yield root
        return
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        suffix = path.suffix.lstrip(".").lower()
        if extensions and suffix not in extensions:
            continue
        yield path


def collect(root: Path, extensions: set[str]) -> dict[str, dict[str, int]]:
    """Count every matching file below ``root`` keyed by its path string."""
    results: dict[str, dict[str, int]] = {}
    for path in iter_files(root, extensions):
        results[str(path)] = count_file(path)
    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="linecount",
        description="Count code, comment and blank lines for chosen extensions.",
    )
    parser.add_argument("paths", nargs="+", help="files or directories to scan")
    parser.add_argument("--ext", default="", help="comma separated extensions, e.g. py,sh")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of a table")
    parser.add_argument("--quiet", action="store_true", help="print only the totals row")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    extensions = parse_extensions(args.ext)
    results: dict[str, dict[str, int]] = {}
    for raw in args.paths:
        root = Path(raw)
        if not root.exists():
            print(f"linecount: missing path: {raw}", file=sys.stderr)
            return 2
        results.update(collect(root, extensions))
    totals = summarize(results)
    if args.json:
        print(json.dumps({"files": results, "totals": totals}, indent=2))
        return 0
    print(format_table(results, totals, quiet=args.quiet))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
