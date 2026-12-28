import numpy as np
import pandas as pd
import pytest

from cogarch.eval.metrics import effect_growth, spacing_effect, summary


def results(gain_by_test, seeds=range(10), n_items=100):
    """Learners differ a lot, but each one gains about the same from spacing."""
    rows = []
    for seed in seeds:
        for label, gain in gain_by_test.items():
            for schedule in ("massed", "spaced"):
                hits = 20 + 5 * seed + (gain + seed % 2 if schedule == "spaced" else 0)
                rows += [{"model": "m", "schedule": schedule, "seed": seed, "item_id": f"w{i}",
                          "test_label": label, "t": 0, "recalled": int(i < hits),
                          "latency_s": 1.0, "p_recall": 0.5} for i in range(n_items)]
    return pd.DataFrame(rows)


def test_spacing_effect_is_paired_by_seed():
    df = results({"exam_day7": 0, "retention_7d": 4})
    s = spacing_effect(df).set_index("test_label").loc["retention_7d"]
    diffs = np.array([0.04, 0.05] * 5)
    assert s.spacing_effect == pytest.approx(diffs.mean())
    assert s.ci95 == pytest.approx(1.96 * diffs.std(ddof=1) / np.sqrt(10))
    assert s.n == 10
    assert s.ci95 < summary(df).ci95.min() / 10  # learner differences cancel out


def test_unpaired_seeds_are_dropped():
    df = results({"exam_day7": 0, "retention_7d": 4})
    df = df[~((df.seed == 9) & (df.schedule == "spaced"))]
    assert set(spacing_effect(df).n) == {9}


def test_effect_growth():
    g = effect_growth(results({"exam_day7": 1, "retention_7d": 4})).iloc[0]
    assert g.growth == pytest.approx(0.03)
    assert g.ci95 == pytest.approx(0, abs=1e-9)
