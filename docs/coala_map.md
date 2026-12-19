# Shared CoALA map

All three models are adaptations of CoALA (Sumers et al., 2024) to a non-language agent:
a simulated student who studies and is tested on flashcards. CoALA's LLM-centred parts
(reasoning by prompting, grounding through text) are replaced by each architecture's own
mechanisms; the memory modules, the action space and the decision cycle are kept, and the
shared code logs every step in those terms (`TraceEvent.phase`, `TraceEvent.memory`).

## Information flow

```mermaid
flowchart LR
    ENV["Environment<br/>flashcard schedule<br/>(cogarch.sim)"] -- "observe: card cue (+ answer when studying)" --> WM
    subgraph AGENT["Simulated learner (one MemoryModel)"]
        WM["Working memory<br/>current cue, goal, retrieved answer"]
        SEM["Semantic memory<br/>EN-TR word pairs + strength"]
        EPI["Episodic memory<br/>study episodes: item, time, context"]
        PROC["Procedural memory<br/>retrieval and answer rules"]
        WM -- "retrieve (cue)" --> SEM
        WM -- "retrieve (cue + context)" --> EPI
        SEM -- "answer + activation" --> WM
        EPI -- "matching episode" --> WM
        PROC -- "selects next action" --> WM
        WM -- "learn: strengthen / store / chunk" --> SEM
        WM -- "learn: record episode" --> EPI
        WM -- "learn: new rule" --> PROC
    end
    WM -- "act: answer + latency" --> ENV
```

## Decision cycle

| Step | Study event | Test event |
| --- | --- | --- |
| observe | cue and answer enter working memory | cue enters working memory |
| retrieve | optional (study-phase retrieval) | cue probes semantic / episodic memory |
| reason | - | procedural knowledge picks retrieve, guess or give up |
| act | - | produce answer (or nothing); latency recorded |
| learn | strengthen the pair, store an episode | optional: successful retrieval strengthens memory |

## Components by architecture

| CoALA element | ACT-R (Yiğit) | SOAR (Cavit) | CLARION (Emin) |
| --- | --- | --- | --- |
| Working memory | goal and imaginal buffers, retrieval buffer | top state and substates | working memory / current input |
| Semantic memory | declarative chunks with base-level activation | semantic memory (smem) with base-level activation | NACS top level: explicit associative rules |
| Episodic memory | not modelled separately (presentation history lives in activation) | episodic memory (epmem) with context cue | NACS episodic store (if used) |
| Procedural memory | production rules (retrieve, respond) | operators, preferences, chunks | ACS / bottom-level implicit associations |
| Retrieval | activation above threshold, latency F·e^(-A) | smem / epmem query, decision cycles | weighted combination of implicit and explicit levels |
| Learning | each presentation adds a trace; decay depends on activation at study | smem activation update, chunking after repeated retrieval | implicit strength update, rule extraction and refinement |
| Spacing effect expected from | activation-dependent decay (Pavlik & Anderson, 2005) | context variability across episodes, activation decay | stronger explicit rules from spaced successful retrievals |

Each model owner details their column in `docs/coala_map_<model>.md`. The last row is a
hypothesis to be tested, not a claim.
