# cogarch-spacing

**Does cramming the night before work?** A CSE3271 Cognitive Architectures term project.

We compare massed study (all repetitions the evening before the exam) with spaced study
(repetitions spread over days) of 40 English-Turkish vocabulary flashcards, and ask how
each schedule affects recall accuracy and latency at the exam (day 7) and 7, 14,
21 and 28 days after the last study, under four learning rules (`cogarch/core/rules.py`). The same task is modeled in three cognitive architectures, all mapped
onto the CoALA framework (Sumers et al., 2024):

| Model | Owner | Key mechanism |
| --- | --- | --- |
| ACT-R (primary) | Yiğit | Base-level activation with activation-dependent decay (Pavlik & Anderson, 2005) |
| SOAR | Cavit | Decision cycle, semantic/episodic memory, chunking |
| CLARION | Emin | Implicit (bottom) and explicit (top) levels |
| Core, simulator, evaluation | Kerem | Shared interface, schedules, metrics, plots |

**Team:** start with [`docs/project_plan.md`](docs/project_plan.md) (decisions and tasks) and
[`docs/ekip_rehberi.md`](docs/ekip_rehberi.md) (setup, where things are, presentation Q&A).

## Quick start

```bash
pip install -e ".[dev]"
python -m cogarch.sim.schedules                      # writes schedules/*.json
python -m cogarch.sim.runner --model dummy --rule R1 R2 R3 R4 --seeds 0-29
python -m cogarch.eval.metrics                       # prints summary table
python -m cogarch.eval.plots                         # writes figures/*.png
pytest
```

## Layout

```
cogarch/core/      shared types, MemoryModel base class, CoALA trace writer
cogarch/sim/       schedule generator and runner
cogarch/eval/      metrics and plots
cogarch/models/    dummy (template), actr, soar, clarion
data/items.csv     40 English-Turkish word pairs with a difficulty from published norms
data/items_norms.csv   the English and Turkish norm values behind each difficulty
data/build_items.py    selection rule and sources; rebuilds both files
schedules/         generated study/test schedules (JSON)
results/<model>/<rule>/   per-seed CSV results
docs/ report/ slides/
```

## Word list and difficulty

The 40 pairs in `data/items.csv` come from published word norms, selected by rule in
`data/build_items.py`:

- Turkish words, English translations and Turkish age of acquisition (AoA):
  [Göz, Tekcan & Aktan Erciyes (2017)](https://doi.org/10.3758/s13428-016-0817-y)
- English AoA: [Kuperman, Stadthagen-Gonzalez & Brysbaert (2012)](https://doi.org/10.3758/s13428-012-0210-4)

`difficulty` (0 easy, 1 hard) is the mean of the two AoA values, each scaled to 0-1. Neither
source rates difficulty directly: AoA is a proxy, on the assumption that words acquired later
are harder. The raw values for each word are in `data/items_norms.csv`.

## Adding a model

Copy `cogarch/models/dummy/` to `cogarch/models/<name>/`, implement `reset`, `study`
and `test`, keep parameters in `params.yaml`, and expose `create_model()` from the
package's `__init__.py`. See `CLAUDE.md` for the shared rules.

## License

MIT
