#!/usr/bin/env python3
"""Filter federal contracts over $1M expiring in 2027 into a capture list.

Examples:
    python capture_filter.py --naics 5415 --agency "veterans affairs" --summary
    python capture_filter.py --state VA MD DC --min-value 10000000 --small --out dmv_small_10m.csv
    python capture_filter.py --incumbent leidos booz --by-date
    python capture_filter.py --set-aside "8(a)" --ends-before 2027-07-01 --summary

Every filter is optional and they combine with AND; a filter that takes several values matches any of them.
Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).with_name("data") / "us_federal_contracts_over_1m_expiring_2027.csv"


def load(path: Path = DATA) -> list[dict[str, str]]:
    """Every row as text. Values stay strings so award IDs and NAICS codes keep their leading zeros."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def value(row: dict[str, str]) -> int:
    return int(row["potential_value_usd"] or 0)


def has_any(text: str, needles: list[str] | None) -> bool:
    return not needles or any(n.lower() in text.lower() for n in needles)


def keep(row: dict[str, str], a: argparse.Namespace) -> bool:
    if a.naics and not any(row["naics_code"].startswith(code) for code in a.naics):
        return False
    if not has_any(row["agency"] + " " + row["sub_agency"], a.agency):
        return False
    if not has_any(row["incumbent_contractor"], a.incumbent):
        return False
    if a.uei and row["incumbent_uei"].upper() not in {u.upper() for u in a.uei}:
        return False
    if a.state and row["place_of_performance_state"].upper() not in {s.upper() for s in a.state}:
        return False
    if not has_any(row["set_aside"], a.set_aside):
        return False
    if a.small and row["business_size"] != "SMALL BUSINESS":
        return False
    if a.large and row["business_size"] != "OTHER THAN SMALL BUSINESS":
        return False
    if a.min_value is not None and value(row) < a.min_value:
        return False
    if a.max_value is not None and value(row) > a.max_value:
        return False
    if a.ends_after and row["expiration_date"] < a.ends_after:
        return False
    if a.ends_before and row["expiration_date"] >= a.ends_before:
        return False
    if a.keyword and not has_any(row["scope"], a.keyword):
        return False
    return True


def money(n: float) -> str:
    return f"${n / 1e9:,.2f}B" if n >= 1e9 else f"${n / 1e6:,.1f}M"


def summary(rows: list[dict[str, str]], top: int) -> None:
    total = sum(value(r) for r in rows)
    print(f"{len(rows):,} contracts, {money(total)} potential value, "
          f"{len({r['incumbent_uei'] or r['incumbent_contractor'] for r in rows}):,} incumbents")
    for label, key in (("Agencies", "agency"), ("NAICS codes", "naics_code"), ("Incumbents", "incumbent_contractor"),
                       ("States", "place_of_performance_state"), ("End month", "expiration_date")):
        count: Counter[str] = Counter()
        worth: dict[str, int] = defaultdict(int)
        for r in rows:
            k = r[key][:7] if key == "expiration_date" else r[key]
            if key == "naics_code":
                k = f"{r['naics_code']} {r['naics_description']}"[:70]
            count[k] += 1
            worth[k] += value(r)
        print(f"\n{label}")
        order = sorted(count) if key == "expiration_date" else [k for k, _ in count.most_common(top)]
        for k in order:
            print(f"  {count[k]:>6,}  {money(worth[k]):>10}  {k or '(none)'}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", type=Path, default=DATA, help="CSV to read (default: the bundled sample)")
    p.add_argument("--naics", nargs="+", help="NAICS code prefixes, such as 5415 or 541512")
    p.add_argument("--agency", nargs="+", help="words in the agency or sub agency name")
    p.add_argument("--incumbent", nargs="+", help="words in the incumbent contractor name")
    p.add_argument("--uei", nargs="+", help="exact incumbent UEIs")
    p.add_argument("--state", nargs="+", help="place of performance state codes, such as VA MD DC")
    p.add_argument("--set-aside", nargs="+", help="words in the set aside, such as 8(a), SDVOSB, HUBZone, women")
    p.add_argument("--keyword", nargs="+", help="words in the award description")
    size = p.add_mutually_exclusive_group()
    size.add_argument("--small", action="store_true", help="small business incumbents only")
    size.add_argument("--large", action="store_true", help="other than small business incumbents only")
    p.add_argument("--min-value", type=int, help="lowest potential value in dollars")
    p.add_argument("--max-value", type=int, help="highest potential value in dollars")
    p.add_argument("--ends-after", help="first end date to keep, YYYY-MM-DD")
    p.add_argument("--ends-before", help="end dates before this day only, YYYY-MM-DD")
    p.add_argument("--by-date", action="store_true", help="sort by end date (default: potential value, largest first)")
    p.add_argument("--summary", action="store_true", help="print counts and value by agency, NAICS, incumbent, state, month")
    p.add_argument("--top", type=int, default=10, help="rows per summary table (default 10)")
    p.add_argument("--out", type=Path, help="write the matching rows to this CSV")
    a = p.parse_args(argv)
    if a.set_aside:
        aliases = {"sdvosb": ["service disabled", "sdvosb"], "8(a)": ["8(a)", "8a "], "8a": ["8(a)", "8a "],
                   "wosb": ["women owned"], "hubzone": ["hubzone"]}
        a.set_aside = [n for s in a.set_aside for n in aliases.get(s.lower(), [s])]

    rows = [r for r in load(a.data) if keep(r, a)]
    rows.sort(key=(lambda r: (r["expiration_date"], -value(r))) if a.by_date else (lambda r: -value(r)))
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["award_id"])
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {len(rows):,} rows to {a.out}", file=sys.stderr)
    if a.summary or not a.out:
        if a.summary:
            summary(rows, a.top)
        else:
            for r in rows[: a.top]:
                print(f"{r['expiration_date']}  {money(value(r)):>10}  {r['incumbent_contractor'][:40]:<40}  "
                      f"{r['agency'][:32]:<32}  {r['naics_code']}  {r['usaspending_url']}")
            print(f"{len(rows):,} matching contracts", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
