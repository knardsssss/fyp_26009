# 2 · Turn a question into graph starting points

**Next build · Offline · Target 31 December** · [Roadmap](../PLAN.md)

Start with `src/question.py` and `tests/test_question.py`. Keep the matcher
pure Python. It should run without Neo4j, a model key or a final run manifest.

## First working example

> If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?

For both prepared dates expect these **internal** results. Only the question
and cutoff come from the caller.

```json
{
  "mentions": ["micron", "amazon", "aws"],
  "source_ids": ["micron"],
  "target_ids": ["aws"],
  "context_ids": ["amazon"],
  "hypothetical": true,
  "ambiguous": []
}
```

This example is a test oracle. Resolve names from the [registry](../../shared/aliases/entity_aliases.json).
Only graph exploration may supply unmentioned products.

## Implementation checklist

- [x] Write the example as a failing test. Index names and aliases by
  case-folded, whitespace-normalised text. Map a spelling to a set of IDs.
  Match whole mentions, use the longest overlapping match and keep original
  text spans. Treat apostrophes and punctuation as boundaries.
- [x] Recognise companies independently of graph membership. On 8 September
  AWS is recognisable but disconnected. Never attach later claims or dump
  the full registry into the prompt. Leave a bare HBM3E variant unresolved.
- [x] Use simple, documented role cues for scenarios such as “if X … affect
  Y” and “how would Y be affected by X”. For a possessive company before a
  named service, keep the owner as context. Preserve the user's event text.
  When roles are uncertain, search all distinct resolved pairs without
  asserting causality. A single entity requests its immediate neighbourhood.
- [x] Return a clarification for competing IDs or no usable entities.
  Keep unresolved spans for review. Do not ask the LLM to guess a missing ID.
- [x] Keep explicit mentions separate from inherited source, target and
  event. Support the scope and finance follow-ups in independent copies
  of the original session. Clear state on a different run or date. Never
  derive entities from an unverified generated answer.

## Exit tests

| Input variation | Required behaviour |
| --- | --- |
| “Amazon Web Services”, mixed case and repeated spaces | Resolve AWS once without a separate Amazon match inside it. |
| “Amazon’s AWS” and “Amazon” alone | Preserve the distinction. Amazon alone cannot silently become AWS. |
| P5, P5e, P5en, H100, H200 | Five distinct IDs with no prefix collisions. |
| Two aliases mapped to the same spelling in a synthetic registry | Return ambiguity, independent of registry order. |
| Replace company names and IDs in a toy registry | Same parsing behaviour without literal Case A checks. |
| Unknown company, bare memory type, unsupported date | Report the appropriate ambiguity, missing entity or unavailable run. |
| Same question with 8 and 9 September snapshots | Identical explicit companies. Only the graph determines reachability. |

Finish with an offline example and test command in the module README.
Pass the resolved IDs to [Milestone 3](03-paths.md). A full intent taxonomy
or provider-specific question parser can wait for measured failures.
