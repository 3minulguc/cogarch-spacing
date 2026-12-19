# soar model (owner: Cavit)

Soar decision cycle, semantic/episodic memory, chunking.

To start: copy `cogarch/models/dummy/` here (`__init__.py`, `model.py`, `params.yaml`),
rename the class, set `name = "soar"`, then implement `reset`, `study` and `test`.
Run: `python -m cogarch.sim.runner --model soar --seeds 0-29 --trace`.
Write the CoALA map to `docs/coala_map_soar.md` and tests to `tests/test_soar.py`.
