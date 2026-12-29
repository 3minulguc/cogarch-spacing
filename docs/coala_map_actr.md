# ACT-R: CoALA map, worked trace and results

Owner: Yiğit. Code: `cogarch/models/actr/`. Parameters and sources: `params.yaml`.

## CoALA element -> ACT-R counterpart

| CoALA element | ACT-R counterpart | In our code |
| --- | --- | --- |
| Working memory | goal and imaginal buffers | `observe` event: goal (study/test) and card content |
| Semantic memory | declarative chunks, one per EN-TR pair | `traces`: presentation times, decay rates and weights |
| Episodic memory | no separate store; the presentation history lives in activation | not modelled |
| Procedural memory | productions "encode card", "retrieve", "respond" | fixed control flow of `study` / `test`; no production learning |
| Internal action: retrieval | declarative request; succeeds above threshold | `retrieve` event |
| Internal action: reasoning | none needed for this task | no `reason` event |
| Internal action: learning | a new presentation of the chunk | `learn` event after study, weighted by the shared learning rule; tests do not teach |
| External action | typed or spoken answer | `act` event with answer and latency |
| Decision cycle | observe -> retrieve -> act (test); observe -> learn (study) | one `cycle` number per card |

## Equations

- Activation: `m = ln(sum_j w_j * age_j^(-d_j))`, where `w_j` is the learning-rule weight (1 under R1; weight 0 adds no trace)
- Decay of presentation j: `d_j = c * exp(m at presentation j) + a`
- Recall: `P = 1 / (1 + exp((tau - m) / s))`
- Latency: `fixed + F * exp(-m_noisy)`; a failed retrieval takes `fixed + F * exp(-tau)`
- Time between sessions is multiplied by `h` before ages are computed.

### Parameter check

| Parameter | Symbol | Value | Source |
| --- | --- | --- | --- |
| `decay_intercept` | a | 0.167 | Pavlik & Anderson (2003), Table 1 |
| `decay_scale` | c | 0.232 | same table ("scale decay") |
| `noise_s` | s | 0.252 | same table |
| `threshold` | tau | -0.669 | same table |
| `between_session_scale` | h | 0.031 | same table ("intervening events") |
| `latency_factor_s`, `fixed_time_s` | F | 1.0, 0.5 | our assumption |
| `difficulty_weight` | | 0.5 | our assumption |
| `learner_threshold_sd`, `learner_decay_sd` | | 0.15, 0.10 | our assumption |

The five published values were compared with the image of Table 1 (fifth page of the paper) and
match. PDF: https://www.gwern.net/docs/www/act-r.psy.cmu.edu/f4b85d71f1bd93309c094119607097a071bb09e3.pdf
The 2005 paper's own parameter table was not accessible, so no value is attributed to it.

## Worked trace: *generation* -> *nesil* (w20, rule R1, seed 0)

Word ids follow difficulty, so w20 is a mid-difficulty word (0.358); the first seed was taken.
`m` is the activation just before the event. Day counts from day 0, 09:00.

**Massed**

| Day | Step | m before | Decay of new trace | Outcome |
| --- | --- | --- | --- | --- |
| 6.414 | study 1 | - | 0.169 | chunk created |
| 6.427 | study 2 | -1.190 | 0.241 |  |
| 6.439 | study 3 | -0.772 | 0.278 |  |
| 6.450 | study 4 | -0.565 | 0.303 |  |
| 6.466 | study 5 | -0.496 | 0.312 |  |
| 6.473 | study 6 | -0.329 | 0.338 |  |
| 6.499 | study 7 | -0.394 | 0.328 |  |
| 6.514 | study 8 | -0.316 | 0.340 |  |
| 7.014 | exam | -0.333 | - | P = 0.81, recalled in 2.18 s |
| 13.514 | 7 days after last study | -0.671 | - | P = 0.53, recalled in 2.46 s |
| 20.514 | 14 days after | -0.812 | - | P = 0.39, not recalled |
| 27.514 | 21 days after | -0.900 | - | P = 0.31, not recalled |
| 34.514 | 28 days after | -0.964 | - | P = 0.26, not recalled |

**Spaced**

| Day | Step | m before | Decay of new trace | Outcome |
| --- | --- | --- | --- | --- |
| 0.497 | study 1 | - | 0.169 | chunk created |
| 0.510 | study 2 | -1.190 | 0.241 |  |
| 2.494 | study 3 | -1.068 | 0.250 |  |
| 2.505 | study 4 | -0.661 | 0.290 |  |
| 4.494 | study 5 | -0.730 | 0.282 |  |
| 4.501 | study 6 | -0.442 | 0.320 |  |
| 6.499 | study 7 | -0.579 | 0.301 |  |
| 6.514 | study 8 | -0.407 | 0.325 |  |
| 7.014 | exam | -0.368 | - | P = 0.79, recalled in 2.24 s |
| 13.514 | 7 days after last study | -0.620 | - | P = 0.58, recalled in 2.36 s |
| 20.514 | 14 days after | -0.734 | - | P = 0.47, not recalled |
| 27.514 | 21 days after | -0.809 | - | P = 0.39, not recalled |
| 34.514 | 28 days after | -0.866 | - | P = 0.34, not recalled |

Outcomes are the same in both conditions here; what differs is the probability behind them.
Later massed repetitions meet a more active chunk and so decay faster. Massed study is slightly
ahead at the exam and behind at every later test.

## Results (30 learners, seeds 0-29)

Accuracy; delays count from the last study. Intervals are paired 95% CIs over learners (each
seed is the same learner in both conditions).

| Rule | Test | Massed | Spaced | Spaced - massed |
| --- | --- | --- | --- | --- |
| R1 every repetition | Exam (12 h) | 0.786 | 0.762 | -0.023 +/- 0.010 |
| R1 every repetition | 7 days | 0.549 | 0.594 | +0.045 +/- 0.013 |
| R1 every repetition | 14 days | 0.429 | 0.496 | +0.067 +/- 0.021 |
| R1 every repetition | 21 days | 0.332 | 0.413 | +0.081 +/- 0.017 |
| R1 every repetition | 28 days | 0.321 | 0.399 | +0.078 +/- 0.018 |
| R2 once per session | Exam (12 h) | 0.058 | 0.532 | +0.474 +/- 0.063 |
| R2 once per session | 7 days | 0.036 | 0.366 | +0.330 +/- 0.066 |
| R2 once per session | 14 days | 0.028 | 0.286 | +0.258 +/- 0.063 |
| R2 once per session | 21 days | 0.029 | 0.243 | +0.214 +/- 0.051 |
| R2 once per session | 28 days | 0.023 | 0.230 | +0.207 +/- 0.055 |
| R3 effort | Exam (12 h) | 0.592 | 0.596 | +0.003 +/- 0.003 |
| R3 effort | 7 days | 0.328 | 0.412 | +0.083 +/- 0.013 |
| R3 effort | 14 days | 0.235 | 0.304 | +0.069 +/- 0.016 |
| R3 effort | 21 days | 0.198 | 0.253 | +0.054 +/- 0.014 |
| R3 effort | 28 days | 0.173 | 0.239 | +0.066 +/- 0.013 |
| R4 successful recall | Exam (12 h) | 0.315 | 0.207 | -0.108 +/- 0.027 |
| R4 successful recall | 7 days | 0.234 | 0.164 | -0.070 +/- 0.022 |
| R4 successful recall | 14 days | 0.187 | 0.142 | -0.045 +/- 0.018 |
| R4 successful recall | 21 days | 0.153 | 0.123 | -0.029 +/- 0.014 |
| R4 successful recall | 28 days | 0.152 | 0.131 | -0.021 +/- 0.011 |

Mean recall probability under R1:

| Test | Massed | Spaced | Spaced - massed |
| --- | --- | --- | --- |
| Exam (12 h) | 0.788 | 0.764 | -0.024 +/- 0.004 |
| 7 days | 0.535 | 0.578 | +0.044 +/- 0.004 |
| 14 days | 0.423 | 0.487 | +0.064 +/- 0.005 |
| 21 days | 0.357 | 0.427 | +0.070 +/- 0.006 |
| 28 days | 0.312 | 0.384 | +0.072 +/- 0.007 |

- **R1 (main result).** Spacing helps without any extra rule: cramming is slightly ahead at the
  exam, spacing is ahead from the 7-day test on. The gap grows until 21 days and is about
  the same at 28. Criteria C1-C3 hold.
- **R2.** The largest gap, but mostly built into the rule: massed study keeps 1 effective
  repetition and spaced study 4. C2 fails because the gap is already largest at the exam.
- **R3.** No difference at the exam and a spacing advantage at every later test. C1-C3 hold.
- **R4.** The effect reverses: massed study is ahead at every test, so C1 fails. A word that cannot
  be recalled at the next session teaches nothing, which hurts spaced study most.
- Correct latency under R1 does not rise steadily after day 14: only the stronger memories are
  still recalled, and only correct answers are averaged.

Figures: `figures/actr/` (`rules_comparison.png` shows all four rules).

## Sensitivity (rule R1, one parameter changed at a time, 30 learners)

| Variant | Exam effect | 7 days massed | 7 days spaced | 7 days effect | 28 days effect |
| --- | --- | --- | --- | --- | --- |
| baseline (params.yaml) | -0.023 +/- 0.010 | 0.549 | 0.594 | +0.045 +/- 0.013 | +0.078 +/- 0.018 |
| no activation-dependent decay (c = 0) | -0.004 +/- 0.003 | 0.979 | 0.976 | -0.003 +/- 0.004 | -0.001 +/- 0.002 |
| successful tests also teach | -0.023 +/- 0.010 | 0.589 | 0.629 | +0.040 +/- 0.012 | +0.063 +/- 0.011 |
| h = 0.01 | -0.002 +/- 0.003 | 0.682 | 0.693 | +0.012 +/- 0.007 | +0.033 +/- 0.011 |
| h = 0.1 | -0.033 +/- 0.012 | 0.358 | 0.472 | +0.113 +/- 0.021 | +0.095 +/- 0.024 |
| h = 0.3 | -0.032 +/- 0.012 | 0.210 | 0.337 | +0.128 +/- 0.030 | +0.102 +/- 0.026 |
| h = 1 (no slowdown between sessions) | +0.018 +/- 0.009 | 0.099 | 0.238 | +0.139 +/- 0.036 | +0.090 +/- 0.030 |
| tau = -0.9 | -0.017 +/- 0.007 | 0.721 | 0.760 | +0.039 +/- 0.012 | +0.072 +/- 0.015 |
| tau = -0.4 | -0.028 +/- 0.013 | 0.331 | 0.377 | +0.046 +/- 0.013 | +0.044 +/- 0.014 |
| no difficulty effect | -0.024 +/- 0.010 | 0.558 | 0.600 | +0.042 +/- 0.010 | +0.073 +/- 0.016 |
| no learner noise | -0.021 +/- 0.010 | 0.522 | 0.585 | +0.062 +/- 0.017 | +0.086 +/- 0.017 |

- The 7- and 28-day advantage is positive in every variant that keeps activation-dependent decay,
  and absent when it is removed (`c = 0`). That variant also sits near ceiling, so the
  comparison shows the mechanism is needed here, not how large its share is.
- The size of the 7-day effect depends mostly on `h`. The published value gives about 4-5
  points; `h = 0.1` or more gives 11-14. We keep the published value and do not tune it.

## Limits

- Parameters come from a different vocabulary experiment with 1- and 7-day gaps, so the tests from
  14 days on extrapolate beyond the fitted range; nothing was
  fitted to human data for this task, so sizes are illustrative and only directions are compared.
- `F`, the fixed time, the difficulty weight and the learner noise are assumptions.
- The learning rules are the team's simplifications, not part of ACT-R. Pavlik and Anderson count
  successful tests as practice; we do not, so that one test cannot change the next.
- Criterion 3 (weaker memory, slower answer) follows directly from the latency equation. It is
  a consistency check, not an independent prediction.
- Each word is its own chunk: no interference between similar words and no wrong answers,
  only omissions.

## Text for the shared report sections

Ready for Kerem to copy; the numbers are the ones above.

### `02d_comparison.md`, ACT-R column

| Criterion | ACT-R |
| --- | --- |
| Representation | One declarative chunk per English-Turkish pair, with a history of weighted traces |
| Memory and retrieval | Activation sums the traces; recall succeeds above a noisy threshold, and latency falls with activation |
| Learning | Each study event adds a trace; the learning rule sets its weight |
| Forgetting | Power-law decay; a trace added while the word is still active fades faster |
| Control / decision | Fixed control flow; no production or utility learning |
| Free parameters (count) | 10: 5 published values (Pavlik & Anderson, 2003), 5 assumptions; none tuned |
| Explains spacing effect? (C1-C3 results) | Yes under R1 and R3 (C1-C3 hold); R2 fails C2, R4 fails C1 |
| Main limitation | Effect size depends strongly on `h`; no interference, so no wrong answers |

### `03_model.md`

- Memory structures: the CoALA table at the top of this file.
- Actions and cycle: study is observe -> learn; test is observe -> retrieve -> act.
- Learning, retrieval and updates: the "Equations" section.
- Worked example: the "Worked trace" section.

### `05_results.md`, interpretation of ACT-R

Under R1, ACT-R shows a spacing advantage without any extra learning assumption. Massed study is
slightly ahead at the exam (0.786 vs 0.762), because its repetitions are recent, but spaced study
is ahead after 7 days (0.594 vs 0.549) and after 28 days (0.399 vs 0.321). The reason is
activation-dependent decay: massed repetitions meet a word that is still active, so their traces
fade faster. Removing this mechanism removes the advantage. The size is less certain than the
direction, since it depends mostly on the between-session scaling `h`, and tests from 14 days on
lie beyond the range the parameters were fitted to. The learning rule also matters: the
advantage holds under R3, is largely built into R2, and reverses under R4, where spaced words that
are forgotten between sessions gain nothing from the next repetition.
