# Description of the Project (2.5 pts) — owner: Kerem

## Problem and cognitive process

The project focuses on retrieval from long-term memory and its decay over time. The
process is observable in a familiar student situation: learning foreign-language
vocabulary with flashcards before an exam. A learner can concentrate all study into one
session the night before the exam (massed study, "cramming") or distribute the same
amount of study across several days (spaced study). The model receives a sequence of
study and test events and must produce, for each test, whether the Turkish translation
of an English word is recalled and how long the retrieval takes. The topic is limited to
paired-associate recall of single words; it does not address comprehension, motivation
or sleep.

## Research question and objectives

Primary question: *With total study held equal, how does massed versus spaced study of
English vocabulary flashcards affect recall accuracy and latency on the next day (exam)
and one week later, and which mechanisms in ACT-R, SOAR and CLARION explain the
difference?*

Hypotheses:

- H1: Seven days after the last study, spaced study yields higher recall than massed study.
- H2: The difference is small on the exam day (day 7) and grows by the 7-day test.
- H3: Correct recalls of weaker memories take longer.

Objectives: (1) summarize the evidence on the spacing effect, (2) build a computational
account with an explicit CoALA map, (3) implement the account in ACT-R as the primary
architecture, (4) implement the same task in SOAR and CLARION and compare the three on
shared criteria, and (5) evaluate every model against criteria fixed in advance.

## Scope, task, and materials

The task is synthetic, but its word list comes from published norms: 40 English-Turkish
word pairs (`data/items.csv`). The Turkish words, their English translations and their
Turkish age of acquisition (AoA) are from Göz, Tekcan, and Aktan Erciyes (2017), using the
ratings given by university students; English AoA is from Kuperman, Stadthagen-Gonzalez, and
Brysbaert (2012). The pairs were selected by rule, not by hand (`data/build_items.py`): we
excluded cognates and words with an English AoA below 8 years, then took 40 evenly spaced
ranks from the 140 remaining pairs ordered by difficulty. Difficulty (0-1) is the mean of the
two AoA values after min-max scaling. Neither source rates difficulty directly; we use AoA as
a proxy: words acquired later are assumed to be harder. For English this has support: the
same AoA ratings correlate with measured word difficulty for Spanish, German and Chinese
learners of English (Spearman .44 to .55 in magnitude; Mayer Martins et al., 2026). No such
data for Turkish learners were found.

Every simulated learner sees each pair eight
times. In the massed condition all eight repetitions happen on the evening of day 6; in the
spaced condition two repetitions happen on each of days 0, 2, 4 and 6. Tests without
feedback take place 12 hours after the last study (day 7, the exam) and exactly 7 days
after it. Both intervals are identical for every word in both conditions. Each condition is run with 30
simulated learners whose parameters vary slightly. The simulation exposes each model's
decision process and its qualitative predictions; it is compared with published findings
(Cepeda et al., 2006) rather than fitted to human data. No human-participant data were
collected.
