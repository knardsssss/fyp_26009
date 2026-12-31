# Retrieval development plan

**Stage 2 · 31 December 2026 · Developer B · dev-retrieval**

See the [decision log and presentation notes](plan_logs.md) for design
trade-offs, demonstration results and open questions.

## Next builder handoff

Developer B's [v0.2 fixture migration](milestones/01c-evidence-migration.md)
is complete. Start Milestone 2 with entity matching. The 9 September
graph runs under Compose project `fyp-26009-v02`. See [setup and rollback](README.md#load-and-inspect-the-temporary-graph).
The temporary schema is pinned to the isolated v0.2 draft. Coordinate
shared adoption, A's migration and joint verification separately.
Both developers support the January architecture, subject to PM confirmation
and technical review. See the [agreement log](plan_logs.md) before implementing
the proposed run interface. The seven implementation details are still open.
Keep company recognition independent of active graph endpoints so the
D1-only run can recognise AWS even without a supported AWS path.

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

## Stage 1 goal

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

**Question intent and recall.** Collect all eligible Case A paths, partial
paths and comparison evidence before ranking. Preserve every status and
supporting citation. Use intent only to order results and guide emphasis.
Avoid top-k truncation for this small graph. For unclear intent, keep the
baseline order. Highlight plans and announcements for prospects. For impact,
explain both expansion of existing capacity and risks to future launches.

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

Proposed starting stack: Python, the Neo4j driver and parameterised Cypher.
Keep the temporary loader separate from the read-only query code so Stage 2
can use Developer A’s unmodified import by changing the connection.

1. [x] **[Build a disposable graph](milestones/01-temporary-graph.md).**
   Loaded the provisional claims and verified paths and citations in
   `retrieval-dev`. Developer A owns pipeline reproducibility.
   - [x] **[Migrate the temporary evidence model](milestones/01c-evidence-migration.md).**
     Verified both local snapshots. Joint integration remains pending.
2. [ ] **Resolve the question.** Match the longest whole names or aliases,
   ignoring case and extra whitespace. Reject ambiguous matches. Identify
   Micron as the source and AWS as the target, keeping Amazon distinct.
3. [ ] **Retrieve paths and evidence.** Traverse claim nodes via SUBJECT
   and OBJECT. Follow PRODUCES and COMPONENT_OF forward, then USES and
   OFFERS backwards. Resolve all passage IDs through the JSON store. Retain
   partial paths for missing-link explanations. Query the comparison
   passage separately because P5’s H100 lies outside the H200 path.
4. [ ] **Return an inspectable result.** Include claim IDs, endpoints,
   statuses and all linked citations with passage ID, text,
   locator, document ID, publication date and URL. Test this result before
   adding an LLM. Generate the assessment, conditions and unknowns from
   retrieved evidence alone. Keep answer keys out of the application.
5. [ ] **Verify and document.** Automate the cases below under `tests/`.
   Add working setup, load and query commands to the module README. Open
   both source links and check the cited wording. Record remaining gaps.

## Checks for the builder

| Case | Expected observation |
| --- | --- |
| Intent ranking | With the same entities and cutoff, compare prospect, impact and unclear intent against unranked retrieval. Assert identical sets of paths, claim IDs and eligible citations through answer context assembly. Check both H200 paths and the H100 comparison independently on 9 September. |
| 9 Sep 2024 | February evidence survives. Both documents support paths through planned HBM3E use in H200. Explain possible P5e expansion and P5en launch delays only if H200 supply is constrained. |
| 8 Sep 2024, fresh session | Retain the Micron path through H200. Exclude the AWS announcement and explain the missing AWS link. |
| One claim with earlier and later citations | Prepare two datasets and return every citation in each one. |
| Remove the memory-to-GPU claim on a copy | Preserve the shared Micron passage and production claim. Identify the missing link without guessing the GPU. |
| Scope and financial follow-ups | Run each from a separate copy of the original conversation. Contrast P5 and P5e. Explain why the evidence cannot establish AWS-wide exposure or a loss estimate. |

Use the [acceptance file](../shared/test_cases/expected_answer.json) for
scoring only. Sample IDs may differ from real imports. Match claim semantics
and verify citations without hard-coding IDs or product names in queries.

## Verification log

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
