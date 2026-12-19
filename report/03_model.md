# CoALA Model and Components (28 pts) — Kerem overview, owners add traces

## Overview of the proposed model
TODO (Kerem): one simulated learner = one MemoryModel; diagram from docs/coala_map.md.

## Inputs, outputs, and representations
Input: time-ordered study and test events (`schedules/*.json`). Output per test: recalled
(bool), answer, latency in seconds, plus a CoALA trace. Items: item_id, English cue,
Turkish answer, difficulty.

## Memory structures and information flow
TODO: per model, from docs/coala_map_<model>.md.

## Actions, decision rules, and cycle
TODO: per model.

## Learning, retrieval, and updates
TODO: per model, with equations.

## Worked example or process trace
TODO: each owner fills the template trace table (Step / Observed input / Retrieved or
updated information / Action and rationale / Resulting state) for one word under massed
and spaced study, generated with `--trace`.
