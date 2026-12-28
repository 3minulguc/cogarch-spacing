# CLARION: CoALA map, worked trace and results

Owner: Emin. Code: `cogarch/models/clarion/`. Parameters: `params.yaml`.

Only the NACS (non-action-centered subsystem) is modelled, because the task is about
remembering word pairs. The fast and slow traces are our adaptation.

## CoALA element -> CLARION counterpart

| CoALA element | CLARION counterpart | In our code |
| --- | --- | --- |
| Working memory | current input | `observe` event: the word on the card (and its answer when studying) |
| Semantic memory | NACS top level: explicit chunk | `chunk`: time and weight of each successful recall |
| Procedural memory | bottom level: implicit associations | `fast` and `slow`: two strengths that fade over time |
| Episodic memory | not modelled | - |
| Internal action: retrieval | both levels are activated | `retrieve` events: `bottom` and `top` |
| Internal action: reasoning | integration of the two levels | `reason` event: `p_recall` |
| Internal action: learning | bottom level: from the error; top level: after a successful recall | `learn` events |
| External action | give the answer or give up | `act` event with the answer; latency in `Response` |
| Decision cycle | observe -> retrieve -> reason -> act (test); observe -> retrieve -> learn (study) | one `cycle` number per card |

The NACS bottom level holds implicit associations, not actions. We place it under procedural
memory because CoALA has no separate module for implicit knowledge.

## Equations

- Bottom level: `bottom = min(1, fast + slow) * (1 - difficulty_weight * difficulty)`
- Fading: `trace = trace * exp(-hours / tau)`
- Implicit learning: `trace = trace + a * w * (1 - min(1, fast + slow))`
- Top level: `B = ln(sum_j w_j * hours_j^(-d))`, `top = 1 / (1 + exp(-(B - theta) / s))`
- Integration: `P(recall) = beta * top + (1 - beta) * bottom`
- Latency: `0.8 + 1.5 * (1 - P)` seconds; giving up takes 4 seconds

`w` is the weight from the shared learning rule (R1-R4, `cogarch/core/rules.py`).

## Worked trace: *fig* -> *incir* (w01, seed 0, rule R1)

The first word and first seed were taken, not a selected example. Values are just before the
event. Day counts from day 0, 09:00. "Chunk uses" is the number of successful recalls stored
in the top level after the event.

**Massed**

| Day | Step | Bottom | Top | P(recall) | Recalled | Chunk uses |
| --- | --- | --- | --- | --- | --- | --- |
| 6.40 | study 1 | 0.00 | 0.00 | 0.00 | no | 0 |
| 6.43 | study 2 | 0.70 | 0.00 | 0.35 | no | 0 |
| 6.43 | study 3 | 0.91 | 0.00 | 0.46 | no | 0 |
| 6.45 | study 4 | 0.95 | 0.00 | 0.48 | yes | 1 |
| 6.47 | study 5 | 0.98 | 0.98 | 0.98 | yes | 2 |
| 6.48 | study 6 | 0.98 | 0.99 | 0.99 | yes | 3 |
| 6.50 | study 7 | 0.98 | 1.00 | 0.99 | yes | 4 |
| 6.51 | study 8 | 0.98 | 1.00 | 0.99 | yes | 5 |
| 7.01 | exam | 0.69 | 0.98 | 0.83 | yes | 5 |
| 13.51 | 7 days after last study | 0.12 | 0.75 | 0.44 | no | 5 |
| 34.51 | 28 days after last study | 0.01 | 0.43 | 0.22 | no | 5 |

**Spaced**

| Day | Step | Bottom | Top | P(recall) | Recalled | Chunk uses |
| --- | --- | --- | --- | --- | --- | --- |
| 0.49 | study 1 | 0.00 | 0.00 | 0.00 | no | 0 |
| 0.51 | study 2 | 0.70 | 0.00 | 0.35 | no | 0 |
| 2.49 | study 3 | 0.27 | 0.00 | 0.14 | no | 0 |
| 2.51 | study 4 | 0.78 | 0.00 | 0.39 | yes | 1 |
| 4.50 | study 5 | 0.35 | 0.30 | 0.33 | no | 1 |
| 4.51 | study 6 | 0.81 | 0.30 | 0.55 | no | 1 |
| 6.50 | study 7 | 0.41 | 0.17 | 0.29 | no | 1 |
| 6.51 | study 8 | 0.82 | 0.17 | 0.50 | yes | 2 |
| 7.01 | exam | 0.73 | 0.75 | 0.74 | yes | 2 |
| 13.51 | 7 days after last study | 0.23 | 0.28 | 0.25 | no | 2 |
| 34.51 | 28 days after last study | 0.03 | 0.10 | 0.06 | no | 2 |

After 7 days the bottom level is stronger after spaced study (0.23 against 0.12). The top level
is stronger after massed study (0.75 against 0.28), because easy repetitions gave five
successful recalls instead of two. Under R1 the top level decides the result.

## Results (30 learners, seeds 0-29)

Accuracy, massed / spaced:

| Rule | Exam | 7 days | 14 days | 21 days | 28 days | Spaced - massed at 7 days (95% CI) |
| --- | --- | --- | --- | --- | --- | --- |
| R1 every repetition | 0.76 / 0.64 | 0.41 / 0.29 | 0.33 / 0.20 | 0.28 / 0.16 | 0.20 / 0.11 | -0.12 +/- 0.02 |
| R2 once per session | 0.19 / 0.34 | 0.04 / 0.10 | 0.01 / 0.06 | 0.01 / 0.04 | 0.00 / 0.02 | +0.07 +/- 0.01 |
| R3 effort | 0.59 / 0.47 | 0.12 / 0.17 | 0.06 / 0.10 | 0.05 / 0.08 | 0.02 / 0.04 | +0.05 +/- 0.02 |
| R4 successful recall | 0.70 / 0.28 | 0.37 / 0.13 | 0.27 / 0.08 | 0.25 / 0.08 | 0.18 / 0.06 | -0.24 +/- 0.02 |

- **R1 (main result):** no spacing effect. Massed study is ahead at every test.
- **R3:** massed study is ahead at the exam, spaced study is ahead from 7 days on. Easy
  repetitions count little, so the massed advantage in the top level disappears.
- **R2:** spaced study is ahead, but the rule nearly guarantees it: one counted repetition for
  massed study against four for spaced study.
- **R4:** massed study is ahead, because it gives more successful recalls.

Figure: `figures/clarion/rules_comparison.png`.

## Limits

- No parameter was fitted to human data. The values are our assumptions (`decay_d` still needs
  a source), so only directions are compared, not sizes.
- The parameter values were chosen after trying several versions of the model, and rules
  similar to R1-R3 were tried before the shared rules were written.
- Long-term recall is very low under R2 and R3 (4% or less after 28 days).
- Slower answers for weaker memories follow directly from the latency equation. This is a
  consistency check, not an independent prediction.
- Each word is independent: no interference and no wrong answers, only omissions.
