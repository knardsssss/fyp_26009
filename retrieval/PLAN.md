# Retrieval development plan

**Stage 2 · 1 January 2027 · Developer B · feature/retrieval-answers**

See the [decision log and presentation notes](plan_logs.md) for design
trade-offs, demonstration results and open questions.

## Next builder handoff

Local milestones 2–5 complete. Review the cited answers, then coordinate the separate joint import before Milestone 6.

Developer B's [v0.2 fixture](milestones/01c-evidence-migration.md) is ready.
See [setup and rollback](README.md#load-and-inspect-the-temporary-graph).
Use the pinned schema until shared adoption. Keep the joint connection
separate and read-only. The [seven open decisions](plan_logs.md#31-december-2026--developer-agreement-for-january)
affect the joint handoff. Do not invent a run file format or depend on
sample relationship IDs. PM confirmation and technical review are pending.

Read the [team plan](../docs/01-plan.md), [workflow](../docs/04-spec.md)
and [graph contract](../shared/schema/graph_schema.md) with its linked JSON.
Check both modules and recent changes before implementing the interface.
Work inside `retrieval/`. Report mismatches to the owner with the field,
expected value, observed value and a reproducing example. Coordinate any
contract changes with both developers and PM owners.

Keep this file as the roadmap. Store each detailed checklist in a numbered
Markdown file under `milestones/` and link it from the implementation sequence.
After each work session, update this handoff, tick completed tasks in the
active milestone and record the checks run.

## End-to-end goal

> If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?

Supply only the question and inclusive cutoff `2024-09-09`. Discover the
products through Neo4j and return the paths, supporting passages and a
conditional assessment. Treat the disruption as hypothetical.

## Case A modelling decisions

Use one memory entity, `micron-hbm3e-24gb-8h`. Resolve a bare HBM3E
mention only when the passage identifies the variant in context. For R1,
flag for review that the production sentence names HBM3E generally and the
next sentence specifies the variant for planned GPU use.

Use only the shared claim types `PRODUCES`, `COMPONENT_OF`, `USES` and
`OFFERS`. Keep extra descriptive details in the cited passages. Planned
component use alone cannot establish a direct supplier agreement.

**Minimal deterministic baseline.** Match names, collect connecting paths
and immediate neighbours, expand once through shared passages and resolve
all references. Keep original direction and statuses. The answer model
interprets the evidence. Avoid a required intent classifier, weighted
ranking and top-k pruning. A later agent can call the same read-only tools.

**Evidence policy from [the specification](../docs/04-spec.md#4-retrieval-and-answer-generation).**
Cite the source for each claim. Explain the
assumptions connecting claims in the answer. Keep inferred business impacts
out of the source graph. A planned component alone cannot prove that AWS
received GPUs containing that supplier’s memory.

## Retrieval fixture v0.2 · Controlled datasets and external evidence

Prepare the graph and JSON for each analysis date together. Retrieve every
linked passage in that dataset, including historical disclosures. Preserve
status changes, publication dates and original wording for LLM reasoning.
Remove `effective_on` from the contract. Never infer delivery from a plan
or use the publication date as the date an event took effect.

## Implementation sequence

### January delivery order

Target dates follow the revised schedule on `main` and the v0.2 draft.
The v0.1 plan on this branch still lists 3 January. Aim for a working
local answer then, with two days left for joint integration.

| Target | Deliverable | Proof before moving on |
| --- | --- | --- |
| Done locally | [1A/B · Original fixture](milestones/01-temporary-graph.md) and [1C · v0.2 migration](milestones/01c-evidence-migration.md) | Both local snapshots verified. A's import still pending. |
| 31 Dec · local complete | [2 · Question and session](milestones/02-question.md) | Resolve explicit names on both dates without supplying intermediate products. |
| 1 Jan · local complete | [3 · Paths and neighbours](milestones/03-paths.md) | Discover both AWS branches, the earlier partial path and a broken link. |
| 2 Jan · local complete | [4 · Evidence and inspectable CLI](milestones/04-context.md) | One command returns reviewable paths, context and all linked citations. |
| 3 Jan · local complete | [5 · Cited answers](milestones/05-answers.md) | Generate a conditional answer and verify citations. Preserve evidence-only mode. |
| 4–5 Jan | [Joint run with A](milestones/05-answers.md#joint-run-by-5-january) | Run from saved documents to answer on A's unchanged export and graph. |
| 6–8 Jan | [6 · Diagnose and evaluate](milestones/06-evaluation.md) | Freeze outputs for four cases and one diagnostic. Report results separately by dataset. |
| 9–11 Jan | [Presentation and backup](milestones/06-evaluation.md#presentation-and-backup) | Rehearse both dates, open citations and prepare a labelled fallback. |
| After baseline | [7 · Optional agent and comparison](milestones/07-agent.md) | Reuse the same tools. Evaluate against frozen inputs before drawing conclusions. |

### What can proceed in parallel

- B can build milestones 2–5 against the local fixture. Use DeepSeek V4.1
  Flash via OpenRouter for [answer generation](milestones/05-answers.md).
  Only live answer generation needs `OPENROUTER_API_KEY`. Keep retrieval
  and default tests independent of model access.
- A and B coordinate the run interface and PM review now. Once agreed,
  validate one claim from A against its passage before the full joint run.
  Keep schema changes on the coordinated branch and module edits local.
- Ask PM-1 and PM-2 to prepare the evaluation rubric before seeing outputs.
  Use [the current cases](../shared/test_cases/expected_answer.json) for
  scoring only. Keep answer keys and fixture claims out of runtime prompts.
- If time is short, protect the dated question, path trace, checked citations,
  follow-ups and evaluation. Defer UI work, automatic intent classification,
  embeddings, custom ranking and agent orchestration.

### Proposed internal interfaces

These are implementation seams within retrieval. They add no requirements
to A's exchange. File names in the milestone checklists are suggestions.

| Step | Input | Output |
| --- | --- | --- |
| Select run | Exact cutoff and configured dataset | Verified graph reader, paired evidence store and dataset identity, or an error |
| Resolve | Question, registry, same-run session | Explicit mentions, grouped endpoints, inherited context and ambiguities |
| Traverse | Resolved IDs and graph reader | Ordered complete and partial paths, adjacent claims and stop reasons |
| Assemble | Paths, claim records and evidence store | Distinct claims, citations, source text and separate comparison evidence |
| Answer | Question and validated context | Assessment, cited path, assumptions, gaps and machine-checkable references |
| Evaluate | Saved output and independently reviewed labels | Per-case findings with error owner and evidence |

Each builder should add tests, run the suites below, update the relevant
checklist and log the first remaining gap. Never mark a fixture pass as
successful automatic ingestion.

## Verification log

**1 Jan 2027 · Local milestones 2–5** — 49 retrieval tests passed separately
on each prepared date (43 offline plus six live) and five shared contract
checks passed. Restored the full snapshot. Live DeepSeek answers were
checked separately for both dates, two follow-ups and the missing-link copy.
See [observations and limitations](plan_logs.md#1-january-2027--local-question-to-answer-implementation).
The joint ingestion run, PM validation and formal evaluation are outstanding.

**31 Dec 2026 · Answer model** — Confirmed the OpenRouter model ID in
the catalog. No API call or model evaluation was performed.

**31 Dec 2026 · Roadmap** — 24 offline retrieval tests, five current
contract checks and 19 isolated v0.2 draft checks passed. Four opt-in live
tests skipped. An offline planning experiment on the provisional fixture
is described in the [decision log](plan_logs.md). Milestones 2–7 remain unimplemented.

**31 Dec 2026 · Contract review** — The isolated v0.2 draft passed 19 offline
checks. The current branch passed 24 offline retrieval tests and five v0.1
contract checks. Four live tests were skipped. No joint import was run.

**31 Dec 2026 · Decision log** — Recorded the local migration results and
pending team decisions. All 24 offline retrieval tests and five shared checks
passed. Four live checks were skipped for this documentation update.

**31 Dec 2026 · Phase 1C.3, retrieval only** — Loaded two separate local
graphs. All 28 tests passed on each, including rejection of the other
snapshot. D1 only has 5 nodes, 4 edges and 2 references. D1 plus D2 has
17 nodes, 14 edges and 10 references. Both H200 paths and the separate
H100 comparison passed. The v0.1 contract suite passed 5 checks and the
isolated draft passed 15. The original volume is stopped and preserved.

**31 Dec 2026 · Migration planning** — Current CLI validation, 19 offline
retrieval tests and five shared checks passed. Docker was unavailable for
the five live tests. An in-memory projection found no four-field identity
collisions. The earlier dataset has two claims and two citation links.
The later one has seven claims and ten links. No graph was migrated.

**30 Dec 2026 · Browser routing** — The base service advertised
`localhost:7687` despite publishing Bolt on port 7689. The retrieval
override now advertises `localhost:7689`. Verified HTTP discovery, routed
access to `system` and `neo4j`, all 24 retrieval tests and five shared
checks after recreating the container with its existing data volume.

**30 Dec 2026 · Phase 1B** — Loaded 24 nodes and 29 edges into the empty
retrieval instance. Verified all 10 evidence links against the input and
matched all five passages to the two announcements after normalizing web
formatting. For example, `r-micron-hbm3e-24gb-8h-component-of-nvidia-h200-planned`
links to `D1-p1`, the opening paragraph of Micron's 26 February 2024 release.
The claim is planned and has no effective date.

With citations filtered through 9 September, Neo4j returned both H200 paths
to AWS via P5e and P5en. The P5/H100 comparison was separate. On 8 September,
only the two Micron claims qualified. Omitting the component claim in a
copy broke both paths and retained production evidence. A simulated future
citation left earlier support intact. These are fixture checks, with no
question interpretation yet. All 24 retrieval tests (including five live)
and five shared contract tests passed.

**30 Dec 2026 · Phase 1A** — The [offline validator](src/dataset.py) accepted
10 entities, two documents, five passages and seven claims with 10 evidence
links. A fresh-context extraction matched all seven sample claim tuples and
added citations to R3 and R7. The [milestone review](milestones/01-temporary-graph.md#extraction-review)
records the exact Micron passage and open modelling questions. Live graph
checks are in Phase 1B.

All 17 retrieval unit tests, five shared contract checks and CLI validation
passed using Python 3.9.6. Running the validator from outside the repository
also passed.

**30 Dec 2026** — Moved the detailed checklist into `milestones/` and
limited graph verification to one local load. Local Markdown file links
passed. All five contract tests passed. No retrieval tests exist yet.

**30 Dec 2026** — Milestone 1 planning. Validated the ten entities, two
documents and five passages with an empty claim array. Passage IDs and
document links match the manifest. Compose configuration passed using a
placeholder password. Claim extraction and live database checks are pending.

**30 Dec 2026** — Captured one Micron paragraph from the rendered investor
release and four AWS paragraphs from the article HTML. All five passed
passage schema and manifest ID checks. The AWS comparison and configuration
are separate paragraphs. The preview explicitly identifies the planned GPU.

**30 Dec 2026** — Five shared contract tests passed. Retrieval discovery
found zero tests. An offline draft-data traversal reached both AWS paths
on 9 September, stopped at H200 on 8 September and stopped at memory when
the component claim was omitted. Live Neo4j and citations remain unverified.

From the repository root, follow the [module environment setup](README.md#validate-the-temporary-dataset), then run

```sh
.venv/bin/python -m unittest discover -s retrieval/tests -v
.venv/bin/python -m unittest discover -s integration/tests -v
```
