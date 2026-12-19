"""Shared figures. python -m cogarch.eval.plots [--models ...]"""
from __future__ import annotations

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from cogarch.eval.metrics import TEST_ORDER, load_results, summary  # noqa: E402
from cogarch.sim.schedules import ROOT  # noqa: E402

FIGURES = ROOT / "figures"
COLORS = {"massed": "#d1495b", "spaced": "#2e86ab", "expanding": "#66a182"}
LABELS = {"exam_day7": "Exam (day 7)", "retention_day14": "One week later (day 14)"}


def plot_accuracy(models: list[str] | None = None) -> list:
    s = summary(load_results(models))
    written = []
    model_names = sorted(s.model.unique())
    fig, axes = plt.subplots(1, len(model_names), figsize=(4.2 * len(model_names), 3.6),
                             sharey=True, squeeze=False)
    for ax, m in zip(axes[0], model_names):
        sm = s[s.model == m]
        for sched in sorted(sm.schedule.unique()):
            ss = sm[sm.schedule == sched].set_index("test_label").reindex(TEST_ORDER)
            ax.errorbar(range(len(TEST_ORDER)), ss.accuracy, yerr=ss.ci95, marker="o",
                        capsize=4, color=COLORS.get(sched), label=sched)
        ax.set_xticks(range(len(TEST_ORDER)), [LABELS[t] for t in TEST_ORDER])
        ax.set_title(m)
        ax.set_ylim(0, 1)
        ax.grid(axis="y", alpha=0.3)
    axes[0][0].set_ylabel("Recall accuracy (mean, 95% CI)")
    axes[0][-1].legend(frameon=False)
    fig.tight_layout()
    FIGURES.mkdir(exist_ok=True)
    out = FIGURES / "accuracy_by_schedule.png"
    fig.savefig(out, dpi=200)
    written.append(out)

    fig, ax = plt.subplots(figsize=(5, 3.6))
    for m in model_names:
        sm = s[(s.model == m)]
        for sched in sorted(sm.schedule.unique()):
            ss = sm[sm.schedule == sched].set_index("test_label").reindex(TEST_ORDER)
            ax.plot(range(len(TEST_ORDER)), ss.latency_correct_s, marker="o",
                    color=COLORS.get(sched), linestyle="-" if m == model_names[0] else "--",
                    label=f"{m} / {sched}")
    ax.set_xticks(range(len(TEST_ORDER)), [LABELS[t] for t in TEST_ORDER])
    ax.set_ylabel("Latency of correct recalls (s)")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    out = FIGURES / "latency_by_schedule.png"
    fig.savefig(out, dpi=200)
    written.append(out)
    return written


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="*")
    args = ap.parse_args(argv)
    for p in plot_accuracy(args.models):
        print(f"wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
