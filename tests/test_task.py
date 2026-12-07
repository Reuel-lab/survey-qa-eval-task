import json

import numpy as np
import pytest

import build_reference as ref
import generate_documents as gen


def test_reference_matches_simulated_truth():
    r = ref.solve()
    adj = r.adjusted
    assert np.allclose(adj.easting_m, gen.TRUE_E, atol=0.005)
    assert np.allclose(adj.northing_m, gen.TRUE_N, atol=0.005)
    e, n = gen.TRUE_E, gen.TRUE_N
    true_area = 0.5 * abs(np.dot(e, np.roll(n, -1)) - np.dot(n, np.roll(e, -1)))
    assert r.area_m2 == pytest.approx(true_area, abs=1.0)


def test_correct_method_passes_and_traps_change_the_answer():
    correct = ref.solve()
    assert correct.angular_pass and correct.linear_pass
    assert not ref.solve("use_day1").linear_pass
    assert not ref.solve("average_DE").linear_pass
    # The superseded standard wrongly accepts the averaged distance.
    assert ref.solve("average_DE", ref.SUPERSEDED).linear_pass
    # Skipping corrections passes closure but moves the area beyond tolerance.
    for variant in ("no_prism_correction", "slope_as_horizontal"):
        assert abs(ref.solve(variant).area_m2 - correct.area_m2) > 5


def test_reference_file_is_current(tmp_path):
    ref.main()
    values = json.loads((ref.OUT / "reference_values.json").read_text())
    assert values["verdict"] == "ACCEPT"
    assert values["angular_misclosure_sec"] == pytest.approx(-10.0)


def test_rubric_totals_100_and_example_scores():
    import score_response

    result = score_response.score(ref.ROOT / "examples" / "illustrative_flawed_memo_graded.csv")
    assert result["max"] == 100
    assert result["score"] == 24
