"""Metrics shared by all models.

python -m cogarch.eval.metrics [--models actr soar clarion] [--rule R1]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from cogarch.core import RULES
from cogarch.sim.schedules import ROOT

RESULTS = ROOT / "results"
TEST_ORDER = ["exam_day7", "retention_7d", "retention_14d", "retention_21d",
              "retention_28d"]


def load_results(models: list[str] | None = None, results_dir: Path = RESULTS,
                 rule: str | None = "R1") -> pd.DataFrame:
    """Results of one learning rule; rule=None loads all rules (see the "rule" column)."""
    frames = []
    for d in sorted(p for p in results_dir.iterdir() if p.is_dir()):
        if models and d.name not in models:
            continue
        sub = d / rule if rule and (d / rule).is_dir() else d
        frames += [pd.read_csv(f) for f in sub.rglob("*_seed*.csv")]
    if not frames:
        raise FileNotFoundError(f"no result CSVs under {results_dir}")
    df = pd.concat(frames, ignore_index=True)
    if "rule" not in df or df["rule"].isna().any():
        raise ValueError("results without a rule column: rerun the model with the current runner")
    return df if rule is None else df[df["rule"] == rule].reset_index(drop=True)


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


def paired_differences(df: pd.DataFrame) -> pd.DataFrame:
    """spaced minus massed accuracy of each simulated learner.

    A seed is the same learner in both schedules, so the schedules are compared within
    learners. Seeds that ran in only one schedule are dropped.
    """
    wide = per_learner(df).pivot_table(
        index=["model", "test_label", "seed"], columns="schedule", values="accuracy")
    wide = wide.reindex(columns=["massed", "spaced"]).dropna()
    wide["difference"] = wide["spaced"] - wide["massed"]
    return wide.reset_index()


def spacing_effect(df: pd.DataFrame) -> pd.DataFrame:
    """Mean paired spacing effect with its 95% CI for every model and test.

    The CIs in summary() describe each schedule on its own and include the differences
    between learners; use this one to judge the difference between schedules.
    """
    g = paired_differences(df).groupby(["model", "test_label"])
    s = g[["massed", "spaced"]].mean()
    s["spacing_effect"] = g["difference"].mean()
    s["ci95"] = 1.96 * g["difference"].std() / np.sqrt(g.size())
    s["n"] = g.size()
    return s.reset_index()


def effect_growth(df: pd.DataFrame) -> pd.DataFrame:
    """How much the spacing effect grows from the exam to 7 days, paired by learner (C2)."""
    d = paired_differences(df).pivot(index=["model", "seed"], columns="test_label", values="difference")
    growth = (d["retention_7d"] - d["exam_day7"]).dropna()
    g = growth.groupby("model")
    return pd.DataFrame({"growth": g.mean(), "ci95": 1.96 * g.std() / np.sqrt(g.size()),
                         "n": g.size()}).reset_index()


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
    ap.add_argument("--rule", default="R1", choices=sorted(RULES))
    args = ap.parse_args(argv)
    df = load_results(args.models, rule=args.rule)
    pd.set_option("display.width", 140)
    print("== Summary ==\n", summary(df).round(3).to_string(index=False))
    print("\n== Spacing effect (spaced - massed, paired by seed, 95% CI) ==\n", spacing_effect(df).round(3).to_string(index=False))
    print("\n== Growth of the effect from exam to 7 days (paired by seed, 95% CI) ==\n",
          effect_growth(df).round(3).to_string(index=False))
    print("\n== Forgetting (exam - 7 days) ==\n", forgetting(df).round(3).to_string(index=False))
    print("\n== Success criteria ==\n", criteria(df).to_string(index=False))


if __name__ == "__main__":
    main()
