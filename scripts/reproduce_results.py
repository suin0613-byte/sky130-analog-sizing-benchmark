#!/usr/bin/env python3
"""Regenerate the result table from the published evaluation ledgers."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METRICS = ("gain_db", "bw_unloaded_hz", "bw_loaded_hz", "swing_vpp", "power_mw")
GOALS = {
    "tsa": (60.0, 1e7, 5e5, 0.5, 1.5),
    "fda": (70.0, 1e7, 5e5, 0.5, 1.8),
}


def achievement(row, goals):
    try:
        values = tuple(float(row[k]) for k in METRICS)
    except ValueError:
        return None
    gain, unloaded, loaded, swing, power = values
    g, u, l, s, p = goals
    if not all(math.isfinite(x) for x in values) or power <= 0:
        return None
    return 10 ** ((gain - g) / 20), unloaded / u, loaded / l, swing / s, p / power


def summarize(path, goals, receipt):
    count = dc_count = passes = 0
    first_pass = best = None
    best_key = None
    with path.open(encoding="utf-8", newline="") as source:
        for sequence, row in enumerate(csv.DictReader(source), 1):
            index = int(row["evaluation"])
            if sequence != index:
                raise ValueError(f"{path.name}: expected evaluation {sequence}, got {index}")
            if row["dc_valid"] not in {"0", "1"} or row["full_feasible"] not in {"0", "1"}:
                raise ValueError(f"{path.name}: invalid DC or full-feasible label at {index}")
            dc = row["dc_valid"] == "1"
            passed = row["full_feasible"] == "1"
            count += 1
            dc_count += dc
            passes += passed
            ratios = achievement(row, goals)
            if passed:
                if not (dc and ratios and min(ratios) >= 1):
                    raise ValueError(f"{path.name}: inconsistent pass at {index}")
                if first_pass is None:
                    first_pass = index
            if dc and ratios is not None:
                gbw_ratio = ratios[0] * ratios[1]
                missed = sum(r < 1 for r in ratios)
                if passed or missed:
                    key = (not passed, missed, -gbw_ratio, index)
                    if best_key is None or key < best_key:
                        best_key = key
                        best = {
                            "evaluation": index,
                            "unloaded_gbw_hz": gbw_ratio * (10 ** (goals[0] / 20)) * goals[1],
                            "gbw_vs_target_pct": 100 * (gbw_ratio - 1),
                            "missed_specs": [name for name, r in zip(METRICS, ratios) if r < 1],
                            "metrics": {name: float(row[name]) for name in METRICS},
                        }
    facts = dict(evaluations=count, dc_valid=dc_count, full_feasible=passes, first_full_feasible=first_pass)
    for field, value in facts.items():
        if receipt[field] != value:
            raise ValueError(f"{path.name}: {field} differs from the completion summary")
    if best is None:
        raise ValueError(f"{path.name}: no recorded candidate available for ranking")
    return {**receipt, "selected": best}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit structured JSON")
    args = parser.parse_args()
    data = ROOT / "data"
    ledger = json.loads((data / "runs.json").read_text(encoding="utf-8"))
    results = {
        label: summarize(data / f"{label}.csv", GOALS[label.split("_")[0]], receipt)
        for label, receipt in ledger.items()
    }
    if args.json:
        print(json.dumps(results, indent=2))
        return
    print("| Run | Candidates | DC valid | Fully feasible | ngspice starts | Design | Unloaded GBW (GHz) | vs target |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for name, row in results.items():
        s = row["selected"]
        print(f"| {name} | {row['evaluations']:,} | {row['dc_valid']:,} | {row['full_feasible']:,} | "
              f"{row['ngspice_starts']:,} | #{s['evaluation']} | {s['unloaded_gbw_hz']/1e9:.3f} | "
              f"{s['gbw_vs_target_pct']:+.2f}% |")


if __name__ == "__main__":
    main()
