# clarion model (owner: Emin)

CLARION implicit (bottom) and explicit (top) levels.

To start: copy `cogarch/models/dummy/` here (`__init__.py`, `model.py`, `params.yaml`),
rename the class, set `name = "clarion"`, then implement `reset`, `study` and `test`.
Run: `python -m cogarch.sim.runner --model clarion --seeds 0-29 --trace`.
Write the CoALA map to `docs/coala_map_clarion.md` and tests to `tests/test_clarion.py`.
