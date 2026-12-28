# Selected architecture and mechanisms: ACT-R — owner: Yiğit

ACT-R is our primary architecture because its declarative memory gives an explicit,
quantitative account of forgetting, which is what the research question is about. We adopt
three mechanisms: base-level activation, activation-dependent decay, and threshold-based
retrieval.

**Base-level activation.** Each English-Turkish pair is one declarative chunk. Every
presentation leaves a trace that decays as a power function of its age, and activation sums
the traces: m = ln(Σ t_j^(-d_j)). Recent and frequent study therefore raises activation.

**Activation-dependent decay.** With one fixed decay rate this equation cannot explain why
spacing helps: when total study is equal, more recent repetitions always count for more, which
favours cramming. Pavlik and Anderson (2003, 2005) let the decay of each new trace depend on
the activation at the moment of study, d_j = c·exp(m) + a. Repeating a word that is still
highly active adds a trace that fades quickly; repeating it after some forgetting adds a more
durable one. Under our baseline rule this is the only source of the spacing effect. Following the same
work, time between sessions is scaled down by a factor h, because forgetting is slower between
sessions than within them (Pavlik & Anderson, 2003).

**Retrieval.** A test succeeds when activation plus logistic noise exceeds a threshold, so
recall probability is 1 / (1 + exp((τ - m) / s)). Latency falls exponentially with activation,
so weak but successful retrievals are slow. Tests do not strengthen memory, so an earlier test
cannot change a later one.

**Learning rules.** The four rules shared by all models (R1-R4) set how much a repetition
teaches. In ACT-R the rule's weight multiplies the new trace, m = ln(Σ w_j·t_j^(-d_j)); a weight
of zero adds no trace. Everything else, including all parameters, stays the same across rules.

**Place in the CoALA design.** The card and current goal are held in working memory (goal and
imaginal buffers). The word pairs form semantic memory. Retrieval is an internal action that
reads semantic memory, storing a new trace is the learning action, and the answer is the
external action. The table in `docs/coala_map_actr.md` gives the full mapping.

**Adaptations and omissions.** We reimplemented the memory equations in Python rather than
using the ACT-R software. Procedural knowledge is a fixed control flow: production learning
and utility learning are omitted because the task requires no strategy choice. There is no
separate episodic memory, since the study history is summarised in activation. Spreading
activation, partial matching and interference between words are also omitted, so the model can
fail to answer but cannot answer wrongly. The decay, threshold, noise and between-session
parameters are the values fitted by Pavlik and Anderson (2003, Table 1) to Japanese-English
vocabulary recall; they were not adjusted to our schedules. Latency scale, item difficulty and
learner variability are our own assumptions.

**What the model predicts.** Under the baseline rule R1, massed study is slightly ahead at the
exam (0.79 vs 0.76) and behind 7 days after the last study (0.55 vs 0.59; paired difference
0.045 ± 0.013, 95% CI, 30 simulated learners). The gap grows to 0.067 ± 0.021 after 14 days and
0.081 ± 0.017 after 21, and is 0.078 ± 0.018 after 28. The direction supports H1 and H2, but the advantage is modest and
its size depends strongly on h. The other rules show how far this depends on what a repetition
teaches. Learning by effort (R3) keeps the 7-day advantage (0.083 ± 0.013). Counting one
repetition per session (R2) enlarges it to 0.330 ± 0.066, largely because the rule itself leaves
massed study with a single effective repetition. Learning only from successful recall (R4)
reverses it (-0.070 ± 0.022).

References for this section (for `07_references.md`):

- Pavlik, P. I., Jr., & Anderson, J. R. (2003). An ACT-R model of the spacing effect. In F. Detje, D. Dörner, & H. Schaub (Eds.), *Proceedings of the Fifth International Conference on Cognitive Modeling* (pp. 177-182). Universitäts-Verlag Bamberg.
- Pavlik, P. I., Jr., & Anderson, J. R. (2005). Practice and forgetting effects on vocabulary memory: An activation-based model of the spacing effect. *Cognitive Science, 29*, 559-586. https://doi.org/10.1207/s15516709cog0000_14
