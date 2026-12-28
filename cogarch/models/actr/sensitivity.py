"""How much do the ACT-R conclusions depend on single parameters?

python -m cogarch.models.actr.sensitivity [--seeds 0-29]

Changes one parameter at a time under rule R1 and prints a Markdown table of the spacing
effect (spaced - massed accuracy, paired 95% CI). Analysis script only; the model does not use it.
"""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from cogarch.eval.metrics import load_results, per_learner
from cogarch.sim.runner import load_model, parse_seeds, run_one

VARIANTS = [
    ("baseline (params.yaml)", {}),
    ("no activation-dependent decay (c = 0)", {"decay_scale": 0.0}),
    ("successful tests also teach", {"test_is_practice": True}),
    ("h = 0.01", {"between_session_scale": 0.01}),
    ("h = 0.1", {"between_session_scale": 0.1}),
    ("h = 0.3", {"between_session_scale": 0.3}),
    ("h = 1 (no slowdown between sessions)", {"between_session_scale": 1.0}),
    ("tau = -0.9", {"threshold": -0.9}),
    ("tau = -0.4", {"threshold": -0.4}),
    ("no difficulty effect", {"difficulty_weight": 0.0}),
    ("no learner noise", {"learner_threshold_sd": 0.0, "learner_decay_sd": 0.0}),
]


def accuracies(overrides: dict, seeds: list[int]):
    """Per-learner accuracy, one column per (test, schedule)."""
    model, params = load_model("actr")
    with tempfile.TemporaryDirectory() as tmp:
        for schedule in ("massed", "spaced"):
            for seed in seeds:
                run_one(model, {**params, **overrides}, schedule, seed, Path(tmp) / "actr")
        df = load_results(results_dir=Path(tmp))
    return per_learner(df).pivot(index="seed", columns=["test_label", "schedule"], values="accuracy")


def effect(acc, label: str) -> str:
    """Spaced - massed accuracy at one test with its paired 95% CI."""
    diff = acc[label]["spaced"] - acc[label]["massed"]
    return f"{diff.mean():+.3f} +/- {1.96 * diff.std() / len(diff) ** 0.5:.3f}"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seeds", default="0-29")
    args = ap.parse_args(argv)
    seeds = parse_seeds(args.seeds)
    print("| Variant | Exam effect | 7 days massed | 7 days spaced | 7 days effect | 28 days effect |")
    print("| --- | --- | --- | --- | --- | --- |")
    for label, overrides in VARIANTS:
        acc = accuracies(overrides, seeds)
        week = acc["retention_7d"]
        print(f"| {label} | {effect(acc, 'exam_day7')} "
              f"| {week['massed'].mean():.3f} | {week['spaced'].mean():.3f} "
              f"| {effect(acc, 'retention_7d')} | {effect(acc, 'retention_28d')} |")


if __name__ == "__main__":
    main()
