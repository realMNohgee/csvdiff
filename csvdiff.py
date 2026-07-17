#!/usr/bin/env python3
"""csvdiff — Diff, compare, and analyze CSV files. Zero dependencies, pure Python stdlib."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys


def read_csv(file_arg: str):
    """Read CSV from a file or stdin, returning (headers, list of rows as dicts)."""
    if file_arg == "-":
        text = sys.stdin.read()
    else:
        with open(file_arg, "r", encoding="utf-8", newline="") as f:
            text = f.read()
    reader = csv.DictReader(io.StringIO(text))
    return reader.fieldnames, list(reader)


def cmd_compare(args: argparse.Namespace) -> int:
    """Compare two CSVs, reporting added/removed rows and changed cells."""
    try:
        h1, rows1 = read_csv(args.file1)
    except Exception as e:
        print(f"Error reading {args.file1}: {e}", file=sys.stderr)
        return 2
    try:
        h2, rows2 = read_csv(args.file2)
    except Exception as e:
        print(f"Error reading {args.file2}: {e}", file=sys.stderr)
        return 2

    key_col = args.key
    if key_col is None:
        # Default to first column
        if h1:
            key_col = h1[0]
        elif h2:
            key_col = h2[0]
        else:
            print("Error: no columns found in CSV files", file=sys.stderr)
            return 2

    if key_col not in h1 or key_col not in h2:
        missing = key_col not in h1 and "file1" or key_col not in h2 and "file2" or "both"
        print(f"Error: key column '{key_col}' not found in {missing}", file=sys.stderr)
        return 2

    # Index rows by key
    map1 = {row[key_col]: row for row in rows1}
    map2 = {row[key_col]: row for row in rows2}

    all_columns = sorted(set(h1) | set(h2))

    added = []
    removed = []
    changed = []

    for key in sorted(set(map1.keys()) | set(map2.keys())):
        in1 = key in map1
        in2 = key in map2
        if in1 and not in2:
            removed.append(key)
        elif in2 and not in1:
            added.append(key)
        else:
            # Both present — check for changed cells
            r1 = map1[key]
            r2 = map2[key]
            cell_changes = []
            for col in all_columns:
                v1 = r1.get(col, "")
                v2 = r2.get(col, "")
                if v1 != v2:
                    cell_changes.append({"column": col, "old": v1, "new": v2})
            if cell_changes:
                changed.append({key_col: key, "changes": cell_changes})

    identical = not added and not removed and not changed

    if args.format == "json":
        json.dump({
            "identical": identical,
            "added": added,
            "removed": removed,
            "changed": changed,
        }, sys.stdout, ensure_ascii=False, indent=2)
    else:
        if identical:
            print("✓ CSV files are identical")
        else:
            if added:
                print(f"Added rows ({len(added)}):")
                for a in added:
                    print(f"  + {a}")
            if removed:
                print(f"Removed rows ({len(removed)}):")
                for r in removed:
                    print(f"  - {r}")
            if changed:
                print(f"Changed rows ({len(changed)}):")
                for c in changed:
                    print(f"  ~ {c[key_col]}:")
                    for ch in c["changes"]:
                        print(f"      {ch['column']}: '{ch['old']}' → '{ch['new']}'")

    return 0 if identical else 1


def cmd_stats(args: argparse.Namespace) -> int:
    """Show statistics for a CSV file."""
    try:
        headers, rows = read_csv(args.file)
    except Exception as e:
        print(f"Error reading {args.file}: {e}", file=sys.stderr)
        return 2

    col_count = len(headers) if headers else 0
    row_count = len(rows)

    unique_counts = {}
    for h in headers:
        unique_counts[h] = len(set(row[h] for row in rows))

    if args.format == "json":
        json.dump({
            "file": args.file,
            "rows": row_count,
            "columns": col_count,
            "column_names": headers,
            "unique_values": unique_counts,
        }, sys.stdout, ensure_ascii=False, indent=2)
    else:
        print(f"File: {args.file}")
        print(f"Rows: {row_count}")
        print(f"Columns: {col_count}")
        if headers:
            print(f"Column names: {', '.join(headers)}")
        print("Unique values per column:")
        for h in headers:
            print(f"  {h}: {unique_counts[h]}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["text", "json"], default="text",
                        help="Output format (default: text)")

    p = argparse.ArgumentParser(description="csvdiff — Diff and analyze CSV files")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("compare", parents=[common],
                        help="Compare two CSV files")
    sp.add_argument("file1", help="First CSV file (- for stdin)")
    sp.add_argument("file2", help="Second CSV file (- for stdin)")
    sp.add_argument("--key", help="Column to use as row key (default: first column)")
    sp.set_defaults(func=cmd_compare)

    sp = sub.add_parser("stats", parents=[common],
                        help="Show statistics for a CSV file")
    sp.add_argument("file", help="CSV file to analyze (- for stdin)")
    sp.set_defaults(func=cmd_stats)

    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
