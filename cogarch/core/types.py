"""Shared data types. Changing these changes the contract for every model: ask first."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Literal

EventType = Literal["study", "test"]
Phase = Literal["observe", "retrieve", "reason", "learn", "act"]
MemoryKind = Literal["working", "episodic", "semantic", "procedural", "none"]

DAY = 86_400.0  # seconds
HOUR = 3_600.0


@dataclass(frozen=True)
class Item:
    """One flashcard: English cue on the front, Turkish answer on the back."""

    item_id: str        # "w01"
    en: str             # "fig"
    tr: str             # "incir"
    difficulty: float   # 0.0 (easy) .. 1.0 (hard), see README


@dataclass(frozen=True)
class Event:
    """One schedule event. t is seconds since day 0, 09:00."""

    t: float
    type: EventType
    item_id: str
    label: str = ""     # tests: "exam_day7" | "retention_7d" | "retention_14d" | "retention_21d" | "retention_28d"; study: session name


@dataclass
class TraceEvent:
    """One step of the agent's CoALA decision cycle."""

    t: float
    cycle: int
    phase: Phase
    memory: MemoryKind
    item_id: str
    detail: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Response:
    """Outcome of one test trial."""

    item_id: str
    recalled: bool          # produced the correct Turkish answer
    answer: str | None      # produced answer, None if nothing retrieved
    latency_s: float        # retrieval time in seconds
    p_recall: float         # the model's recall probability for this trial, 0..1,
                            # computed before `recalled` is drawn from it
    trace: list[TraceEvent] = field(default_factory=list)
