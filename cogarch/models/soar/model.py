"""SOAR model, phase 1: decision cycles + semantic memory with base-level activation."""
from __future__ import annotations

import math
import random
from typing import Any

from cogarch.core import Item, LearningRule, MemoryModel, Response, TraceEvent


class SoarModel(MemoryModel):
    name = "soar"

    # A new learner with empty memory
    def reset(self, items: list[Item], params: dict[str, Any], seed: int) -> None:
        self.p = params
        self.rng = random.Random(seed)
        # Each learner is a little stricter or looser; depends only on the seed
        self.threshold = params["smem_threshold"] + self.rng.gauss(0, params["learner_sd"])
        self.mean_difficulty = sum(it.difficulty for it in items) / len(items)
        # item_id -> [(time, weight), ...]: one entry per presentation that taught something
        self.traces: dict[str, list[tuple[float, float]]] = {}
        self.rule = LearningRule(params["rule"], seed)
        self.cycle = 0

    
    # How bright is the word in the notebook right now? (log of the summed traces)
    def activation(self, item_id: str, t: float) -> float:
        traces = self.traces.get(item_id)
        if not traces:
            return -math.inf
        floor = self.p["min_lag_s"]
        total = sum(w * max(t - t0, floor) ** -self.p["smem_decay"] for t0, w in traces)
        return math.log(total)

    # Chance of reading the word: bright enough -> likely, faded -> unlikely
    def recall_probability(self, item: Item, t: float) -> float:
        a = self.activation(item.item_id, t)
        if a == -math.inf:
            return 0.0
        threshold = self.threshold + self.p["difficulty_weight"] * (item.difficulty - self.mean_difficulty)
        return 1.0 / (1.0 + math.exp(-(a - threshold) / self.p["smem_noise"]))

    
    # Small helper: one CoALA step with the shared fields filled in
    def event(self, t: float, item: Item, phase: str, memory: str, **detail: Any) -> TraceEvent:
        return TraceEvent(t=t, cycle=self.cycle, phase=phase, memory=memory, item_id=item.item_id, detail=detail)

    # One study event: look at the card, let the rule decide how much to learn, then write a trace
    def study(self, item: Item, t: float) -> list[TraceEvent]:
        p = self.recall_probability(item, t)
        outcome = self.rule.study(item.item_id, t, p)
        if outcome.weight > 0:
            self.traces.setdefault(item.item_id, []).append((t, outcome.weight))
        events = [
            self.event(t, item, "observe", "working"),
            self.event(t, item, "retrieve", "semantic", p_recall=p, success=outcome.recalled),
            self.event(t, item, "reason", "procedural", rule=self.p["rule"], weight=outcome.weight),
            self.event(t, item, "learn", "semantic", trace_added=outcome.weight > 0,
                       n_traces=len(self.traces.get(item.item_id, []))),
        ]
        self.cycle += 1
        return events

    # One test: answer from memory, learn nothing
    def test(self, item: Item, t: float) -> Response:
        p = self.recall_probability(item, t)
        recalled = self.rng.random() < p
        cycles = self.p["ok_cycles"] if recalled else self.p["fail_cycles"]
        events = [
            self.event(t, item, "observe", "working"),
            self.event(t, item, "retrieve", "semantic", p_recall=p, success=recalled),
            self.event(t, item, "reason", "procedural", cycles=cycles),
            self.event(t, item, "act", "none", recalled=recalled),
        ]
        self.cycle += cycles
        return Response(
            item_id=item.item_id,
            recalled=recalled,
            answer=item.tr if recalled else None,
            latency_s=cycles * self.p["cycle_s"],
            p_recall=p,
            trace=events,
        )