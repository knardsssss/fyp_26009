# Retrieval development plan

**Stage 1 · 30 December 2026 · Developer B · dev-retrieval**

## Next builder handoff

Continue task 1 with the [five extracted paragraphs](data/passages.md).
Use [passage records](data/passages.json) and the documents array in the
[source manifest](../shared/documents/manifest.json) to build the temporary
graph. Extract claims independently. Passage IDs still need team confirmation.
These excerpts are separate from the shared snapshots and reviewed labels.

Read the [team plan](../docs/01-plan.md), [workflow](../docs/04-spec.md)
and [graph contract](../shared/schema/graph_schema.md) with its linked JSON.
Check both modules and recent changes before implementing the interface.
Work inside `retrieval/`. Report mismatches to the owner with the field,
expected value, observed value and a reproducing example. Coordinate any
contract changes with both developers and PM owners.

After each work session, update this handoff, tick completed tasks and record
the checks run. Keep proposed design choices editable and record why they change.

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

## Decision · Keep historical evidence

Keep the full history in the graph. Apply no age limit or latest-only rule.
For a dated question, include every supporting passage published on or before
the cutoff. Check each citation separately. A claim remains eligible if at
least one citation qualifies. This keeps the February Micron announcement
available in September while preventing later disclosures from leaking into
earlier answers.

Keep publication dates separate from effective dates. Preserve unknown
`effective_on` values as null. Show older statuses as history when a later
disclosure changes them. Never infer delivery from a plan or current use
from a future effective date. Surface unresolved conflicts for review.

## Implementation sequence

Proposed starting stack: Python, the Neo4j driver and parameterised Cypher.
Keep the temporary loader separate from the read-only query code so Stage 2
can use Developer A’s unmodified import by changing the connection.

1. [ ] **Build a disposable graph.** Follow the [setup](../README.md#local-neo4j-instances)
   for `retrieval-dev` only (`bolt://localhost:7689`). Use the two official
   sources to prepare an independent temporary dataset with shared IDs,
   exact passage text and locators. Confirm provisional IDs with the team.
   Validate against the schema and relationship types. Load twice and
   verify stable counts and a claim-to-passage-to-document lookup. Keep
   temporary data separate from reviewed labels and A’s output.
2. [ ] **Resolve the question.** Match the longest whole names or aliases,
   ignoring case and extra whitespace. Reject ambiguous matches. Identify
   Micron as the source and AWS as the target, keeping Amazon distinct.
3. [ ] **Retrieve paths and evidence.** Traverse claim nodes via SUBJECT
   and OBJECT. Follow PRODUCES and COMPONENT_OF forward, then USES and
   OFFERS backwards. Apply the publication cutoff at each step. Retain
   partial paths for missing-link explanations. Query the comparison
   passage separately because P5’s H100 lies outside the H200 path.
4. [ ] **Return an inspectable result.** Include claim IDs, endpoints,
   statuses, effective dates and eligible citations with passage ID, text,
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
| One claim with earlier and later citations | Keep the claim and return only eligible citations. |
| Remove the memory-to-GPU claim on a copy | Preserve the shared Micron passage and production claim. Identify the missing link without guessing the GPU. |
| Scope and financial follow-ups | Run each from a separate copy of the original conversation. Contrast P5 and P5e. Explain why the evidence cannot establish AWS-wide exposure or a loss estimate. |

Use the [acceptance file](../shared/test_cases/expected_answer.json) for
scoring only. Sample IDs may differ from real imports. Match claim semantics
and verify citations without hard-coding IDs or product names in queries.

## Verification log

**30 Dec 2026** — Captured one Micron paragraph from the rendered investor
release and four AWS paragraphs from the article HTML. All five passed
passage schema and manifest ID checks. The AWS comparison and configuration
are separate paragraphs. The preview explicitly identifies the planned GPU.

**30 Dec 2026** — Five shared contract tests passed. Retrieval discovery
found zero tests. An offline draft-data traversal reached both AWS paths
on 9 September, stopped at H200 on 8 September and stopped at memory when
the component claim was omitted. Live Neo4j and citations remain unverified.

From the repository root, follow the [test environment setup](../README.md#offline-contract-checks), then run

```sh
.venv/bin/python -m unittest discover -s retrieval/tests -v
.venv/bin/python -m unittest discover -s integration/tests -v
```
