# 7 · Optional agent and final-report comparison

**After a measured deterministic baseline** · [Roadmap](../PLAN.md)

Research question for the final report: does an LLM choosing additional
graph searches recover useful evidence or improve grounded answers enough
to justify added latency, cost and variability?

## Build only when the benchmark is ready

- [ ] Obtain independent documents and held-out questions with reviewed
  evidence. Include disconnected comparisons, misleading shared passages,
  long paths, competing statuses and unanswerable cases. Separate tuning
  and held-out sets by scenario or document family. Freeze the deterministic
  baseline and judge rubric before testing. Agree on a model and cost limit.
- [ ] Wrap the existing name resolver, neighbourhood search, path search,
  shared-passage expansion and citation lookup as typed read-only tools.
  Bind each call to the selected run. Validate arguments and returned IDs.
  Allow no model-written Cypher, arbitrary file access or switching horizons.
- [ ] First test an agent that starts from the deterministic result and
  requests additional searches. Preserve all baseline evidence. Log tool
  names, arguments, returned IDs, elapsed time and stop reasons. Stop on
  sufficient support, repeated calls with no new evidence, errors or a
  configured call, time or token limit. Return partial evidence and gaps.
  Reuse the same answer renderer and citation checks.
- [ ] Test malformed calls, cycles, instructions in evidence, unknown IDs,
  budget exhaustion and an unavailable provider. Never present an exhausted
  search as proof that a relationship cannot exist.

## Comparison design

| Arm | What it tests |
| --- | --- |
| All selected text, if it fits | Whether retrieval is needed for small datasets |
| Text retrieval over the same passages | Whether explicit graph structure helps relative to text search |
| Deterministic graph retrieval | Coverage, path transparency and repeatability |
| Deterministic retrieval plus agent | Incremental value of adaptive exploration |

Use the same model, answer instructions, disclosure horizon, evaluation
questions and source material wherever possible. Match evidence budgets
across arms and report truncation. Use a common passage-level measure for
text and graph arms. Score structured paths only where the system returns
them. Report errors, answer quality, cost, latency and variability across
repeated runs. Select limits on development examples and record every
choice. Compare the added benefit with total tool and model cost.

Keep the deterministic baseline as the default unless independent results
support changing it. If resources are limited, prioritise the text versus
graph comparison and report the agent as future work.
