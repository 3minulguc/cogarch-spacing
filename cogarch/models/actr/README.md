# actr model (owner: Yiğit)

ACT-R declarative memory with activation-dependent decay (Pavlik & Anderson, 2003, 2005).
Pure Python/numpy reimplementation of the memory equations, not the ACT-R software.

- Run: `python -m cogarch.sim.runner --model actr --rule R1 R2 R3 R4 --seeds 0-29 --trace`
- Sensitivity analysis: `python -m cogarch.models.actr.sensitivity`
- Tests: `pytest tests/test_actr.py`
- CoALA map, worked trace and results: `docs/coala_map_actr.md`
