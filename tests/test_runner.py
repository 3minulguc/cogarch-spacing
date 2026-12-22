import pandas as pd
import pytest

from cogarch.sim.runner import load_model, run_one


def test_dummy_end_to_end(tmp_path):
    model, params = load_model("dummy")
    out = run_one(model, params, "massed", seed=0, out_dir=tmp_path, trace=True)
    df = pd.read_csv(out)
    assert len(df) == 200  # 40 items x 5 tests
    assert set(df.test_label) == {"exam_day7", "retention_7d", "retention_14d", "retention_21d",
                                   "retention_28d"}
    assert set(df["rule"]) == {"R1"}
    assert (tmp_path / "massed_seed0_trace.jsonl").exists()


def test_same_seed_same_result(tmp_path):
    model, params = load_model("dummy")
    a = pd.read_csv(run_one(model, params, "spaced", 3, tmp_path / "a"))
    b = pd.read_csv(run_one(model, params, "spaced", 3, tmp_path / "b"))
    pd.testing.assert_frame_equal(a, b)


@pytest.mark.parametrize("bad", [-0.1, 1.2, float("nan")])
def test_runner_rejects_invalid_probability(tmp_path, monkeypatch, bad):
    model, params = load_model("dummy")
    monkeypatch.setattr(model, "_strength", lambda item, t: bad)
    with pytest.raises(ValueError, match="p_recall"):
        run_one(model, params, "massed", 0, tmp_path)


def test_dummy_shows_no_spacing_effect(tmp_path):
    """The dummy only knows repetition count and time since last study, both equal
    across conditions, so any difference would come from the schedules themselves."""
    model, params = load_model("dummy")
    p = [pd.read_csv(run_one(model, params, s, 0, tmp_path))
         .groupby(["test_label", "item_id"])["p_recall"].first() for s in ("massed", "spaced")]
    pd.testing.assert_series_equal(*p)
