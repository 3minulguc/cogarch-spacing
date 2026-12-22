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
durable one. In our model this is the only source of the spacing effect. Following the same
work, time between sessions is scaled down by a factor h, because forgetting is slower between
sessions than within them (Pavlik & Anderson, 2003).

**Retrieval.** A test succeeds when activation plus logistic noise exceeds a threshold, so
recall probability is 1 / (1 + exp((τ - m) / s)). Latency falls exponentially with activation,
so weak but successful retrievals are slow. A successful retrieval counts as a further
presentation, which gives a simple testing effect.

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

**What the model predicts.** Massed study is slightly ahead at the day-7 exam (0.78 vs 0.75)
and behind on day 14 (0.59 vs 0.62; paired difference 0.033 ± 0.010, 95% CI, 30 simulated
learners). The direction supports H1 and H2, but the day-14 advantage is small rather than the
clear one H1 expected, and its size depends strongly on h.

References for this section (for `07_references.md`):

- Pavlik, P. I., Jr., & Anderson, J. R. (2003). An ACT-R model of the spacing effect. In F. Detje, D. Dörner, & H. Schaub (Eds.), *Proceedings of the Fifth International Conference on Cognitive Modeling* (pp. 177-182). Universitäts-Verlag Bamberg.
- Pavlik, P. I., Jr., & Anderson, J. R. (2005). Practice and forgetting effects on vocabulary memory: An activation-based model of the spacing effect. *Cognitive Science, 29*, 559-586. https://doi.org/10.1207/s15516709cog0000_14
