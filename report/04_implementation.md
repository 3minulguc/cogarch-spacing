# Implementation, Simulation, or Process Trace — owner: Kerem

## Implementation details
Python 3.11 package `cogarch` (https://github.com/keremulver/cogarch-spacing). Shared
core (`cogarch/core`), schedule generator and runner (`cogarch/sim`), metrics and plots
(`cogarch/eval`), one subpackage per architecture (`cogarch/models/*`). Parameters per
model in `params.yaml` with sources.

## Demonstration procedure
Two schedules (massed, spaced) x 4 learning rules x 30 simulated learners (seeds 0-29) x 3 models, each
learner seeing 40 items x 8 study repetitions, tested at the exam (day 7) and 7, 14, 21 and 28 days after the last study, without feedback.
Commands: see README.

## Evaluation criteria (fixed before running the models)
- C1: recall accuracy 7 days after the last study is higher after spaced than after massed study.
- C2: the spacing effect (spaced minus massed accuracy) is larger after 7 days than at the exam.
- C3: correct-recall latency is longer when memory is weaker (7 days > exam).
- Differences between schedules are tested within learners: a seed is the same simulated
  learner in both schedules, so we report the mean paired difference with its 95% CI.
- Qualitative agreement with the direction of published findings (Cepeda et al., 2006).
A dummy baseline (exponential forgetting, no spacing mechanism) fails C1, showing the
criteria are not trivially met.
