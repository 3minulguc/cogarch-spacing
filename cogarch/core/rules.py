"""Learning rules shared by every model: how much does one repetition strengthen memory?

A model asks the rule at every study event and multiplies its own learning by `weight`:

    R1 every_repetition  weight 1 for every repetition (baseline)
    R2 once_per_session  weight 1 for the first repetition of a word in a session, then 0
    R3 effort            weight 1 - p_recall: the weaker the memory, the more is learned
    R4 successful_recall weight 1 if the word is recalled before the answer is seen, else 0

The first time a learner sees a word always has weight 1. The rules are fixed: do
not change them after seeing results. A session ends when two consecutive cards (any words) are more
than SESSION_GAP apart. Tests never teach.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

SESSION_GAP = 1800.0  # seconds
RULES = {"R1": "every repetition", "R2": "once per session",
         "R3": "effort", "R4": "successful recall"}


@dataclass(frozen=True)
class StudyOutcome:
    weight: float     # 0..1, multiply the model's learning by this
    recalled: bool    # was the word recalled before the answer was seen?


class LearningRule:
    """One per learner; create it in the model's reset()."""

    def __init__(self, rule: str, seed: int) -> None:
        if rule not in RULES:
            raise ValueError(f"unknown rule {rule!r}; choose from {sorted(RULES)}")
        self.rule = rule
        self.rng = random.Random(f"rule-{seed}")  # separate from the model's own randomness
        self.last_t: float | None = None
        self.session = 0
        self.seen: dict[str, int] = {}  # item_id -> session it was last studied in

    def study(self, item_id: str, t: float, p_recall: float) -> StudyOutcome:
        """Call once per study event, before learning, with the current recall probability."""
        if self.last_t is not None and t - self.last_t > SESSION_GAP:
            self.session += 1
        self.last_t = t
        recalled = self.rng.random() < p_recall
        previous = self.seen.get(item_id)
        self.seen[item_id] = self.session
        if previous is None:
            return StudyOutcome(1.0, False)
        if self.rule == "R1":
            weight = 1.0
        elif self.rule == "R2":
            weight = float(previous != self.session)
        elif self.rule == "R3":
            weight = 1.0 - p_recall
        else:
            weight = float(recalled)
        return StudyOutcome(weight, recalled)
