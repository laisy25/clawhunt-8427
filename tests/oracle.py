# -*- coding: utf-8 -*-
"""Independent, standard-library oracle for TIDELINE.

It reads input/observations.csv directly and never imports or executes the
reference implementation.  It is intentionally small enough to audit.

Rules implemented
-----------------
1. For each (date, site, species), use max(AM count, PM count) ignoring blank
   cells.  If both periods are blank, the cell is missing.  AM and PM are never
   added together.
2. A day's total is the sum of all valid cells for the selected site and
   species.  The all-species view sums species after step 1.
3. A missing day is None (never zero).  A day with only zero-valued cells is
   a valid zero day.
4. The current window ends at as_of and covers `window` calendar days, clipped
   to the available data range.  The comparison window is the immediately
   preceding full window; if it starts before the data range, it is unavailable.
5. Peak ties go to the earliest date.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "input"


def load_data(input_dir: Path = INPUT):
    articles = json.loads((input_dir / "articles.json").read_text(encoding="utf-8"))
    species = json.loads((input_dir / "species.json").read_text(encoding="utf-8"))
    sites = json.loads((input_dir / "sites.json").read_text(encoding="utf-8"))
    tags = json.loads((input_dir / "tags.json").read_text(encoding="utf-8"))
    rows = []
    with (input_dir / "observations.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(
                {
                    "date": row["date"],
                    "site": row["site"],
                    "species": row["species"],
                    "period": row["period"],
                    "count": None if row["count"] == "" else int(row["count"]),
                }
            )
    dates = sorted({row["date"] for row in rows})
    cells = defaultdict(list)
    for row in rows:
        cells[(row["date"], row["site"], row["species"])].append(row["count"])
    maxima = {}
    for key, values in cells.items():
        valid = [value for value in values if value is not None]
        maxima[key] = max(valid) if valid else None
    return {
        "articles": articles,
        "species": species,
        "sites": sites,
        "tags": tags,
        "rows": rows,
        "dates": dates,
        "cells": maxima,
        "species_ids": [item["id"] for item in species],
        "site_ids": [item["id"] for item in sites],
    }


def daily(data, day: str, site: str = "all", species: str = "all"):
    selected_sites = data["site_ids"] if site == "all" else [site]
    selected_species = data["species_ids"] if species == "all" else [species]
    valid_sites = set()
    total = 0
    for site_id in selected_sites:
        for species_id in selected_species:
            value = data["cells"].get((day, site_id, species_id))
            if value is not None:
                valid_sites.add(site_id)
                total += value
    if not valid_sites:
        return {"date": day, "total": None, "valid_sites": 0, "status": "missing"}
    if len(valid_sites) == len(selected_sites):
        status = "complete"
    else:
        status = "partial"
    return {
        "date": day,
        "total": total,
        "valid_sites": len(valid_sites),
        "status": status,
    }


def current_dates(data, as_of: str, window: int):
    end = date.fromisoformat(as_of)
    start = max(date.fromisoformat(data["dates"][0]), end - timedelta(days=window - 1))
    return [(start + timedelta(days=i)).isoformat() for i in range((end - start).days + 1)]


def previous_dates(data, as_of: str, window: int):
    end = date.fromisoformat(as_of)
    start = end - timedelta(days=2 * window - 1)
    if start < date.fromisoformat(data["dates"][0]):
        return None
    return [(start + timedelta(days=i)).isoformat() for i in range(window)]


def window_stats(data, as_of: str, window: int, site: str = "all", species: str = "all"):
    dates = current_dates(data, as_of, window)
    rows = [daily(data, day, site, species) for day in dates]
    valid = [row for row in rows if row["total"] is not None]
    total = sum(row["total"] for row in valid) if valid else None
    peak = None
    for row in valid:
        if peak is None or row["total"] > peak["total"]:
            peak = {"date": row["date"], "total": row["total"]}
    peak = peak or None
    prev_dates = previous_dates(data, as_of, window)
    prev_total = None
    if prev_dates:
        prev_rows = [daily(data, day, site, species) for day in prev_dates]
        prev_valid = [row for row in prev_rows if row["total"] is not None]
        if prev_valid:
            prev_total = sum(row["total"] for row in prev_valid)
    delta = None
    if total is not None and prev_total not in (None, 0):
        delta = (total - prev_total) / prev_total
    return {
        "asOf": as_of,
        "window": window,
        "site": site,
        "species": species,
        "dates": dates,
        "rows": rows,
        "total": total,
        "validDays": len(valid),
        "peak": peak,
        "previousDates": prev_dates,
        "previousTotal": prev_total,
        "delta": delta,
    }


def matrix(data, as_of: str, window: int, site: str = "all", species: str = "all"):
    dates = current_dates(data, as_of, window)
    selected_sites = data["site_ids"] if site == "all" else [site]
    selected_species = data["species_ids"] if species == "all" else [species]
    rows = []
    for species_id in selected_species:
        values = []
        for day in dates:
            valid = []
            for site_id in selected_sites:
                value = data["cells"].get((day, site_id, species_id))
                if value is not None:
                    valid.append(value)
            values.append(sum(valid) if valid else None)
        rows.append({"species": species_id, "values": values})
    return {"dates": dates, "rows": rows}


def all_species_totals(data, as_of: str, window: int):
    out = []
    for row in matrix(data, as_of, window)["rows"]:
        values = [v for v in row["values"] if v is not None]
        out.append(
            {
                "species": row["species"],
                "total": sum(values) if values else None,
                "total_days": len(values),
                "valid_days": sum(1 for v in row["values"] if v is not None),
            }
        )
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--as-of", default="2026-10-24")
    parser.add_argument("--window", type=int, default=14)
    parser.add_argument("--site", default="all")
    parser.add_argument("--species", default="all")
    args = parser.parse_args()
    data = load_data()
    stats = window_stats(data, args.as_of, args.window, args.site, args.species)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if args.site == "all" and args.species == "all":
        print("\nAll-species totals for the window:")
        print(json.dumps(all_species_totals(data, args.as_of, args.window), ensure_ascii=False, indent=2))
        print("\nOverall daily rows:")
        print(json.dumps(stats["rows"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
