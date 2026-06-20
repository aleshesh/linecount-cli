"""Formatting helpers for linecount output."""

from __future__ import annotations

COLUMNS = ("code", "comment", "blank")


def summarize(results: dict[str, dict[str, int]]) -> dict[str, int]:
    """Add up every per-file count into one totals mapping."""
    totals = {name: 0 for name in COLUMNS}
    for counts in results.values():
        for name in COLUMNS:
            totals[name] += counts[name]
    totals["total"] = sum(totals[name] for name in COLUMNS)
    return totals


def _row(label: str, counts: dict[str, int], width: int) -> str:
    cells = "".join(str(counts[name]).rjust(7) for name in COLUMNS)
    return f"{label.ljust(width)}{cells}"


def format_table(
    results: dict[str, dict[str, int]],
    totals: dict[str, int],
    quiet: bool = False,
) -> str:
    """Render a fixed width table with a header and a totals row."""
    labels = ["file"] + list(results)
    width = min(max(len(label) for label in labels), 48)
    header = "file".ljust(width) + "".join(name.rjust(7) for name in COLUMNS)
    rule = "-" * len(header)
    lines = [header, rule]
    if not quiet:
        for name in sorted(results):
            lines.append(_row(name[:width], results[name], width))
    lines.append(rule)
    lines.append(_row("total", totals, width))
    return "\n".join(lines)


def percentage(part: int, whole: int) -> float:
    """Return ``part`` as a rounded percentage of ``whole``."""
    if whole <= 0:
        return 0.0
    return round(part * 100.0 / whole, 1)
