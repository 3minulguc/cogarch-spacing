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
| 6.403 | study 1 | - | 0.169 | chunk created |
| 6.428 | study 2 | -1.303 | 0.233 |  |
| 6.431 | study 3 | -0.568 | 0.302 |  |
| 6.455 | study 4 | -0.680 | 0.288 |  |
| 6.467 | study 5 | -0.505 | 0.311 |  |
| 6.482 | study 6 | -0.417 | 0.324 |  |
| 6.498 | study 7 | -0.357 | 0.334 |  |
| 6.511 | study 8 | -0.293 | 0.344 |  |
| 7.011 | exam | -0.322 | 0.339 | P = 0.85, recalled in 1.84 s |
| 13.511 | 7 days after last study | -0.597 | 0.298 | P = 0.65, recalled in 2.32 s |

**Spaced**

| Day | Step | m before | Decay of new trace | Outcome |
| --- | --- | --- | --- | --- |
| 0.486 | study 1 | - | 0.169 | chunk created |
| 0.512 | study 2 | -1.303 | 0.233 |  |
| 2.486 | study 3 | -1.035 | 0.253 |  |
| 2.510 | study 4 | -0.730 | 0.282 |  |
| 4.495 | study 5 | -0.715 | 0.284 |  |
| 4.510 | study 6 | -0.497 | 0.312 |  |
| 6.498 | study 7 | -0.553 | 0.304 |  |
| 6.511 | study 8 | -0.386 | 0.329 |  |
| 7.011 | exam | -0.354 | 0.334 | P = 0.83, recalled in 1.89 s |
| 13.511 | 7 days after last study | -0.538 | 0.306 | P = 0.70, recalled in 2.21 s |

The word was recalled at every test in both conditions; what differs is the probability
behind it. Later massed repetitions meet a more active chunk and so decay faster. Massed
study is slightly ahead at the exam and behind 7 days after the last study.

## Results (30 learners, seeds 0-29)

| | Massed | Spaced | Spaced - massed |
| --- | --- | --- | --- |
| Accuracy, exam (12 h after last study) | 0.778 | 0.758 | -0.019 |
| Accuracy, 7 days after last study | 0.588 | 0.637 | +0.048 +/- 0.013 |
| Mean p_recall, exam | 0.790 | 0.766 | -0.024 +/- 0.004 |
| Mean p_recall, 7 days | 0.576 | 0.618 | +0.042 +/- 0.004 |
| Forgetting (accuracy, exam -> 7 days) | 0.189 | 0.122 | |
| Correct latency, exam (s) | 1.704 | 1.734 | |
| Correct latency, 7 days (s) | 1.903 | 1.881 | |

Intervals are paired 95% CIs over learners. All three success criteria hold. With 300
learners the accuracy effects are -0.025 +/- 0.003 (exam) and +0.046 +/- 0.004 (7 days).

Each seed is the same learner in both conditions, so the difference should be tested within
learners. The separate error bars of the shared figure overlap because they include the
spread between learners.

## Sensitivity (one parameter changed at a time, 30 learners)

| Variant | Exam massed | Exam spaced | Exam effect | 7 days massed | 7 days spaced | 7 days effect (95% CI) |
| --- | --- | --- | --- | --- | --- | --- |
| baseline (params.yaml) | 0.778 | 0.758 | -0.019 | 0.588 | 0.637 | +0.048 +/- 0.013 |
| no activation-dependent decay (c = 0) | 0.988 | 0.984 | -0.003 | 0.987 | 0.985 | -0.002 +/- 0.002 |
| no testing effect | 0.778 | 0.758 | -0.019 | 0.552 | 0.603 | +0.050 +/- 0.012 |
| h = 0.01 | 0.809 | 0.799 | -0.010 | 0.724 | 0.731 | +0.007 +/- 0.005 |
| h = 0.1 | 0.722 | 0.690 | -0.032 | 0.404 | 0.507 | +0.102 +/- 0.020 |
| h = 0.3 | 0.613 | 0.574 | -0.038 | 0.236 | 0.381 | +0.145 +/- 0.029 |
| h = 1 (no slowdown between sessions) | 0.421 | 0.440 | +0.019 | 0.120 | 0.258 | +0.138 +/- 0.038 |
| tau = -0.9 | 0.895 | 0.877 | -0.018 | 0.758 | 0.799 | +0.041 +/- 0.017 |
| tau = -0.4 | 0.609 | 0.575 | -0.034 | 0.376 | 0.415 | +0.039 +/- 0.010 |
| no difficulty effect | 0.785 | 0.761 | -0.024 | 0.594 | 0.633 | +0.039 +/- 0.011 |
| no learner noise | 0.805 | 0.783 | -0.022 | 0.586 | 0.637 | +0.052 +/- 0.016 |

- The 7-day advantage is positive in every variant that keeps activation-dependent decay,
  and absent when it is removed (`c = 0`). That variant also sits near ceiling, so the
  comparison shows the mechanism is needed here, not how large its share is.
- The size of the effect depends mostly on `h`. The published value gives about 5 points;
  `h = 0.1` or more gives 10-15. We keep the published value and do not tune it.

## Limits

- Parameters come from a different vocabulary experiment with 1- and 7-day gaps; nothing was
  fitted to human data for this task, so sizes are illustrative and only directions are compared.
- `F`, the fixed time, the difficulty weight and the learner noise are assumptions.
- Criterion 3 (weaker memory, slower answer) follows directly from the latency equation. It is
  a consistency check, not an independent prediction.
- Each word is its own chunk: no interference between similar words and no wrong answers,
  only omissions.
