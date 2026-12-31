# 3 · Discover paths and preserve missing links

**Target 1 January** · [Roadmap](../PLAN.md) · Requires [question resolution](02-question.md)

Build `src/graph_reader.py`, `src/traversal.py` and matching tests. Keep
the existing [fixed fixture query](../tests/test_graph.py) as a regression
check. The new route must work with changed IDs and unrelated graph branches.

## One read-only interface

- [x] Expose `neighbours(entity_ids)` and `claims_for_passages(passage_ids)`.
  Use parameterised, read-only Cypher, batching each frontier. Only return
  complete claim records with endpoints checked against their edges.
  One logical hop crosses a claim node via SUBJECT and OBJECT.
- [x] Each step records start ID, claim ID, end ID and traversal direction.
  Keep the stored subject, object, type, status and support intact. Use an
  in-memory reader over equivalent test records for fast unit tests.
- [x] Keep the local session restricted to `retrieval-dev`. Factor shared
  read-only verification out of the seed module if useful. The later
  integration reader must never call the seeder or write to A's graph.

## Minimal search

1. Start from source IDs and explore both directions by breadth-first
   search. For unassigned roles, consider each distinct unordered pair once.
   Collect immediate neighbours of explicit anchors separately. For a
   single anchor return the neighbourhood even without a destination.
2. Carry visited entity IDs **per path** to prevent cycles. Cache adjacency
   by entity within the verified run. A global visited flag would discard
   paths that converge on the same GPU or provider.
3. Stop each path at its target, a dead end or the configured depth.
   Start with four logical hops because Case A spans four business claims.
   Collect every simple path up to that bound. Keep partial paths with
   stop reasons even when another branch reaches its target. Distinguish
   depth exhaustion from a proven absence. This small-graph strategy can
   grow rapidly with branching. Record expansions and revisit after testing.
4. Deduplicate by ordered claim IDs and orientation. Sort deterministically.
   Recognise the Case A dependency sequence as forward PRODUCES and
   COMPONENT_OF, then reverse USES and OFFERS. Preserve other connections
   separately. Graph connectivity alone cannot establish impact.

## Exit tests

- [x] On the full fixture find two four-hop paths from Micron to AWS
  without product IDs in the call. Check all six distinct path claims,
  their statuses and original directions. The H100 claim is off-path.
- [x] On D1 alone keep the partial chain to H200 even with AWS absent.
  In a copied dataset missing the component claim, stop at memory. Never
  join a provider-side fragment to the source across a missing claim.
- [x] Test cycles, a longer alternative alongside a shorter path, parallel
  statuses, an isolate and a synthetic five-hop path. A three-hop search
  should report the bound on Case A. A four-hop search should connect it.
- [x] Verify identical path sets on shuffled inputs and changed claim IDs
  using semantic tuples for comparison. Check both live snapshots separately
  with the [switching procedure](../README.md#switch-snapshots-or-roll-back).

Pass path steps, endpoint neighbours, partials, claim records and diagnostics
to [Milestone 4](04-context.md). Keep all status variants. No top-k limit.
