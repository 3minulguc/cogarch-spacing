"""Metrics shared by all models.

python -m cogarch.eval.metrics [--models actr soar clarion]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from cogarch.sim.schedules import ROOT

RESULTS = ROOT / "results"
TEST_ORDER = ["exam_day7", "retention_7d"]


def load_results(models: list[str] | None = None, results_dir: Path = RESULTS) -> pd.DataFrame:
    frames = []
    for d in sorted(p for p in results_dir.iterdir() if p.is_dir()):
        if models and d.name not in models:
            continue
        frames += [pd.read_csv(f) for f in d.glob("*_seed*.csv")]
    if not frames:
        raise FileNotFoundError(f"no result CSVs under {results_dir}")
    return pd.concat(frames, ignore_index=True)


def per_learner(df: pd.DataFrame) -> pd.DataFrame:
    """Accuracy, mean recall probability and mean correct latency for each simulated learner."""
    g = df.groupby(["model", "schedule", "test_label", "seed"])
    out = g["recalled"].mean().rename("accuracy").to_frame()
    out["p_recall"] = g["p_recall"].mean()
    out["latency_correct_s"] = df[df.recalled == 1].groupby(
        ["model", "schedule", "test_label", "seed"])["latency_s"].mean()
    return out.reset_index()


def summary(df: pd.DataFrame) -> pd.DataFrame:
    """Mean accuracy with 95% CI over learners, and mean correct latency."""
    pl = per_learner(df)
    g = pl.groupby(["model", "schedule", "test_label"])
    s = g.agg(accuracy=("accuracy", "mean"), sd=("accuracy", "std"), n=("accuracy", "size"),
              p_recall=("p_recall", "mean"), latency_correct_s=("latency_correct_s", "mean")).reset_index()
    s["ci95"] = 1.96 * s["sd"] / np.sqrt(s["n"])
    return s.drop(columns="sd")


def spacing_effect(df: pd.DataFrame) -> pd.DataFrame:
    """spaced minus massed accuracy for every model and test."""
    s = summary(df).pivot_table(index=["model", "test_label"], columns="schedule", values="accuracy")
    s["spacing_effect"] = s.get("spaced") - s.get("massed")
    return s.reset_index()


def forgetting(df: pd.DataFrame) -> pd.DataFrame:
    """Exam accuracy minus 7-day retention accuracy for every model and schedule."""
    s = summary(df).pivot_table(index=["model", "schedule"], columns="test_label", values="accuracy")
    s["forgetting"] = s["exam_day7"] - s["retention_7d"]
    return s.reset_index()


def criteria(df: pd.DataFrame) -> pd.DataFrame:
    """The three success criteria fixed in advance, evaluated per model.

    C1: spaced > massed 7 days after the last study.
    C2: the spacing effect is larger after 7 days than at the exam.
    C3: correct latency rises as memory weakens (7-day latency > exam latency, pooled).
    """
    se = spacing_effect(df).pivot_table(index="model", columns="test_label", values="spacing_effect")
    s = summary(df)
    lat = s.pivot_table(index="model", columns="test_label", values="latency_correct_s")
    out = pd.DataFrame(index=se.index)
    out["C1_spaced_beats_massed_7d"] = se["retention_7d"] > 0
    out["C2_effect_grows"] = se["retention_7d"] > se["exam_day7"]
    out["C3_latency_rises"] = lat["retention_7d"] > lat["exam_day7"]
    return out.reset_index()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="*")
    args = ap.parse_args(argv)
    df = load_results(args.models)
    pd.set_option("display.width", 140)
    print("== Summary ==\n", summary(df).round(3).to_string(index=False))
    print("\n== Spacing effect (spaced - massed) ==\n", spacing_effect(df).round(3).to_string(index=False))
    print("\n== Forgetting (exam - 7 days) ==\n", forgetting(df).round(3).to_string(index=False))
    print("\n== Success criteria ==\n", criteria(df).to_string(index=False))


if __name__ == "__main__":
    main()
