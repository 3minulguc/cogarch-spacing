# ACT-R: CoALA map, worked trace and results

Owner: Yiğit. Code: `cogarch/models/actr/`. Parameters and sources: `params.yaml`.

## CoALA element -> ACT-R counterpart

| CoALA element | ACT-R counterpart | In our code |
| --- | --- | --- |
| Working memory | goal and imaginal buffers | `observe` event: goal (study/test) and card content |
| Semantic memory | declarative chunks, one per EN-TR pair | `traces`: presentation times and decay rates |
| Episodic memory | no separate store; the presentation history lives in activation | not modelled |
| Procedural memory | productions "encode card", "retrieve", "respond" | fixed control flow of `study` / `test`; no production learning |
| Internal action: retrieval | declarative request; succeeds above threshold | `retrieve` event |
| Internal action: reasoning | none needed for this task | no `reason` event |
| Internal action: learning | a new presentation of the chunk | `learn` event, after study and after successful recall |
| External action | typed or spoken answer | `act` event with answer and latency |
| Decision cycle | observe -> retrieve -> act -> learn (test); observe -> learn (study) | one `cycle` number per card |

## Equations

- Activation: `m = ln(sum_j age_j^(-d_j))`
- Decay of presentation j: `d_j = c * exp(m at presentation j) + a`
- Recall: `P = 1 / (1 + exp((tau - m) / s))`
- Latency: `fixed + F * exp(-m_noisy)`; a failed retrieval takes `fixed + F * exp(-tau)`
- Time between sessions is multiplied by `h` before ages are computed.

## Worked trace: *reluctant* -> *isteksiz* (w01, seed 0)

The first word and first seed were taken, not a selected example. `m` is the activation just
before the event. Day counts from day 0, 09:00.

**Massed**

| Day | Step | m before | Decay of new trace | Outcome |
| --- | --- | --- | --- | --- |
| 6.417 | study 1 | - | 0.169 | chunk created |
| 6.442 | study 2 | -1.303 | 0.233 | |
| 6.444 | study 3 | -0.568 | 0.302 | |
| 6.468 | study 4 | -0.680 | 0.288 | |
| 6.481 | study 5 | -0.505 | 0.311 | |
| 6.496 | study 6 | -0.417 | 0.324 | |
| 6.511 | study 7 | -0.357 | 0.334 | |
| 6.525 | study 8 | -0.293 | 0.344 | |
| 7.003 | exam | -0.286 | 0.346 | P = 0.87, recalled in 1.35 s |
| 14.001 | one week later | -0.606 | 0.297 | P = 0.65, recalled in 1.58 s |

**Spaced**

| Day | Step | m before | Decay of new trace | Outcome |
| --- | --- | --- | --- | --- |
| 0.417 | study 1 | - | 0.169 | chunk created |
| 0.442 | study 2 | -1.303 | 0.233 | |
| 2.417 | study 3 | -1.035 | 0.253 | |
| 2.441 | study 4 | -0.730 | 0.282 | |
| 4.426 | study 5 | -0.715 | 0.284 | |
| 4.440 | study 6 | -0.497 | 0.312 | |
| 6.428 | study 7 | -0.553 | 0.304 | |
| 6.442 | study 8 | -0.386 | 0.329 | |
| 7.003 | exam | -0.336 | 0.337 | P = 0.84, recalled in 1.39 s |
| 14.001 | one week later | -0.546 | 0.305 | P = 0.70, recalled in 1.52 s |

The word was recalled at every test in both conditions; what differs is the probability
behind it. Later massed repetitions meet a more active chunk and so decay faster. Massed
study is slightly ahead at the exam and behind a week later.

## Results (30 learners, seeds 0-29)

| | Massed | Spaced | Spaced - massed (paired 95% CI on day 14) |
| --- | --- | --- | --- |
| Accuracy day 7 | 0.781 | 0.751 | -0.030 |
| Accuracy day 14 | 0.586 | 0.619 | +0.033 +/- 0.010 |
| Forgetting day 7 -> 14 | 0.195 | 0.132 | |
| Correct latency day 7 (s) | 1.706 | 1.735 | |
| Correct latency day 14 (s) | 1.915 | 1.871 | |

All three success criteria hold. With 300 learners the effects are -0.032 +/- 0.004 (day 7)
and +0.044 +/- 0.004 (day 14).

Each seed is the same learner in both conditions, so the difference should be tested within
learners. The separate error bars of the shared figure overlap because they include the
spread between learners.

## Sensitivity (one parameter changed at a time, 30 learners)

| Variant | Day 7 massed | Day 7 spaced | Day 7 effect | Day 14 massed | Day 14 spaced | Day 14 effect (95% CI) |
| --- | --- | --- | --- | --- | --- | --- |
| baseline (params.yaml) | 0.781 | 0.751 | -0.030 | 0.586 | 0.619 | +0.033 +/- 0.010 |
| no activation-dependent decay (c = 0) | 0.988 | 0.985 | -0.003 | 0.988 | 0.984 | -0.003 +/- 0.004 |
| no testing effect | 0.781 | 0.751 | -0.030 | 0.546 | 0.589 | +0.043 +/- 0.010 |
| h = 0.01 | 0.807 | 0.796 | -0.011 | 0.718 | 0.727 | +0.008 +/- 0.005 |
| h = 0.1 | 0.723 | 0.677 | -0.046 | 0.396 | 0.504 | +0.108 +/- 0.015 |
| h = 0.3 | 0.614 | 0.569 | -0.045 | 0.229 | 0.372 | +0.143 +/- 0.031 |
| h = 1 (no slowdown between sessions) | 0.421 | 0.421 | -0.000 | 0.109 | 0.247 | +0.138 +/- 0.036 |
| tau = -0.9 | 0.887 | 0.866 | -0.022 | 0.750 | 0.788 | +0.037 +/- 0.013 |
| tau = -0.4 | 0.613 | 0.577 | -0.037 | 0.362 | 0.400 | +0.038 +/- 0.010 |
| no difficulty effect | 0.787 | 0.761 | -0.027 | 0.587 | 0.629 | +0.042 +/- 0.012 |
| no learner noise | 0.799 | 0.773 | -0.027 | 0.578 | 0.619 | +0.041 +/- 0.011 |

- The day-14 advantage is positive in every variant that keeps activation-dependent decay,
  and absent when it is removed (`c = 0`). That variant also sits near ceiling, so the
  comparison shows the mechanism is needed here, not how large its share is.
- The size of the effect depends mostly on `h`. The published value gives about 3 points;
  `h = 0.1` or more gives 11-14. We keep the published value and do not tune it.

## Limits

- Parameters come from a different vocabulary experiment with 1- and 7-day gaps; nothing was
  fitted to human data for this task, so sizes are illustrative and only directions are compared.
- `F`, the fixed time, the difficulty weight and the learner noise are assumptions.
- Criterion 3 (weaker memory, slower answer) follows directly from the latency equation. It is
  a consistency check, not an independent prediction.
- Each word is its own chunk: no interference between similar words and no wrong answers,
  only omissions.
