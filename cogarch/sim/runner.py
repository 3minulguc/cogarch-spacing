"""Runs a model over schedules and seeds and writes per-seed result CSVs.

python -m cogarch.sim.runner --model actr --schedule massed spaced --rule R1 R2 R3 R4 --seeds 0-29
"""
from __future__ import annotations

import argparse
import csv
import importlib
from pathlib import Path
from typing import Any

import yaml

from cogarch.core import RULES, MemoryModel, TraceWriter
from cogarch.sim.schedules import ROOT, SCHEDULE_DIR, build_schedule, load_items, load_schedule

RESULT_COLUMNS = ["model", "rule", "schedule", "seed", "item_id", "test_label", "t", "recalled", "latency_s",
                  "p_recall"]


def load_model(name: str) -> tuple[MemoryModel, dict[str, Any]]:
    pkg = importlib.import_module(f"cogarch.models.{name}")
    model = pkg.create_model()
    params_file = Path(pkg.__file__).parent / "params.yaml"
    params = yaml.safe_load(params_file.read_text(encoding="utf-8")) if params_file.exists() else {}
    return model, params or {}


def parse_seeds(spec: str) -> list[int]:
    seeds: list[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            seeds.extend(range(int(a), int(b) + 1))
        else:
            seeds.append(int(part))
    return seeds


def run_one(model: MemoryModel, params: dict, schedule: str, seed: int,
            out_dir: Path, trace: bool = False, rule: str = "R1") -> Path:
    items = load_items()
    by_id = {it.item_id: it for it in items}
    sched_file = SCHEDULE_DIR / f"{schedule}.json"
    events = load_schedule(sched_file)[1] if sched_file.exists() else build_schedule(schedule, items)

    model.reset(items, {**params, "rule": rule}, seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{schedule}_seed{seed}.csv"
    trace_path = out_dir / f"{schedule}_seed{seed}_trace.jsonl" if trace else None
    with open(out, "w", newline="", encoding="utf-8") as fh, TraceWriter(trace_path) as tw:
        writer = csv.DictWriter(fh, fieldnames=RESULT_COLUMNS)
        writer.writeheader()
        for ev in events:
            item = by_id[ev.item_id]
            if ev.type == "study":
                tw.write(model.study(item, ev.t), event="study", label=ev.label)
            else:
                resp = model.test(item, ev.t)
                if not 0.0 <= resp.p_recall <= 1.0:  # also catches NaN
                    raise ValueError(
                        f"{model.name}: p_recall must be in 0..1, got {resp.p_recall!r} "
                        f"for {ev.item_id} at t={ev.t}")
                tw.write(resp.trace, event="test", label=ev.label)
                writer.writerow({
                    "model": model.name, "rule": rule, "schedule": schedule, "seed": seed,
                    "item_id": ev.item_id, "test_label": ev.label, "t": ev.t,
                    "recalled": int(resp.recalled), "latency_s": round(resp.latency_s, 4),
                    "p_recall": round(resp.p_recall, 6),
                })
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True, help="package name under cogarch/models")
    ap.add_argument("--schedule", nargs="+", default=["massed", "spaced"])
    ap.add_argument("--rule", nargs="+", default=["R1"], choices=sorted(RULES))
    ap.add_argument("--seeds", default="0-29")
    ap.add_argument("--trace", action="store_true", help="also write CoALA trace JSONL")
    ap.add_argument("--out", default=None, help="output folder (default results/<model>)")
    args = ap.parse_args(argv)

    model, params = load_model(args.model)
    out_dir = Path(args.out) if args.out else ROOT / "results" / args.model
    seeds = parse_seeds(args.seeds)
    for rule in args.rule:
        for schedule in args.schedule:
            for seed in seeds:
                run_one(model, params, schedule, seed, out_dir / rule, args.trace, rule)
            print(f"{args.model}/{rule}/{schedule}: {len(seeds)} seeds -> {out_dir / rule}")


if __name__ == "__main__":
    main()
