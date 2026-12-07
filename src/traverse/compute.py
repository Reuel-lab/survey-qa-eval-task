"""Closed-loop traverse reduction and adjustment.

All angles are angles to the right: measured clockwise at each station from
the back station to the forward station. Azimuths are clockwise from grid north.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


def dms_to_deg(d: float, m: float, s: float) -> float:
    sign = -1 if d < 0 else 1
    return sign * (abs(d) + m / 60 + s / 3600)


def deg_to_dms(x: float) -> str:
    sign = "-" if x < 0 else ""
    x = abs(x)
    d = int(x)
    m = int((x - d) * 60)
    s = (x - d - m / 60) * 3600
    if s >= 59.95:
        s = 0.0
        m += 1
    if m == 60:
        m = 0
        d += 1
    return f"{sign}{d}°{m:02d}′{s:04.1f}″"


def horizontal_distance(slope: np.ndarray, zenith_deg: np.ndarray) -> np.ndarray:
    return slope * np.sin(np.radians(zenith_deg))


@dataclass
class TraverseResult:
    angular_misclosure_sec: float
    angular_allowance_sec: float
    angular_pass: bool
    legs: pd.DataFrame
    linear_misclosure_m: float
    perimeter_m: float
    precision_ratio: float  # e.g. 12000 means 1:12,000
    linear_pass: bool
    adjusted: pd.DataFrame
    area_m2: float


def reduce_traverse(
    stations: list[str],
    angles_deg: np.ndarray,
    horizontal_m: np.ndarray,
    start_e: float,
    start_n: float,
    first_azimuth_deg: float,
    allowance_sec_per_sqrt_n: float,
    min_precision_ratio: float,
) -> TraverseResult:
    """Check and adjust a closed traverse that starts and ends at stations[0].

    `angles_deg[i]` is the angle to the right observed at stations[i];
    `horizontal_m[i]` is the horizontal length of the leg stations[i] -> stations[i+1].
    `first_azimuth_deg` is the fixed azimuth of the first leg.
    """
    n = len(stations)
    # For a closed loop, angles to the right sum to (n - 2) * 180 when they are
    # interior angles of a counter-clockwise loop, or (n + 2) * 180 when exterior.
    total = angles_deg.sum()
    expected = (n - 2) * 180 if abs(total - (n - 2) * 180) < abs(total - (n + 2) * 180) else (n + 2) * 180
    misclosure_sec = (total - expected) * 3600
    allowance = allowance_sec_per_sqrt_n * np.sqrt(n)
    balanced = angles_deg - (misclosure_sec / n) / 3600

    # Azimuths: the first leg is fixed; each later leg turns by the balanced
    # angle at its start station.
    az = np.empty(n)
    az[0] = first_azimuth_deg
    for i in range(1, n):
        az[i] = (az[i - 1] + 180 + balanced[i]) % 360

    dE = horizontal_m * np.sin(np.radians(az))
    dN = horizontal_m * np.cos(np.radians(az))
    err_e, err_n = dE.sum(), dN.sum()
    linear = float(np.hypot(err_e, err_n))
    perimeter = float(horizontal_m.sum())
    ratio = perimeter / linear if linear > 0 else np.inf

    # Bowditch (compass rule): spread the misclosure in proportion to leg length.
    corr_e = -err_e * horizontal_m / perimeter
    corr_n = -err_n * horizontal_m / perimeter
    e = np.empty(n)
    nn = np.empty(n)
    e[0], nn[0] = start_e, start_n
    for i in range(1, n):
        e[i] = e[i - 1] + dE[i - 1] + corr_e[i - 1]
        nn[i] = nn[i - 1] + dN[i - 1] + corr_n[i - 1]

    area = 0.5 * abs(np.dot(e, np.roll(nn, -1)) - np.dot(nn, np.roll(e, -1)))

    legs = pd.DataFrame(
        {
            "from": stations,
            "to": stations[1:] + stations[:1],
            "balanced_angle_at_from": [deg_to_dms(a) for a in balanced],
            "azimuth": [deg_to_dms(a) for a in az],
            "horizontal_m": horizontal_m.round(3),
            "dE_m": dE.round(3),
            "dN_m": dN.round(3),
        }
    )
    adjusted = pd.DataFrame({"station": stations, "easting_m": e.round(3), "northing_m": nn.round(3)})
    return TraverseResult(
        angular_misclosure_sec=float(misclosure_sec),
        angular_allowance_sec=float(allowance),
        angular_pass=bool(abs(misclosure_sec) <= allowance),
        legs=legs,
        linear_misclosure_m=linear,
        perimeter_m=perimeter,
        precision_ratio=float(ratio),
        linear_pass=bool(ratio >= min_precision_ratio),
        adjusted=adjusted,
        area_m2=float(area),
    )
