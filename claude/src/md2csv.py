#!/usr/bin/env python3
"""Markdown table to CSV converter.

Reads Markdown from stdin, extracts tables, and outputs CSV to stdout.
Handles empty cells, commas, quotes, and skips non-table lines.
"""

import csv
import re
import sys


def is_table_row(line: str) -> bool:
    """Check if a line looks like a Markdown table row."""
    stripped = line.strip()
    return stripped.startswith("|") and stripped.endswith("|")


def is_separator_row(line: str) -> bool:
    """Check if a line is an alignment/separator row like | --- | :---: |."""
    cells = parse_row(line)
    if not cells:
        return False
    return all(re.match(r"^:?-{3,}:?$", cell.strip()) for cell in cells)


def parse_row(line: str) -> list[str]:
    """Parse a Markdown table row into a list of cell values."""
    stripped = line.strip()
    # Remove leading and trailing pipes, then split by pipe
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    # Split by pipe and strip whitespace from each cell
    return [cell.strip() for cell in stripped.split("|")]


def convert(input_lines: list[str]) -> list[list[str]]:
    """Convert Markdown table lines to rows of cell values.

    Collects consecutive table lines into blocks. For each block,
    the first row is the header, the second must be the separator
    (which is skipped), and the rest are data rows.

    Non-table lines are ignored.
    """
    rows: list[list[str]] = []
    block: list[str] = []

    def flush_block():
        if len(block) < 2:
            return
        # block[0] = header, block[1] should be separator
        if not is_separator_row(block[1]):
            return
        # Header
        rows.append(parse_row(block[0]))
        # Data rows (skip separator at index 1)
        for line in block[2:]:
            rows.append(parse_row(line))

    for line in input_lines:
        if is_table_row(line):
            block.append(line)
        else:
            flush_block()
            block = []

    flush_block()
    return rows


def main():
    input_lines = sys.stdin.read().splitlines()
    rows = convert(input_lines)
    if not rows:
        return
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerows(rows)


if __name__ == "__main__":
    main()
