#!/usr/bin/env python3
"""
Markdown table to CSV converter.

Reads Markdown table(s) from stdin, outputs standard CSV (RFC 4180) to stdout.

Handles:
- Table header row, alignment/separator row, data rows
- Empty cells
- Cells containing commas, double quotes (properly escaped)
- Skipping non-table lines
"""

import csv
import re
import sys


# Pattern to match a valid alignment/separator cell:
#   optional colon, at least 3 dashes, optional colon
_SEPARATOR_CELL_RE = re.compile(r'^:?-{3,}:?$')


def is_separator_row(cells):
    """Check if a list of stripped cells forms a valid Markdown separator row.

    A separator row like `|:---|:---:|---:|` splits into cells that each
    match the pattern `:?-{3,}:?` (at least 3 dashes with optional colons).
    Empty strings from leading/trailing pipes are ignored.
    """
    # Filter out empty strings that come from leading/trailing pipes
    meaningful = [c for c in cells if c]
    if not meaningful:
        return False
    return all(_SEPARATOR_CELL_RE.match(c) for c in meaningful)


def parse_row(line):
    """Parse a single Markdown table row into a list of cell strings.

    Handles rows with or without leading/trailing pipes:
        | a | b | c |   -> ['a', 'b', 'c']
        a | b | c       -> ['a', 'b', 'c']
    """
    stripped = line.strip()
    if not stripped:
        return None

    # Remove leading and trailing pipe if present
    if stripped.startswith('|'):
        stripped = stripped[1:]
    if stripped.endswith('|'):
        stripped = stripped[:-1]

    # Split by pipe and strip whitespace from each cell
    cells = [cell.strip() for cell in stripped.split('|')]
    return cells


def is_table_row(line):
    """Check if a line looks like a Markdown table row (contains a pipe)."""
    return '|' in line


def convert_md_table_to_csv(input_stream, output_stream):
    """Read Markdown table(s) from input_stream, write CSV to output_stream.

    Multiple tables in the input are concatenated into one CSV output.
    Non-table lines are skipped.
    For each table: the first row is the header, the separator row is skipped,
    and subsequent rows are data.
    """
    writer = csv.writer(output_stream, lineterminator='\n')

    in_table = False
    header_seen = False

    for line in input_stream:
        if not is_table_row(line):
            # Non-table line: if we were in a table, the table has ended
            if in_table:
                in_table = False
                header_seen = False
            continue

        cells = parse_row(line)
        if cells is None:
            continue

        # Check if this is a separator/alignment row
        if is_separator_row(cells):
            # Separator row: skip it, but it confirms we're in a table
            in_table = True
            continue

        # This is a regular table row (header or data)
        if not in_table:
            in_table = True

        if not header_seen:
            # First non-separator row in a table is the header
            header_seen = True

        # Write the row as CSV
        writer.writerow(cells)


def main():
    convert_md_table_to_csv(sys.stdin, sys.stdout)


if __name__ == '__main__':
    main()
