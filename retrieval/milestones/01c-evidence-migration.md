# Milestone 1C · Move evidence to JSON

**31 December 2026 · Stage 2 · B’s temporary fixture migrated, shared adoption pending**

The team still uses the [v0.1 contract](../../shared/schema/graph_schema.md).
This is the proposed v0.2 handoff for review. Keep the [original graph
checks](01-temporary-graph.md) as the v0.1 baseline.

## First decision · What A writes and B reads

Use one UTF-8 exchange file per dataset. Keep the existing four arrays
`entities`, `relationships`, `passages` and `documents`. This avoids a
separate file format for the evidence store. A supplies the file and loads
the graph from that same batch. B reads the two evidence arrays into Python
dictionaries keyed by `passage_id` and `document_id`. Read claims from Neo4j.

Proposed handoff location for a joint run is
`integration/runs/<run-id>/exchange.json`. Our side creates the ignored run
directory and supplies the destination to A's exporter. The run record
identifies the contract version, dataset date, source versions and matching
Neo4j instance. Keep this metadata outside the four-array exchange object.
Keep temporary, automatic and reviewed datasets separate.

| Item | v0.1 today | Proposed v0.2 |
| --- | --- | --- |
| Claim identity | Subject, type, object, status, effective date | Subject, type, object, status |
| `effective_on` | Required, sometimes null | Absent. Reject the old field even when null. |
| Neo4j | Company, Product, Relationship, Passage, Document | Company, Product and Relationship with SUBJECT and OBJECT edges |
| Evidence | SUPPORTED_BY and IN_DOCUMENT edges | Nonempty, unique `evidence_passage_ids` list on each claim. Resolve each passage's `document_id` in JSON. |
| Analysis date | Filter citations during retrieval | Select a prepared graph and JSON pair before retrieval. Return all linked evidence in that pair. |

Keep the four business types, statuses and entity IDs. Merge support for
identical tuples and preserve distinct statuses. Repeated periods with the
same status may collapse into one claim. Keep the wording and dates of all
disclosures so the reader can see the history. A publication date records
when the evidence became available. It does not establish when an event occurred.

**Example for A and the PMs.** For P5e USES H200, the temporary graph
currently has three outgoing evidence edges and no ID list. v0.2 should return
`["D2-launch", "D2-compare", "D2-config"]` on the claim, in any order.
Each ID resolves to its original text, locator and parent document. This is
a test of B's fixture. A's independent extraction may find different support.

## Order of work

### 1. Agree on the interface before changing producers or consumers

- [ ] Preserve the uncommitted Phase 1A/B work and local spec edits separately.
  Prepare shared changes against `dev`. Keep module work on its own branch.
- [ ] Confirm with A the export location, tuple identity, ID list and pairing
  of the exchange file with the graph. Ask PM-1 to check source IDs and
  historical claims, and PM-2 to confirm the schema and evaluation inputs.
- [ ] Recommend keeping `question` and `cutoff` as the two public inputs.
  The test harness uses the date to select a prepared dataset. If that
  date is unavailable, report it instead of silently using the latest graph.

### 2. Our side prepares one coordinated contract change on dev

| Files | Required change |
| --- | --- |
| `shared/schema/graph_schema.md`, `graph_schema.json` | Document the new graph projection, identity and evidence lookup. Remove the date property and requirement. Keep passage, document and publication-date validation. |
| `shared/test_cases/sample_relationships.json`, `docs/04-spec.md` | Update the seven sample records, embedded JSON, schema table, diagram, handoff and missing-link diagnostic together. |
| `integration/tests/test_contract.py` | Test absence of the old field, one ID list per claim, references, four-field uniqueness and both prepared datasets. Keep invalid calendar-date coverage on `published_on`. |
| `shared/test_cases/expected_answer.json`, `shared/documents/README.md`, `shared/labelled_data/README.md` | Review with the PMs. Preserve the expected conclusions and input fields. Clarify dataset selection and review rules where needed. |
| `docs/01-plan.md`, root `README.md` | Document responsibilities, paired run artifacts, setup and acceptance commands. Check the schedule difference between main and dev separately. |
| `docs/02-product.md`, `docs/03-cases.md` | Check date examples for consistency. Preserve the investor questions and expected outcomes. |

Keep `relationship_types.json`, aliases, manifest IDs and Docker ports
unchanged. Coordinate the integration edits with A. Publish the agreed
contract revision to both developers before switching their modules.

### 3. Adapt the two modules in parallel

**A · ingestion/ only** — Update extraction, validation, identity and importer
logic. Export the complete exchange file and store the ID lists in Neo4j.
Test repeated imports and stale references within ingestion. No edits to
shared files, integration or project docs are assigned to A.

**B · retrieval/ only**

- [x] Update `data/claims.json`, `src/dataset.py` and `tests/test_dataset.py`.
  Check for identity collisions before removing dates. Reject incompatible
  inputs explicitly. Retain all ten evidence references in the current fixture.
- [x] Add `src/evidence_store.py` and tests. Resolve each referenced passage
  and document, report missing or duplicate IDs and preserve claim-to-citation
  mappings even when several claims share a passage. Supply status, original
  text, locator, publisher, publication date and URL to the answer context.
- [x] Update `src/seed_graph.py` and `tests/test_graph.py`. Check every graph
  claim against the selected exchange file, including its evidence IDs.
  At startup reject a mismatched graph and file. Keep retrieval read-only.
- [x] Refresh `README.md`, `AGENTS.md` and the [roadmap](../PLAN.md).
  Use a fresh Compose project for v0.2 on the same retrieval ports after
  stopping the old service. Preserve its volume for rollback.

### 4. Verify the controlled datasets together

Our side prepares the evaluation runs under `integration/`. Select source
documents before extraction for each historical run. For B's frozen fixture,
prepare each copy offline by retaining allowed documents, their passages
and only the corresponding evidence IDs. Omit claims with no remaining
support. Ensure later facts cannot enter the earlier run via the graph,
JSON, cache or prior conversation. No per-query date filter is needed.

| Check | Expected observation |
| --- | --- |
| B's 9 September fixture | Both sources, 10 entities, 7 claims, **17 nodes, 14 edges**. Resolve all 10 references across 5 passages. Both AWS paths and the P5/H100 comparison survive. |
| 8 September fixture | D1 only. The two Micron claims share D1-p1. No AWS evidence, AWS path or later context. |
| Mixed-date evidence on a test copy | Earlier dataset retains the earlier citation. Later dataset retains both. Retrieval returns every linked passage in either run. |
| Remove the component claim on a copy | Production still resolves to D1-p1. Explain the missing GPU connection. |
| Broken handoff | Unknown passage, missing parent, wrong dataset or old schema produces a clear error before answer generation. |

Run the shared and module suites, then live graph checks. Record one
claim-to-source trace from A's unmodified import. Use B's graph counts only
for the provisional fixture. Keep the earlier graph until the new run passes.
