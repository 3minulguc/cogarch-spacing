import pandas as pd

from cogarch.sim.runner import load_model, run_one


def test_dummy_end_to_end(tmp_path):
    model, params = load_model("dummy")
    out = run_one(model, params, "massed", seed=0, out_dir=tmp_path, trace=True)
    df = pd.read_csv(out)
    assert len(df) == 80  # 40 items x 2 tests
    assert set(df.test_label) == {"exam_day7", "retention_day14"}
    assert (tmp_path / "massed_seed0_trace.jsonl").exists()


def test_same_seed_same_result(tmp_path):
    model, params = load_model("dummy")
    a = pd.read_csv(run_one(model, params, "spaced", 3, tmp_path / "a"))
    b = pd.read_csv(run_one(model, params, "spaced", 3, tmp_path / "b"))
    pd.testing.assert_frame_equal(a, b)
