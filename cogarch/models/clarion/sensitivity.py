"""How much do the CLARION conclusions depend on single parameters?

python -m cogarch.models.clarion.sensitivity [--rule R1] [--seeds 0-29]

Changes one parameter at a time and prints a Markdown table of the spacing effect
(spaced - massed accuracy, paired 95% CI). Analysis only: params.yaml stays the same.
"""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from cogarch.core import RULES
from cogarch.eval.metrics import load_results, per_learner
from cogarch.sim.runner import load_model, parse_seeds, run_one

# parameter -> other values to try (the main value is in params.yaml)
VALUES = {
    "beta": [0.0, 0.1, 0.2, 0.3, 0.7, 0.9],
    "decay_d": [0.3, 0.7],
    "theta": [-2.5, -0.5],
    "s": [0.25, 1.0],
    "a_fast": [0.25, 0.75],
    "a_slow": [0.075, 0.3],
    "tau_fast_h": [12, 48],
    "tau_slow_h": [120, 480],
    "difficulty_weight": [0.0, 0.6],
    "learner_noise_sd": [0.0, 0.2],
}


# Run both schedules with the changed value; one accuracy per learner, test and schedule
def accuracies(changes: dict, rule: str, seeds: list[int]):
    model, params = load_model("clarion")
    with tempfile.TemporaryDirectory() as tmp:
        for schedule in ("massed", "spaced"):
            for seed in seeds:
                run_one(model, {**params, **changes}, schedule, seed, Path(tmp) / "clarion" / rule, rule=rule)
        df = load_results(results_dir=Path(tmp), rule=rule)
    return per_learner(df).pivot(index="seed", columns=["test_label", "schedule"], values="accuracy")


# Spaced - massed accuracy at one test with its 95% CI
def effect(acc, test: str) -> str:
    diff = acc[test]["spaced"] - acc[test]["massed"]
    return f"{diff.mean():+.3f} +/- {1.96 * diff.std() / len(diff) ** 0.5:.3f}"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rule", default="R1", choices=sorted(RULES))
    ap.add_argument("--seeds", default="0-29")
    args = ap.parse_args(argv)
    variants = [("main values", {})]
    variants += [(f"{name} = {v}", {name: v}) for name, values in VALUES.items() for v in values]
    print(f"Rule {args.rule}\n")
    print("| Variant | Exam effect | 7 days massed | 7 days spaced | 7 days effect | 28 days effect |")
    print("| --- | --- | --- | --- | --- | --- |")
    for label, changes in variants:
        acc = accuracies(changes, args.rule, parse_seeds(args.seeds))
        week = acc["retention_7d"]
        print(f"| {label} | {effect(acc, 'exam_day7')} | {week['massed'].mean():.3f} | {week['spaced'].mean():.3f} "
              f"| {effect(acc, 'retention_7d')} | {effect(acc, 'retention_28d')} |")


if __name__ == "__main__":
    main()
