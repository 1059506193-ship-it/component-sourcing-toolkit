"""Command line: clean a BOM / stock CSV and report duplicate part numbers.

    python -m mpn_normalizer bom.csv                 # auto-detect MPN column
    python -m mpn_normalizer bom.csv -c "Part Number" -o clean.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

from .core import base, normalize_key, packaging_of

MPN_HEADERS = {
    "mpn", "mfr part", "mfr part number", "manufacturer part number",
    "part number", "part no", "partno", "part #", "pn", "型号", "料号",
}
QTY_HEADERS = {"qty", "quantity", "qnty", "数量", "pcs"}


def _find(headers: list[str], wanted: set[str]) -> int | None:
    for i, h in enumerate(headers):
        if h.strip().lower() in wanted:
            return i
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mpn_normalizer", description=__doc__)
    ap.add_argument("csv_file", type=Path)
    ap.add_argument("-c", "--column", help="MPN column name or 1-based index")
    ap.add_argument("-o", "--out", type=Path, help="write an enriched CSV here")
    ap.add_argument("-q", "--quiet", action="store_true", help="summary only")
    args = ap.parse_args(argv)

    with args.csv_file.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        print("empty file", file=sys.stderr)
        return 2

    header, body = rows[0], rows[1:]
    idx: int | None = None
    if args.column:
        if args.column.isdigit():
            idx = int(args.column) - 1
        else:
            for i, h in enumerate(header):
                if h.strip().lower() == args.column.strip().lower():
                    idx = i
                    break
    else:
        idx = _find(header, MPN_HEADERS)
    if idx is None or idx >= len(header):
        print("cannot locate the MPN column; pass --column", file=sys.stderr)
        return 2

    groups: dict[str, list[str]] = defaultdict(list)
    for r in body:
        if idx < len(r):
            raw = r[idx].strip()
            if raw:
                groups[normalize_key(raw)].append(raw)

    dupes = {k: v for k, v in groups.items() if len({x for x in v}) > 1}
    total = sum(len(v) for v in groups.values())
    covered = sum(len({x for x in v}) for v in dupes.values())

    print(f"rows            {total}")
    print(f"unique parts    {len(groups)}")
    print(f"duplicates      {len(dupes)} part numbers, spread over {covered} lines")
    if dupes and not args.quiet:
        print("\ntop duplicates:")
        for k, v in sorted(dupes.items(), key=lambda kv: -len(kv[1]))[:15]:
            print(f"  {k:<22} x{len(v)}  {sorted(set(v))[:3]}")
        print("\nhint: order them together and you buy one reel, not five.")

    if args.out:
        with args.out.open("w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(header + ["mpn_base", "packaging"])
            for r in body:
                raw = r[idx].strip() if idx < len(r) else ""
                w.writerow(r + [base(raw), "; ".join(packaging_of(raw))])
        print(f"\nwritten {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
