# SOAR: CoALA map, worked trace and results (phase 1)

Owner: Cavit. Code: `cogarch/models/soar/`. Parameters: `params.yaml`.

Phase 1 models only semantic memory (smem) with base-level activation, plus Soar's decision
cycles for latency. Episodic memory (epmem) and chunking are planned for phase 2 and are not
in the code yet. The official Soar software is not run: this is a simplified adaptation of the
memory mechanism in plain Python, like the other two models.

## CoALA element -> SOAR counterpart

| CoALA element | SOAR counterpart | In our code |
| --- | --- | --- |
| Working memory | current state: the card on the screen | `observe` event: the word (and its answer when studying) |
| Semantic memory | smem: each word has traces | `traces`: list of (time, weight) per word; activation is computed from it |
| Procedural memory | operators and preferences (not modelled) | `reason` event only records the rule weight or the cycle count; no operators or productions are implemented |
| Episodic memory | epmem | not modelled in phase 1 |
| Internal action: retrieval | smem query: succeeds with a probability that depends on activation | `retrieve` event: `p_recall` |
| Internal action: reasoning | decision cycles | `reason` event: `weight` (study) or `cycles` (test) |
| Internal action: learning | smem: a new trace is written | `learn` event: `trace_added`, `n_traces` |
| External action | give the answer or give up | `act` event; latency in `Response` |
| Decision cycle | observe -> retrieve -> reason -> act (test); observe -> retrieve -> reason -> learn (study) | one `cycle` number per card; a test adds 4 or 7 cycles |

Chunking (learning a shortcut after a successful retrieval) is not part of phase 1. The only
learning in the model is a new smem trace.

## Equations

- Activation: `A = ln( sum_j w_j * max(t - t_j, min_lag)^(-d) )`; `A = -inf` if the word has no trace
- Recall probability: `p = 1 / (1 + exp(-(A - theta_word) / s))`; `p = 0` if there is no trace
- Word threshold: `theta_word = theta_learner + difficulty_weight * (difficulty - mean_difficulty)`
- Learner threshold: `theta_learner = smem_threshold + Normal(0, learner_sd)`, drawn once from the seed
- Test: `recalled = (random() < p)`; nothing is written to memory
- Latency: `cycles * cycle_s`, with 4 cycles for a correct and 7 for a failed retrieval

`w_j` is the weight from the shared learning rule (R1-R4, `cogarch/core/rules.py`). The
rule is called once per study event with the current `p_recall`, before learning. Weight 0
writes no trace. Because the learner threshold depends only on the seed, a massed and a
spaced learner with the same seed are the same person (paired comparison).

## Worked trace: *fig* -> *incir* (w01, seed 0, rule R1)

The first word and first seed were taken, not a selected example. Values are just before the
event. Day counts from day 0, 09:00. "Traces" is the number of traces stored for the word after
the event. `p(recall)` includes the shift from the word's difficulty. Learner threshold: -3.91.

**Massed**

| Day | Step | A | p(recall) | Weight | Traces |
| --- | --- | --- | --- | --- | --- |
| 6.40 | study 1 | -inf | 0.00 | 1 | 1 |
| 6.43 | study 2 | -3.85 | 0.65 | 1 | 2 |
| 6.43 | study 3 | -2.35 | 0.99 | 1 | 3 |
| 6.45 | study 4 | -2.85 | 0.96 | 1 | 4 |
| 6.47 | study 5 | -2.55 | 0.98 | 1 | 5 |
| 6.48 | study 6 | -2.40 | 0.99 | 1 | 6 |
| 6.50 | study 7 | -2.30 | 0.99 | 1 | 7 |
| 6.51 | study 8 | -2.17 | 0.99 | 1 | 8 |
| 7.01 | exam | -3.31 | 0.88 | - | 8 |
| 13.51 | 7 days after last study | -4.58 | 0.23 | - | 8 |
| 20.51 | 14 days | -4.93 | 0.11 | - | 8 |
| 27.51 | 21 days | -5.13 | 0.07 | - | 8 |
| 34.51 | 28 days | -5.27 | 0.05 | - | 8 |

**Spaced**

| Day | Step | A | p(recall) | Weight | Traces |
| --- | --- | --- | --- | --- | --- |
| 0.49 | study 1 | -inf | 0.00 | 1 | 1 |
| 0.51 | study 2 | -3.85 | 0.65 | 1 | 2 |
| 2.49 | study 3 | -5.33 | 0.04 | 1 | 3 |
| 2.51 | study 4 | -3.62 | 0.76 | 1 | 4 |
| 4.50 | study 5 | -4.80 | 0.14 | 1 | 5 |
| 4.51 | study 6 | -3.31 | 0.87 | 1 | 6 |
| 6.50 | study 7 | -4.51 | 0.26 | 1 | 7 |
| 6.51 | study 8 | -3.21 | 0.90 | 1 | 8 |
| 7.01 | exam | -3.93 | 0.60 | - | 8 |
| 13.51 | 7 days after last study | -4.74 | 0.17 | - | 8 |
| 20.51 | 14 days | -5.01 | 0.09 | - | 8 |
| 27.51 | 21 days | -5.19 | 0.06 | - | 8 |
| 34.51 | 28 days | -5.32 | 0.04 | - | 8 |

Under R1 every repetition writes a trace, so both schedules end with eight traces. The
massed traces are all recent at the exam (activation -3.31 against -3.93), and they stay ahead
at 7 days (-4.58 against -4.74). A spacing benefit would need something that rewards the
longer gaps, such as context variability in epmem. Semantic memory alone does not.

## Results (30 learners, seeds 0-29)

Accuracy, massed / spaced:

| Rule | Exam | 7 days | 14 days | 21 days | 28 days | Spaced - massed at 7 days (95% CI) |
| --- | --- | --- | --- | --- | --- | --- |
| R1 every repetition | 0.84 / 0.54 | 0.21 / 0.16 | 0.10 / 0.09 | 0.08 / 0.06 | 0.04 / 0.04 | -0.06 +/- 0.01 |
| R2 once per session | 0.03 / 0.19 | 0.00 / 0.03 | 0.00 / 0.02 | 0.00 / 0.01 | 0.00 / 0.01 | +0.03 +/- 0.01 |
| R3 effort | 0.24 / 0.24 | 0.01 / 0.05 | 0.01 / 0.02 | 0.00 / 0.01 | 0.00 / 0.01 | +0.03 +/- 0.01 |
| R4 successful recall | 0.78 / 0.02 | 0.18 / 0.01 | 0.09 / 0.00 | 0.06 / 0.00 | 0.03 / 0.00 | -0.18 +/- 0.03 |

- **R1 (main result):** no spacing effect. Massed study is ahead at the exam and at 7, 14 and
  21 days. At 28 days the difference (-0.002 +/- 0.003) includes zero, so we do not call it a
  difference.
- **R3:** no difference at the exam (+0.001 +/- 0.010); spaced study is ahead from 7 days on
  (+0.033 +/- 0.010). This is the closest SOAR comes to a spacing effect, but accuracy is low
  (5% for spaced study at 7 days).
- **R2:** spaced study is ahead, but the rule nearly guarantees it: one counted repetition for
  massed study (one session) against four for spaced study. Both are close to zero after the exam.
- **R4:** massed study is far ahead. In the spaced schedule the word is rarely recalled after
  a gap of two days, so the rule gives weight 0 and no trace is written. This reason follows from
  the rule and the activation values above, but we did not count traces per rule to confirm it.

Figure: `figures/soar/rules_comparison.png`.

## Limits

- No parameter was fitted to human data. The values are our assumptions (see the comments in
  `params.yaml`; the decay `smem_decay` and the cycle time `cycle_s` still need a source), so
  only directions are compared, not sizes. The values were set before the first full run and
  were not changed after the results were seen. The threshold was picked with a hand
  calculation so that `p_recall` is neither 0 nor 1 under R1.
- Latency is fixed: 4 cycles for a correct answer, 7 for a failed one. It does not rise as the
  memory weakens, so the latency criterion C3 cannot be met. The `True` it sometimes shows in
  the metrics is a rounding artifact (`0.20000000000000004` against `0.2`), not an effect.
- Accuracy under R2, R3 and R4 is very low (5% or less at 7 days, except massed under R4).
- Phase 1 has no episodic memory, no chunking and no operator selection. The spacing effect
  that SOAR is expected to show through context variability (see `docs/coala_map.md`) cannot
  appear yet. This is a hypothesis for phase 2, not a result.
- Each word is independent: no interference and no wrong answers, only omissions.
- We do not run the official Soar software, and we did not check the Soar manual for the
  decay default or the decision-cycle time. TODO(verify).
