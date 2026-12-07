import numpy as np
import pytest

from traverse.compute import deg_to_dms, dms_to_deg, reduce_traverse


def test_dms_round_trip():
    assert dms_to_deg(110, 56, 57) == pytest.approx(110.949166, abs=1e-6)
    assert deg_to_dms(dms_to_deg(18, 6, 7)) == "18°06′07.0″"


def test_perfect_square_closes_exactly():
    # Counter-clockwise 100 m square: interior angles of 90°, first leg due south.
    result = reduce_traverse(["A", "B", "C", "D"], np.full(4, 90.0), np.full(4, 100.0),
                             0.0, 0.0, 180.0, 15.0, 5000)
    assert result.angular_misclosure_sec == pytest.approx(0, abs=1e-6)
    assert result.linear_misclosure_m == pytest.approx(0, abs=1e-9)
    assert result.area_m2 == pytest.approx(10_000)


def test_bowditch_closes_the_loop():
    angles = np.array([90.0, 90.0, 90.0, 90.0]) + np.array([4, -3, 5, 1]) / 3600
    lengths = np.array([100.02, 99.97, 100.01, 99.99])
    r = reduce_traverse(["A", "B", "C", "D"], angles, lengths, 0, 0, 180.0, 15.0, 5000)
    assert r.angular_misclosure_sec == pytest.approx(7, abs=1e-6)
    assert r.angular_pass  # allowance 15 x sqrt(4) = 30″
    # Adjusted coordinates make a closed figure near the 100 m square.
    assert r.area_m2 == pytest.approx(10_000, rel=1e-3)
