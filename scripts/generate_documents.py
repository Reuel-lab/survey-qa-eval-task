"""Generate the simulated field data for the evaluation task.

The true parcel corners are fixed below. The script turns them into the
observations a survey crew would record, with small random errors, the
uncorrected prism constant, slope distances, and one bad first measurement
on leg D-E that the site notes say to discard. Only the CSV files written
here go into the task; the true coordinates stay in this script so the
reference answer can be checked against them.

Usage:
    python scripts/generate_documents.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "task" / "documents"

STATIONS = ["A", "B", "C", "D", "E", "F"]
TRUE_E = np.array([5000.000, 4975.610, 5060.470, 5215.330, 5262.880, 5180.420])
TRUE_N = np.array([10000.000, 9860.340, 9735.920, 9760.150, 9905.630, 10035.210])

PRISM_CONSTANT_ERROR_M = 0.017  # instrument set to 0 mm; prisms are -17 mm
BAD_DE_OFFSET_M = 0.50  # first D-E shot taken to a misplaced prism
SEED = 42


def azimuth(e0, n0, e1, n1):
    return np.degrees(np.arctan2(e1 - e0, n1 - n0)) % 360


def to_dms(x):
    d = int(x)
    m = int((x - d) * 60)
    s = round((x - d - m / 60) * 3600)
    if s == 60:
        s, m = 0, m + 1
    if m == 60:
        m, d = 0, d + 1
    return d, m, s


def true_values():
    n = len(STATIONS)
    nxt = np.roll(np.arange(n), -1)
    prv = np.roll(np.arange(n), 1)
    az_fwd = azimuth(TRUE_E, TRUE_N, TRUE_E[nxt], TRUE_N[nxt])
    az_back = azimuth(TRUE_E, TRUE_N, TRUE_E[prv], TRUE_N[prv])
    angles = (az_fwd - az_back) % 360
    horizontal = np.hypot(TRUE_E[nxt] - TRUE_E, TRUE_N[nxt] - TRUE_N)
    return angles, horizontal, az_fwd


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    angles, horizontal, az = true_values()

    angle_err_sec = rng.normal(0, 4, size=len(STATIONS))
    observed = angles + angle_err_sec / 3600
    rows = []
    for st, a in zip(STATIONS, observed):
        d, m, s = to_dms(a)
        back = STATIONS[STATIONS.index(st) - 1]
        fwd = STATIONS[(STATIONS.index(st) + 1) % len(STATIONS)]
        rows.append({"station": st, "backsight": back, "foresight": fwd, "deg": d, "min": m, "sec": s})
    pd.DataFrame(rows).to_csv(DOCS / "03_field_book_angles.csv", index=False)

    zenith = 90 + rng.uniform(-1.6, 1.6, size=len(STATIONS))
    slope = horizontal / np.sin(np.radians(zenith))
    recorded = slope + PRISM_CONSTANT_ERROR_M + rng.normal(0, 0.004, size=len(STATIONS))
    rows = []
    for i, st in enumerate(STATIONS):
        fwd = STATIONS[(i + 1) % len(STATIONS)]
        zd, zm, zs = to_dms(zenith[i])
        if st == "D":
            rows.append({"leg": f"{st}-{fwd}", "day": 1, "slope_distance_m": round(recorded[i] + BAD_DE_OFFSET_M, 3),
                         "zenith_deg": zd, "zenith_min": zm, "zenith_sec": zs, "remarks": "Prism pole obstructed by fence; see site notes"})
            rows.append({"leg": f"{st}-{fwd}", "day": 2, "slope_distance_m": round(recorded[i], 3),
                         "zenith_deg": zd, "zenith_min": zm, "zenith_sec": zs, "remarks": "Re-measured"})
        else:
            rows.append({"leg": f"{st}-{fwd}", "day": 1, "slope_distance_m": round(recorded[i], 3),
                         "zenith_deg": zd, "zenith_min": zm, "zenith_sec": zs, "remarks": ""})
    pd.DataFrame(rows).to_csv(DOCS / "04_field_book_distances.csv", index=False)

    d, m, s = to_dms(az[0])
    pd.DataFrame(
        [{"station": "A", "easting_m": TRUE_E[0], "northing_m": TRUE_N[0],
          "fixed_azimuth_to": "B", "azimuth_deg": d, "azimuth_min": m, "azimuth_sec": s}]
    ).to_csv(DOCS / "05_control.csv", index=False)
    print("wrote field data to", DOCS)


if __name__ == "__main__":
    main()
