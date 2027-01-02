# Retrieval decision log

Use this file to prepare the presentation and explain why the design changed.
The [roadmap](PLAN.md) tracks upcoming work. Its [verification log](PLAN.md#verification-log)
records test runs. The entries below summarise the decisions behind them.

## Case A demonstration

> If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?

1. **Show the evidence available on 8 September 2024.** Micron reported
   volume production of HBM3E and planned use of its 24GB 8H variant in
   NVIDIA H200 GPUs. The selected evidence stops at H200.
2. **Switch to 9 September.** The AWS announcement connects H200 to the
   available P5e and the upcoming P5en. If the disruption constrains H200
   supply, it could delay P5e expansion or the P5en launch.
3. **Show the limits of the conclusion.** P5 uses H100. The evidence cannot
   establish equal exposure across AWS, Micron's share of supply or a
   financial loss. Open [the five passages](data/passages.md) to show why.

The local question-to-answer CLI has been exercised on B's temporary data.
A's automatic import still requires separate verification.

| Recorded local run | Nodes | Edges | Claim-to-passage references |
| --- | ---: | ---: | ---: |
| v0.1 · 9 September | 24 | 29 | 10 |
| v0.2 · 9 September | 17 | 14 | 10 |
| v0.2 · 8 September | 5 | 4 | 2 |

Only the two 9 September rows compare storage designs on the same evidence.
The smaller graph reflects a change in where evidence lives. No latency,
storage-cost or retrieval-accuracy improvement was measured.

See [run results](PLAN.md#verification-log) and [snapshot switching instructions](README.md#switch-snapshots-or-roll-back).

## 1 January 2027 · Local question-to-answer implementation

**Implemented on feature/retrieval-answers.** Resolve explicit names first.
Batch read-only graph exploration by frontier. Preserve all bounded paths,
then expand one step through shared evidence. A comparison fallback checks
other paragraphs in the same source for both instance mentions when the
importer cites only the configuration. Full graph verification on each
query suits this small fixture. Larger graphs will need a cheaper agreed
identity check. No shared run format has been adopted by this code.

**Observed live.** The earlier answer cited only D1 and stopped at H200.
The first full-date response was incomplete and was rejected. After raising
the output limit from 2,400 to 6,000 tokens and lowering reasoning effort,
the development question and both follow-ups returned valid references.
The model distinguished available and announced offerings, declined an
AWS-wide inference and gave no loss estimate. On an in-memory copy without
the component claim, it reported that missing step despite the shared
paragraph. These calls used public fixture data and the selected OpenRouter
model. They are development checks, not a controlled accuracy evaluation.

**Limit.** Citation validation does not verify semantic entailment. A live
answer attributed family-level production to the precise 24GB variant more
confidently than the passage warrants. Retain the PM-1 review item and score
this separately. Review whether the narrative explicitly addresses capacity
expansion and launch delays before presentation.

## 31 December 2026 · Question-answering model

**Selected, pending live validation.** Use DeepSeek V4.1 Flash via OpenRouter
(`deepseek/deepseek-v4.1-flash`) for [Milestone 5](milestones/05-answers.md).
Keep the same answering model across retrieval comparisons so a model change
does not confound the results. This decision leaves the optional agent's
exploration model open.

## 31 December 2026 · Minimal retrieval baseline

**Decision for the next build.** Start with deterministic alias resolution,
bounded search, anchor neighbours and a single shared-passage expansion.
Let the LLM assess the dated evidence. This supersedes the earlier proposal
to classify intent and rank every path. The current two documents offer
little basis for fitting weights. Expose the same functions later as
read-only agent tools if evaluation warrants more exploration.

**Offline planning experiment.** Starting with resolved Micron and AWS
IDs, an in-memory traversal over the local records found both four-hop
chains on 9 September. Together with immediate neighbours they returned
six distinct claims, nine references and all five paragraphs. One expansion
through shared passages returned seven claims and ten references, still
five paragraphs. The P5/H100 comparison became an explicit claim. We did
not measure an improvement in answer quality.

On 8 September the source chain ended at H200. Omitting the component
claim in a full-date copy ended it at memory. In that copy, the surviving
production passage still mentions H200. A model may reconstruct the
missing step from the wording. Check claim IDs and continuity before
accepting a path. Show this distinction in the demonstration.

This was a planning probe with known anchors. The natural-language
pipeline, graph-backed search and joint evaluation are still pending.
See [the build order](PLAN.md#implementation-sequence) and
[the measurement plan](milestones/06-evaluation.md).

## 31 December 2026 · Developer agreement for January

**A and B agree on the architecture, pending PM confirmation and technical
review.** Developer A accepted controlled datasets and removal of
`effective_on` after discussing disclosure time and relationship validity.
The earlier entries explain the alternatives. The demo compares information
available at two prepared dates. Dynamic filtering and validity intervals
remain future work.

A will export the four arrays to `integration/runs/<run-id>/exchange.json`.
The importer and evidence loader will consume the same dataset. Keep a
separate `run.json` for the horizon and dataset version. A will assign
deterministic IDs, merge evidence for identical four-field claims, keep
status changes separate and flag conflicts. Use isolated graphs and fresh
conversation context for the two dates.

**Open questions.** The run record schema, writer, graph verification method,
failure handling, preparation stage, reviewed passage location and format,
and exact ID naming rule still need agreement. The five excerpts remain
provisional until PM-1 verifies them. The earlier proposal for a checksum
and full graph comparison is one option.

**Review finding.** A valid document ID alone did not prevent an AWS
paragraph from being attributed to Micron in an offline test. The draft
now checks known passage parents against the manifest and checks source
coverage for each Case A date. These are offline tests of the proposed
contract. Joint pipeline verification remains outstanding.

## 31 December 2026 · What does an analysis date mean?

**Local v0.2 decision, shared adoption pending.** Prepare a graph and JSON
dataset together for each evaluation date. Retrieve every linked passage in
the selected dataset. Retain older disclosures and include their publication
dates and original wording in the evidence supplied for reasoning.

Developer A recommended filtering each citation by publication date at query
time. That would support arbitrary dates on one graph. The January prototype
uses two prepared datasets to make the evidence available to each run easy
to inspect. This moves the cutoff to dataset preparation. A missing date or
mismatched graph and file must be reported before answering.

**Question for the presentation:** If a December disclosure says a supplier
relationship ended in October, was it active in November? The disclosure
can help answer that retrospective question. An investor reconstructing
what was known in November could not use it. The two Case A runs test what
was known at each date. They do not establish when every relationship held.

**Revisit** dynamic publication filtering if users need arbitrary historical
dates. Compare its output with controlled datasets for the same dates.

## 31 December 2026 · Why remove effective_on?

**Local v0.2 decision, shared adoption pending.** All seven original claims
had null effective dates. Micron's forecast shipping quarter does not give
an exact date when its memory entered a GPU. Keep status, disclosure date
and original wording. Never turn a plan into a confirmed delivery.

Developer A preferred keeping a nullable date for explicitly dated events.
The local design merges evidence by subject, type, object and status. It
preserves different statuses but may merge distinct periods with the same
status. Revisit validity intervals and date precision if recurring business
relationships become part of evaluation.

## 31 December 2026 · Why move passages out of Neo4j?

**Implemented locally.** Both developers supported keeping claims in Neo4j
and looking up evidence by ID. The graph retains SUBJECT and OBJECT edges.
Each claim carries its supporting passage IDs. Python dictionaries resolve
the text, locator and source from JSON. P5e's H200 claim, for example,
resolves to three passages from one AWS announcement. These corroborate the
wording within one source and do not count as three independent sources.

The trade-off is that graph data alone cannot establish citation integrity.
The two modules must use the same exchange version. The proposed joint
handoff uses `exchange.json` and a separate run record. The local fixture
currently assembles its data from files. Joint export verification is pending.
See the [migration plan](milestones/01c-evidence-migration.md) and
[evidence store](src/evidence_store.py).

**Revisit** lightweight passage metadata in Neo4j if measured lookup costs
or provenance queries justify the additional nodes.

## 30 December 2026 · What the first graph taught us

**Observed.** A one-time AI extraction yielded seven provisional claims from
two announcements and five passages. They matched the seven draft claim
tuples and added three supporting references. Agreement with draft examples
does not measure extraction accuracy. PM-1 still needs to review the exact
memory variant attributed to volume production.

**Design implication.** A traversal restricted to H200 misses the P5/H100
comparison. Collect comparison evidence separately. Rank for question intent
after retrieval so that a planned link cannot disappear from an impact
assessment. Test this when implementing question interpretation.

**Diagnostic.** Omitting the memory-to-GPU claim in a test copy broke both
AWS paths while preserving the production claim and its shared paragraph.
This is a useful demo of what happens when a critical link is missing.
See [extraction review and checks](milestones/01-temporary-graph.md#extraction-review).

## Adding entries

Add new dated entries above the existing history. Keep earlier decisions
visible and link to any later decision that supersedes them. Include the
question, options considered, rationale, implementation status, supporting
test or source, limitation and what would justify revisiting the decision.
Refresh the demonstration summary when verified results change.
