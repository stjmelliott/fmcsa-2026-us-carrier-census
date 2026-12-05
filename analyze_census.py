#!/usr/bin/env python3
"""Zero-dependency analyzer and integrity validator for the 2026 U.S. FMCSA Carrier Census dataset.

Data provenance:
  U.S. Department of Transportation / FMCSA Motor Carrier Census Open Data (Dataset ID: az4n-8mr2)
  Snapshot compiled: 2026-12-05T05:20:20Z
  Curated and published by Strong Tower Consulting, LLC (Forest City, Iowa, Est. 2008)
  Interactive 50-State Explorer: https://strongtoweronline.com/calculators/us-fmcsa-state-carrier-census-explorer
  Open Freight Datasets Hub:     https://strongtoweronline.com/datasets

License: CC-BY-4.0 (underlying USDOT FMCSA federal open data is Public Domain under 17 U.S.C. § 105).
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path
from typing import Any

DEFAULT_DIR = Path(__file__).resolve().parent
CSV_FILENAME = "fmcsa-active-carriers-by-state-aggregate.csv"
JSON_FILENAME = "fmcsa-active-carriers-by-state-aggregate.json"


def load_census_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_census_csv(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            rows.append(
                {
                    "state_code": row["state_code"].strip(),
                    "state_name": row["state_name"].strip(),
                    "active_usdot_entities": int(row["active_usdot_entities"]),
                    "active_interstate_carriers": int(row["active_interstate_carriers"]),
                    "active_hazmat_entities": int(row["active_hazmat_entities"]),
                    "interstate_share_pct": float(row["interstate_share_pct"]),
                    "snapshot_date_utc": row["snapshot_date_utc"].strip(),
                    "source_dataset": row["source_dataset"].strip(),
                }
            )
    return rows


def verify_dataset_integrity(csv_rows: list[dict[str, Any]], payload: dict[str, Any]) -> list[str]:
    """Cross-validate CSV rows against JSON metadata, summary totals, and safety ratings."""
    errors: list[str] = []
    json_states = payload.get("states", [])
    totals = payload.get("summary_totals", {})
    ratings = payload.get("safety_rating_distribution_interstate", [])

    if len(csv_rows) != 51:
        errors.append(f"Expected 51 CSV rows (50 states + DC), found {len(csv_rows)}")
    if len(json_states) != 51:
        errors.append(f"Expected 51 JSON state records, found {len(json_states)}")
    if payload.get("state_count") != len(json_states):
        errors.append(f"state_count mismatch: {payload.get('state_count')} vs {len(json_states)}")

    csv_usdot = sum(r["active_usdot_entities"] for r in csv_rows)
    csv_interstate = sum(r["active_interstate_carriers"] for r in csv_rows)
    csv_hazmat = sum(r["active_hazmat_entities"] for r in csv_rows)

    if csv_usdot != totals.get("us_50_states_dc_active_usdot_entities"):
        errors.append(
            f"USDOT total mismatch: CSV={csv_usdot} vs JSON summary={totals.get('us_50_states_dc_active_usdot_entities')}"
        )
    if csv_interstate != totals.get("us_50_states_dc_active_interstate_carriers"):
        errors.append(
            f"Interstate total mismatch: CSV={csv_interstate} vs JSON summary={totals.get('us_50_states_dc_active_interstate_carriers')}"
        )
    if csv_hazmat != totals.get("us_50_states_dc_active_hazmat_entities"):
        errors.append(
            f"Hazmat total mismatch: CSV={csv_hazmat} vs JSON summary={totals.get('us_50_states_dc_active_hazmat_entities')}"
        )

    csv_by_code = {r["state_code"]: r for r in csv_rows}
    json_by_code = {s["state_code"]: s for s in json_states}
    if set(csv_by_code) != set(json_by_code):
        errors.append("State code set differs between CSV and JSON")
    else:
        for code, crow in csv_by_code.items():
            jrow = json_by_code[code]
            for field in (
                "state_name",
                "active_usdot_entities",
                "active_interstate_carriers",
                "active_hazmat_entities",
                "interstate_share_pct",
            ):
                if crow[field] != jrow[field]:
                    errors.append(f"{code}.{field} mismatch: CSV={crow[field]} vs JSON={jrow[field]}")
            calc_share = round(crow["active_interstate_carriers"] / crow["active_usdot_entities"] * 100.0, 2)
            if abs(calc_share - crow["interstate_share_pct"]) > 0.011:
                errors.append(
                    f"{code} interstate_share_pct drift: recorded={crow['interstate_share_pct']} vs calc={calc_share}"
                )

    rating_sum = sum(int(r["active_us_interstate_carriers"]) for r in ratings)
    if rating_sum != totals.get("all_us_active_interstate_carriers_incl_territories"):
        errors.append(
            f"Safety rating sum mismatch: sum={rating_sum} vs all_us={totals.get('all_us_active_interstate_carriers_incl_territories')}"
        )

    return errors


def enrich_states(states: list[dict[str, Any]], total_interstate: int, total_usdot: int) -> list[dict[str, Any]]:
    ranked = sorted(states, key=lambda s: s["active_interstate_carriers"], reverse=True)
    enriched: list[dict[str, Any]] = []
    for idx, s in enumerate(ranked, start=1):
        usdot = s["active_usdot_entities"]
        interstate = s["active_interstate_carriers"]
        hazmat = s["active_hazmat_entities"]
        enriched.append(
            {
                **s,
                "interstate_rank": idx,
                "us_interstate_share_pct": round(interstate / total_interstate * 100.0, 2),
                "us_usdot_share_pct": round(usdot / total_usdot * 100.0, 2),
                "hazmat_share_of_usdot_pct": round(hazmat / usdot * 100.0, 2),
                "intrastate_or_non_interstate_entities": usdot - interstate,
            }
        )
    return enriched


def compute_concentration(enriched: list[dict[str, Any]], total_interstate: int) -> dict[str, Any]:
    ordered = sorted(enriched, key=lambda s: s["active_interstate_carriers"], reverse=True)
    shares = [s["active_interstate_carriers"] / total_interstate for s in ordered]
    hhi = sum((p * 100.0) ** 2 for p in shares)
    interstate_counts = [s["active_interstate_carriers"] for s in ordered]
    interstate_pcts = [s["interstate_share_pct"] for s in ordered]
    return {
        "top_5_interstate_share_pct": round(sum(shares[:5]) * 100.0, 2),
        "top_10_interstate_share_pct": round(sum(shares[:10]) * 100.0, 2),
        "top_15_interstate_share_pct": round(sum(shares[:15]) * 100.0, 2),
        "hhi_interstate_0_to_10000": round(hhi, 1),
        "median_state_interstate_carriers": int(statistics.median(interstate_counts)),
        "mean_state_interstate_carriers": round(statistics.mean(interstate_counts), 1),
        "median_state_interstate_share_pct": round(statistics.median(interstate_pcts), 2),
    }


def sort_states(enriched: list[dict[str, Any]], sort_key: str, ascending: bool = False) -> list[dict[str, Any]]:
    key_map = {
        "interstate": lambda s: s["active_interstate_carriers"],
        "usdot": lambda s: s["active_usdot_entities"],
        "hazmat": lambda s: s["active_hazmat_entities"],
        "share": lambda s: s["interstate_share_pct"],
        "hazmat_rate": lambda s: s["hazmat_share_of_usdot_pct"],
    }
    return sorted(enriched, key=key_map[sort_key], reverse=not ascending)


def print_table(rows: list[dict[str, Any]], title: str) -> None:
    print(f"\n{title}")
    print("-" * 96)
    header = (
        f"{'Rank':>4}  {'ST':<2}  {'Jurisdiction':<20}  {'USDOT Entities':>14}  "
        f"{'Interstate':>11}  {'Hazmat':>9}  {'Interstate %':>12}  {'US Share %':>10}"
    )
    print(header)
    print("-" * 96)
    for r in rows:
        print(
            f"{r['interstate_rank']:>4}  {r['state_code']:<2}  {r['state_name']:<20}  "
            f"{r['active_usdot_entities']:>14,}  {r['active_interstate_carriers']:>11,}  "
            f"{r['active_hazmat_entities']:>9,}  {r['interstate_share_pct']:>11.2f}%  "
            f"{r['us_interstate_share_pct']:>9.2f}%"
        )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Analyze and verify the 2026 U.S. FMCSA 50-State + DC Motor Carrier Census "
            "open dataset (USDOT az4n-8mr2, curated by Strong Tower Consulting, LLC)."
        )
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DIR,
        help="Directory containing the FMCSA census CSV and JSON files (default: script directory).",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Number of jurisdictions to show in the ranked table (default: 10; use 51 for all).",
    )
    parser.add_argument(
        "--sort",
        choices=("interstate", "usdot", "hazmat", "share", "hazmat_rate"),
        default="interstate",
        help="Metric to rank jurisdictions by (default: interstate).",
    )
    parser.add_argument(
        "--asc",
        action="store_true",
        help="Sort ascending instead of descending.",
    )
    parser.add_argument(
        "--state",
        type=str,
        default="",
        help="Comma-separated 2-letter state codes to inspect or compare side by side (e.g. IA,CA,TX).",
    )
    parser.add_argument(
        "--safety",
        action="store_true",
        help="Include national FMCSA interstate safety rating distribution table.",
    )
    parser.add_argument(
        "--concentration",
        action="store_true",
        help="Include Top-5/10/15 geographic concentration and HHI metrics.",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run strict CSV-vs-JSON and total-sum integrity audit and exit with status 0/1.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit machine-readable JSON output.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    csv_path = args.data_dir / CSV_FILENAME
    json_path = args.data_dir / JSON_FILENAME

    csv_rows = load_census_csv(csv_path)
    payload = load_census_json(json_path)
    errors = verify_dataset_integrity(csv_rows, payload)

    if args.verify:
        result = {
            "status": "PASS" if not errors else "FAIL",
            "jurisdictions_checked": len(csv_rows),
            "compiled_at_utc": payload.get("compiled_at_utc"),
            "errors": errors,
        }
        if args.as_json:
            print(json.dumps(result, indent=2))
        else:
            if errors:
                print("INTEGRITY CHECK FAILED:")
                for err in errors:
                    print(f"  - {err}")
            else:
                totals = payload["summary_totals"]
                print(
                    f"INTEGRITY CHECK PASSED: 51 jurisdictions verified | "
                    f"USDOT={totals['us_50_states_dc_active_usdot_entities']:,} | "
                    f"Interstate={totals['us_50_states_dc_active_interstate_carriers']:,} | "
                    f"Hazmat={totals['us_50_states_dc_active_hazmat_entities']:,} | "
                    f"Safety Pool={totals['all_us_active_interstate_carriers_incl_territories']:,} | "
                    f"Snapshot={payload['compiled_at_utc']}"
                )
        return 0 if not errors else 1

    if errors:
        print("Dataset integrity error(s) detected:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    totals = payload["summary_totals"]
    total_usdot = totals["us_50_states_dc_active_usdot_entities"]
    total_interstate = totals["us_50_states_dc_active_interstate_carriers"]
    total_hazmat = totals["us_50_states_dc_active_hazmat_entities"]
    enriched = enrich_states(payload["states"], total_interstate, total_usdot)
    concentration = compute_concentration(enriched, total_interstate)

    selected_rows: list[dict[str, Any]]
    if args.state.strip():
        wanted = [c.strip().upper() for c in args.state.split(",") if c.strip()]
        lookup = {s["state_code"]: s for s in enriched}
        missing = [c for c in wanted if c not in lookup]
        if missing:
            print(f"Unknown state code(s): {', '.join(missing)}", file=sys.stderr)
            return 2
        selected_rows = [lookup[c] for c in wanted]
        table_title = f"Selected Jurisdictions ({', '.join(wanted)})"
    else:
        limit = max(1, min(args.top, len(enriched)))
        selected_rows = sort_states(enriched, args.sort, ascending=args.asc)[:limit]
        direction = "Bottom" if args.asc else "Top"
        table_title = f"{direction} {limit} Jurisdictions by '{args.sort}'"

    if args.as_json:
        output = {
            "dataset": payload["dataset"],
            "source": payload["source"],
            "compiled_at_utc": payload["compiled_at_utc"],
            "publisher": payload["publisher"],
            "summary_totals": totals,
            "national_ratios": {
                "interstate_share_of_usdot_pct": round(total_interstate / total_usdot * 100.0, 2),
                "hazmat_share_of_usdot_pct": round(total_hazmat / total_usdot * 100.0, 2),
            },
            "concentration": concentration,
            "safety_rating_distribution_interstate": payload["safety_rating_distribution_interstate"],
            "rows": selected_rows,
        }
        print(json.dumps(output, indent=2))
        return 0

    print("U.S. DOT FMCSA Active Motor Carrier Census (50 States + DC)")
    print(f"Source:   {payload['source']}")
    print(f"Snapshot: {payload['compiled_at_utc']} | Curated by Strong Tower Consulting, LLC (Forest City, IA)")
    print(f"Explorer: https://strongtoweronline.com/calculators/us-fmcsa-state-carrier-census-explorer")
    print("=" * 96)
    print(f"Active USDOT Entities (50 States + DC):      {total_usdot:>10,}")
    print(
        f"Active Interstate Carriers (50 States + DC): {total_interstate:>10,}  "
        f"({total_interstate / total_usdot * 100.0:.2f}% of active USDOT)"
    )
    print(
        f"Active Hazmat Entities (50 States + DC):     {total_hazmat:>10,}  "
        f"({total_hazmat / total_usdot * 100.0:.2f}% of active USDOT)"
    )
    print(
        f"All U.S. Active Interstate (incl. terr.):    "
        f"{totals['all_us_active_interstate_carriers_incl_territories']:>10,}"
    )

    print_table(selected_rows, table_title)

    show_extra = args.safety or args.concentration or (not args.state.strip() and args.sort == "interstate" and args.top == 10 and not args.asc)
    if args.concentration or show_extra:
        print("\nGeographic Concentration & Distribution")
        print("-" * 96)
        print(
            f"Top 5 States Share:  {concentration['top_5_interstate_share_pct']:.2f}% | "
            f"Top 10 States Share: {concentration['top_10_interstate_share_pct']:.2f}% | "
            f"Top 15 States Share: {concentration['top_15_interstate_share_pct']:.2f}%"
        )
        print(
            f"State HHI (0-10000): {concentration['hhi_interstate_0_to_10000']:.1f}  | "
            f"Median State Interstate: {concentration['median_state_interstate_carriers']:,} | "
            f"Median Interstate %: {concentration['median_state_interstate_share_pct']:.2f}%"
        )

    if args.safety or show_extra:
        print("\nNational FMCSA Safety Rating Distribution (Active U.S. Interstate Carriers incl. Territories)")
        print("-" * 96)
        print(f"{'Code':<8}  {'Safety Rating Label':<48}  {'Carriers':>12}  {'Share %':>9}")
        print("-" * 96)
        for item in payload["safety_rating_distribution_interstate"]:
            print(
                f"{item['safety_rating_code']:<8}  {item['safety_rating_label']:<48}  "
                f"{item['active_us_interstate_carriers']:>12,}  "
                f"{item['share_of_active_interstate_pct']:>8.2f}%"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
