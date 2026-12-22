"""Shared figures. python -m cogarch.eval.plots [--models ...]"""
from __future__ import annotations

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from cogarch.eval.metrics import TEST_ORDER, load_results, spacing_effect, summary  # noqa: E402
from cogarch.sim.schedules import ROOT  # noqa: E402

FIGURES = ROOT / "figures"
COLORS = {"massed": "#d1495b", "spaced": "#2e86ab", "expanding": "#66a182"}
LABELS = {"exam_day7": "Exam (day 7)", "retention_7d": "7 days after last study"}


def plot_accuracy(models: list[str] | None = None) -> list:
    s = summary(load_results(models))
    written = []
    model_names = sorted(s.model.unique())
    fig, axes = plt.subplots(1, len(model_names), figsize=(4.2 * len(model_names), 3.6),
                             sharey=True, squeeze=False)
    for ax, m in zip(axes[0], model_names):
        sm = s[s.model == m]
        schedules = sorted(sm.schedule.unique())
        for k, sched in enumerate(schedules):
            ss = sm[sm.schedule == sched].set_index("test_label").reindex(TEST_ORDER)
            shift = 0.06 * (k - (len(schedules) - 1) / 2)  # keep the error bars apart
            ax.errorbar([i + shift for i in range(len(TEST_ORDER))], ss.accuracy, yerr=ss.ci95, marker="o",
                        capsize=4, color=COLORS.get(sched), label=sched)
        ax.set_xticks(range(len(TEST_ORDER)), [LABELS[t] for t in TEST_ORDER])
        ax.set_title(m)
        ax.set_ylim(0, 1)
        ax.set_xlim(-0.35, len(TEST_ORDER) - 0.65)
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


def plot_spacing_effect(models: list[str] | None = None):
    """Paired difference per model and test: does the CI exclude zero?"""
    s = spacing_effect(load_results(models))
    model_names = sorted(s.model.unique())
    fig, axes = plt.subplots(1, len(model_names), figsize=(4.2 * len(model_names), 3.6),
                             sharey=True, squeeze=False)
    for ax, m in zip(axes[0], model_names):
        ss = s[s.model == m].set_index("test_label").reindex(TEST_ORDER)
        ax.axhline(0, color="#777777", linewidth=1)
        ax.errorbar(range(len(TEST_ORDER)), ss.spacing_effect, yerr=ss.ci95, fmt="o",
                    markersize=8, capsize=4, linewidth=2, color=COLORS["spaced"])
        for i, (d, ci) in enumerate(zip(ss.spacing_effect, ss.ci95)):
            ax.annotate(f"{d:+.3f} ± {ci:.3f}", (i, d), xytext=(10, 0),
                        textcoords="offset points", va="center", fontsize=9)
        ax.set_xticks(range(len(TEST_ORDER)), [LABELS[t] for t in TEST_ORDER])
        ax.set_xlim(-0.4, len(TEST_ORDER) - 0.1)
        ax.margins(y=0.2)
        ax.set_title(m)
        ax.grid(axis="y", alpha=0.3)
    axes[0][0].set_ylabel("Spaced minus massed accuracy\n(paired by learner, 95% CI)")
    fig.tight_layout()
    FIGURES.mkdir(exist_ok=True)
    out = FIGURES / "spacing_effect.png"
    fig.savefig(out, dpi=200)
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="*")
    args = ap.parse_args(argv)
    for p in [*plot_accuracy(args.models), plot_spacing_effect(args.models)]:
        print(f"wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
