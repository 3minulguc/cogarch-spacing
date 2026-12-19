# actr model (owner: Yiğit)

ACT-R base-level activation with activation-dependent decay (Pavlik & Anderson, 2005).

To start: copy `cogarch/models/dummy/` here (`__init__.py`, `model.py`, `params.yaml`),
rename the class, set `name = "actr"`, then implement `reset`, `study` and `test`.
Run: `python -m cogarch.sim.runner --model actr --seeds 0-29 --trace`.
Write the CoALA map to `docs/coala_map_actr.md` and tests to `tests/test_actr.py`.
