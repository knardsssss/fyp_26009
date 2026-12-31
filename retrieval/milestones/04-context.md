# 4 · Assemble evidence and ship the first query command

**Target 2 January** · [Roadmap](../PLAN.md) · Requires [path discovery](03-paths.md)

Build `src/context.py`, `src/query.py` and their tests. Deliver the following
**planned command** before adding a model. It should work with no API key.

```sh
.venv/bin/python -m retrieval.src.query --cutoff 2024-09-09 \
  --question "If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?" \
  --evidence-only
```

## Assembly order

- [ ] Verify the exact graph and exchange pair before making any inference.
  Start with the already prepared local fixture and its active instance.
  A wrong date, wrong graph, missing reference or stale claim is an error.
  No connection between correctly loaded endpoints is a valid partial result.
- [ ] Collect claim IDs from complete paths, partial paths and immediate
  anchor neighbours. Take the union of those claims' passage IDs once.
  Find other claims in the same graph whose support overlaps this set.
  Record the shared passage ID for each added claim. Keep these claims
  separate from dependency paths. Never expand recursively or invent an edge.
- [ ] Check the comparison independently. If A cites only configuration
  for a device, overlap alone can miss a comparison. In source documents
  already supporting a USES step, find passages naming the path instance
  and another registered instance by whole alias. Look up claims citing
  those passages. Label this fallback separately. A text mention cannot
  create a claim. Test by keeping only D2-config on P5e USES H200 and
  verifying that P5 USES H100 is still found via D2-compare.
- [ ] Reuse [EvidenceStore.resolve](../src/evidence_store.py) on each
  selected graph claim. Keep every linked passage even for comparison claims.
  Keep all statuses and original text. Do not filter citations at query time.
  Use ID maps to store text and document metadata once. Preserve the
  many-to-many links. Two paragraphs from D2 are one publisher disclosure.
- [ ] Return question, cutoff, dataset identity, resolved mentions, paths,
  partials, comparison reasons, claim map, passage map, document map and
  diagnostics as stable JSON. Include a claim's endpoints, type, status and
  evidence IDs. Keep text, locator, publisher, URL and publication date.
  Do not pass the whole exchange, scoring keys or diagnostics to the LLM.
- [ ] Send errors to stderr with a nonzero exit code. Keep stdout parseable.
  Distinguish clarification, partial evidence, no path and data failure.
  Cache only within the selected run. Document actual commands after testing.

## Acceptance on B's fixture

| Run | Check |
| --- | --- |
| 9 September, before expansion | Two dependency paths, six claims, nine claim–passage pairs and five distinct passages. |
| 9 September, after expansion | Add P5/H100 through D2-compare. Seven claims, ten pairs, still five passages. No new dependency path. |
| 8 September, clean session | Two Micron claims, one shared passage, one document. No D2 text, product hints or cached later answer. |
| Missing component in a copy | Preserve production and its shared passage. Text may still mention H200. Flag the missing graph claim and forbid an inferred bridge. |
| Different support in A's output | Report observed links. Do not hardcode the comparison ID. If comparison text is available without a corresponding claim, mark the extraction gap. |

Add an unrelated synthetic branch to ensure the application does not simply
return the whole graph. Verify no claim disappears when intent wording changes
for identical resolved endpoints. Hand the JSON to [Milestone 5](05-answers.md).
