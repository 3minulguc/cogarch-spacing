# cogarch-spacing

CSE3271 Cognitive Architectures term project: massed (cramming the night before) vs
spaced study of English-Turkish vocabulary flashcards, recall at the exam (day 7,
12 hours after the last study) and exactly 7 days after the last study. Modeled with ACT-R (primary), SOAR and CLARION, all mapped
onto a shared CoALA framework.

## Rules for every contributor's Claude
- Python 3.11+. Models use only the `cogarch.core` interface; never import another model.
- Work only in your own folder: `cogarch/models/<model>/`, `tests/test_<model>.py`,
  `docs/coala_map_<model>.md`, `report/<section>.md`.
- Do not change `cogarch/core/`, `cogarch/sim/` or the schedule/result formats.
  If a change is needed, ask the owner (Kerem) first.
- Each model subclasses `MemoryModel` (reset / study / test) and records CoALA steps
  as `TraceEvent`s (phase: observe|retrieve|reason|learn|act;
  memory: working|episodic|semantic|procedural|none).
- `test()` returns a `Response` whose `p_recall` (0..1) is the recall probability for that
  word; draw `recalled` from it. The runner rejects values outside 0..1.
- `cogarch/models/<model>/__init__.py` must expose `create_model() -> MemoryModel`.
- Parameters live in `cogarch/models/<model>/params.yaml`, each with a source comment.
- Results: `results/<model>/<schedule>_seed<k>.csv` (written by the runner).
- Run `pytest` before opening a PR. Branch name `<name>/<topic>`, commit prefix
  `[actr]`, `[soar]`, `[clarion]`, `[core]`, `[sim]`, `[eval]`, `[docs]`.
- Never invent citations. If a source cannot be verified, leave a TODO.

## Commands
- Install: `pip install -e ".[dev]"`
- Schedules: `python -m cogarch.sim.schedules`
- Run: `python -m cogarch.sim.runner --model dummy --schedule massed spaced --seeds 0-29`
- Evaluate: `python -m cogarch.eval.metrics` and `python -m cogarch.eval.plots`
