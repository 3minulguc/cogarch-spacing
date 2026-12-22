"""Template model. Copy this folder to start a new architecture."""
from __future__ import annotations

import math
import random
from typing import Any

from cogarch.core import HOUR, Item, MemoryModel, Response, TraceEvent


class DummyModel(MemoryModel):
    name = "dummy"

    def reset(self, items: list[Item], params: dict[str, Any], seed: int) -> None:
        self.p = params
        self.rng = random.Random(seed)
        self.tau = params["tau_hours"] * HOUR * math.exp(self.rng.gauss(0, params["learner_noise_sd"]))
        self.n: dict[str, int] = {}          # study count per item
        self.last: dict[str, float] = {}     # last study time per item
        self.cycle = 0

    def _strength(self, item: Item, t: float) -> float:
        n = self.n.get(item.item_id, 0)
        if n == 0:
            return 0.0
        tau = self.tau * n * (1 - self.p["difficulty_weight"] * item.difficulty)
        return math.exp(-(t - self.last[item.item_id]) / tau)

    def study(self, item: Item, t: float) -> list[TraceEvent]:
        self.cycle += 1
        self.n[item.item_id] = self.n.get(item.item_id, 0) + 1
        self.last[item.item_id] = t
        return [
            TraceEvent(t, self.cycle, "observe", "working", item.item_id, {"cue": item.en, "answer": item.tr}),
            TraceEvent(t, self.cycle, "learn", "semantic", item.item_id, {"n_studies": self.n[item.item_id]}),
        ]

    def test(self, item: Item, t: float) -> Response:
        self.cycle += 1
        s = self._strength(item, t)
        recalled = self.rng.random() < s
        latency = (self.p["latency_base_s"] + self.p["latency_scale_s"] * (1 - s)
                   if recalled else self.p["fail_latency_s"])
        trace = [
            TraceEvent(t, self.cycle, "observe", "working", item.item_id, {"cue": item.en}),
            TraceEvent(t, self.cycle, "retrieve", "semantic", item.item_id, {"strength": round(s, 4)}),
            TraceEvent(t, self.cycle, "act", "none", item.item_id, {"answer": item.tr if recalled else None}),
        ]
        return Response(item.item_id, recalled, item.tr if recalled else None, latency, s, trace)
