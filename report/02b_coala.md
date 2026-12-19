# Theoretical Framework: CoALA as the organizing framework — owner: Kerem

CoALA (Sumers et al., 2024) describes an agent by its memory modules (working, episodic,
semantic, procedural), its internal actions (retrieval, reasoning, learning) and external
actions (grounding), and a repeated decision cycle that selects the next action. Our
agent is not a language agent but a simulated student, so we adapt the framework: the
LLM is removed, and each cognitive architecture supplies the mechanisms that CoALA leaves
open (how memories are retrieved, how actions are selected, how learning happens).

Figure 1: shared CoALA map (from `docs/coala_map.md`, render the Mermaid diagram).

Table 1: CoALA element, project-specific representation, information stored or used
(fill the template table from the "Components by architecture" table in `docs/coala_map.md`).

TODO: one paragraph per memory module and one on the decision cycle, written once the
three models exist.
