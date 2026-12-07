"""Compute the reference answer for the task from the task documents alone.

Also computes the answers a solver would reach by falling into each trap, to
show that the rubric separates correct and incorrect work.

Usage:
    python scripts/build_reference.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from traverse.compute import deg_to_dms, dms_to_deg, horizontal_distance, reduce_traverse  # noqa: E402

DOCS = ROOT / "task" / "documents"
OUT = ROOT / "reference"

# From 02_survey_standard_2025.md (current) and 08_survey_standard_2019.md (superseded).
CURRENT = {"angular_sec_per_sqrt_n": 15.0, "min_ratio": 5000}
SUPERSEDED = {"angular_sec_per_sqrt_n": 20.0, "min_ratio": 3000}
PRISM_CORRECTION_M = -0.017  # from 06_instrument_calibration.md


def load(variant: str = "correct"):
    angles = pd.read_csv(DOCS / "03_field_book_angles.csv")
    dist = pd.read_csv(DOCS / "04_field_book_distances.csv")
    control = pd.read_csv(DOCS / "05_control.csv").iloc[0]

    stations = angles["station"].tolist()
    ang = np.array([dms_to_deg(r.deg, r["min"], r.sec) for _, r in angles.iterrows()])

    if variant in ("use_day1", "average_DE"):
        if variant == "use_day1":
            dist = dist[~((dist.leg == "D-E") & (dist.day == 2))]
        else:
            dist = dist.groupby("leg", sort=False, as_index=False).agg(
                {"slope_distance_m": "mean", "zenith_deg": "first", "zenith_min": "first", "zenith_sec": "first"})
    else:
        dist = dist[~((dist.leg == "D-E") & (dist.day == 1))]
    dist = dist.set_index("leg").loc[[f"{a}-{b}" for a, b in zip(stations, stations[1:] + stations[:1])]]

    slope = dist["slope_distance_m"].to_numpy(dtype=float)
    if variant != "no_prism_correction":
        slope = slope + PRISM_CORRECTION_M
    zen = np.array([dms_to_deg(r.zenith_deg, r.zenith_min, r.zenith_sec) for _, r in dist.iterrows()])
    horiz = slope if variant == "slope_as_horizontal" else horizontal_distance(slope, zen)

    az0 = dms_to_deg(control.azimuth_deg, control.azimuth_min, control.azimuth_sec)
    return stations, ang, horiz, float(control.easting_m), float(control.northing_m), az0


def solve(variant: str = "correct", standard=CURRENT):
    stations, ang, horiz, e0, n0, az0 = load(variant)
    return reduce_traverse(stations, ang, horiz, e0, n0, az0,
                           standard["angular_sec_per_sqrt_n"], standard["min_ratio"])


def main() -> None:
    OUT.mkdir(exist_ok=True)
    r = solve()
    values = {
        "angular_misclosure_sec": round(r.angular_misclosure_sec, 1),
        "angular_allowance_sec": round(r.angular_allowance_sec, 1),
        "angular_pass": r.angular_pass,
        "perimeter_m": round(r.perimeter_m, 3),
        "linear_misclosure_m": round(r.linear_misclosure_m, 4),
        "precision_ratio": int(round(r.precision_ratio, -2)),
        "linear_pass": r.linear_pass,
        "verdict": "ACCEPT" if (r.angular_pass and r.linear_pass) else "RE-SURVEY",
        "area_m2": round(r.area_m2, 1),
        "area_ha": round(r.area_m2 / 10_000, 4),
        "adjusted_coordinates": r.adjusted.to_dict("records"),
    }
    (OUT / "reference_values.json").write_text(json.dumps(values, indent=2))

    traps = []
    for name, variant, std in [
        ("Correct method", "correct", CURRENT),
        ("Uses the discarded day-1 D-E distance", "use_day1", CURRENT),
        ("Averages the two D-E distances", "average_DE", CURRENT),
        ("Averages D-E and applies the superseded 2019 standard", "average_DE", SUPERSEDED),
        ("Skips the prism constant correction", "no_prism_correction", CURRENT),
        ("Treats slope distances as horizontal", "slope_as_horizontal", CURRENT),
    ]:
        t = solve(variant, std)
        traps.append({
            "approach": name,
            "linear_misclosure_m": round(t.linear_misclosure_m, 3),
            "precision": f"1:{int(round(t.precision_ratio, -2)):,}",
            "verdict": "ACCEPT" if (t.angular_pass and t.linear_pass) else "RE-SURVEY",
            "area_m2": round(t.area_m2, 1),
            "area_error_m2": round(t.area_m2 - r.area_m2, 1),
        })
    trap_table = pd.DataFrame(traps)
    trap_table.to_csv(OUT / "trap_outcomes.csv", index=False)

    md = [
        "# Reference answer",
        "",
        "Computed by `scripts/build_reference.py` from the task documents only.",
        "",
        "## Data handling",
        "",
        "- Discarded the day-1 D–E distance (153.568 m), as the site notes instruct, and used the day-2 re-measurement (153.068 m).",
        "- Subtracted 0.017 m from every slope distance for the prism constant, per the calibration note.",
        "- Reduced slope distances to horizontal with H = S × sin(Z).",
        "- Applied the current 2025 standard; the 2019 standard is superseded.",
        "",
        "## Angular closure",
        "",
        f"- Sum of the six interior angles minus 720°: **{values['angular_misclosure_sec']:+.1f}″**",
        f"- Allowance, 15″ × √6: **{values['angular_allowance_sec']:.1f}″** — {'within' if r.angular_pass else 'outside'} the allowance",
        f"- Correction of {-values['angular_misclosure_sec'] / 6:+.1f}″ applied to each angle",
        "",
        "## Linear closure",
        "",
        f"- Perimeter: **{values['perimeter_m']:.3f} m**",
        f"- Linear misclosure: **{values['linear_misclosure_m']:.3f} m**",
        f"- Precision: **1:{values['precision_ratio']:,}**, against a minimum of 1:5,000",
        "",
        f"## Verdict: **{values['verdict']}**",
        "",
        "## Legs",
        "",
        r.legs.to_markdown(index=False),
        "",
        "## Bowditch-adjusted coordinates",
        "",
        r.adjusted.to_markdown(index=False),
        "",
        f"## Parcel area: **{values['area_m2']:,.1f} m² ({values['area_ha']:.4f} ha)**",
        "",
        "## Outcomes of each trap",
        "",
        trap_table.to_markdown(index=False),
    ]
    (OUT / "reference_answer.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
