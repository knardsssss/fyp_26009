# Milestone 1 · Build the temporary Case A graph

**Owner** Developer B on `dev-retrieval` · **Status** Phase 1B complete, team review pending before integration

Build a temporary Neo4j graph for [retrieval development](../PLAN.md).
Developer B extracts claims once, loads the graph into `retrieval-dev` and
checks that the paths and citations are usable. Developer A owns automated
extraction, repeat imports and reproducibility of the ingestion pipeline.
Question interpretation, ranking and answer generation come later.

## 0. Inputs checked on 30 December 2026

| Input | What to use | Check |
| --- | --- | --- |
| [Entity registry](../../shared/aliases/entity_aliases.json) | All 4 companies and 6 products with aliases | Unique IDs across labels. Keep Amazon and AWS distinct. |
| [Manifest](../../shared/documents/manifest.json) | Only the two records in `documents` for import | Use passage targets to check IDs and parentage. |
| [Passages](../data/passages.json) | Five records with original text and locators | Cross-check against the [readable excerpts](../data/passages.md). IDs remain provisional. |
| [Contract](../../shared/schema/graph_schema.md) | Draft v0.1 and both schema JSON files | Follow the shared property names, kinds, statuses and edge directions. |

The three data inputs passed an initial schema check with an empty relationships
array. The shared tests use synthetic passage text. Developer A's branch is
still a scaffold, so import compatibility was checked against the draft contract.

## Phase 1A · Prepare the temporary dataset

### 1. Run a one-time AI extraction

- [x] Give an AI extraction pass only the five passages, entity registry,
  document metadata and schema rules. Keep the question, sample claims,
  expected answers and reviewer labels out of the extraction input.
  Save the resulting provisional records as `retrieval/data/claims.json`.
  The loader reads this file directly. No extraction API or pipeline is needed.
- [x] Review every claim against its wording. Record its subject, type,
  object, status, effective date and all supporting passage IDs. Give each
  distinct tuple of the first five fields a stable local ID. Merge repeated
  support for the same tuple. Keep status changes separate.
- [x] Keep the memory-to-GPU claim planned. A forecast shipping quarter
  cannot supply an exact effective date. Use null where the date is unstated.
  Check whether the production statement supports the exact memory variant
  in context. Record the rationale and flag uncertainty for PM-1. Never
  create an impact claim or assume that all H200s contain Micron memory.
- [x] After extraction, compare by meaning against the [draft claims](../../shared/test_cases/sample_relationships.json).
  Explain any differences. Seven claims are a reference count, never a quota.
  Keep review notes outside the exchange JSON.
- [ ] Confirm passage IDs with PM-1 and Developer A before integration.

### Extraction review

The extraction used a fresh-context agent with only the five captured
passages, entity registry, document manifest and machine-readable schema and
type rules. The seven provisional claims and the seven sample claims match on
subject, type, object, status and effective date. All effective dates are
null. Local claim IDs identify the tuples independently of sample numbering.

| Sample | Sample `evidence_passage_ids` | Observed `evidence_passage_ids` | Source wording behind added support |
| --- | --- | --- | --- |
| R3 · P5e `USES` H200 | `D2-config` | `D2-launch`, `D2-compare`, `D2-config` | Launch and comparison both say that H200 GPUs power P5e. |
| R7 · AWS `OFFERS` P5en | `D2-preview` | `D2-launch`, `D2-preview` | Launch also announces P5en as coming soon. |

R1, R2, R4, R5 and R6 also match their sample evidence sets. The passage
IDs and parent documents agree with the manifest. The exchange preserves the
precise captured locators, while manifest locators describe capture targets.

**First review point.** The provisional claim `micron-hbm3e-24gb-8h`
`COMPONENT_OF` `nvidia-h200` has status `planned`, effective date `null`,
and cites `D1-p1`. The locator is **Opening body paragraph beginning
“BOISE, Idaho”**, published **26 February 2024**. [Micron release](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx)

> BOISE, Idaho, Feb. 26, 2024 (GLOBE NEWSWIRE) -- Micron Technology, Inc. (Nasdaq: MU), a global leader in memory and storage solutions, today announced it has begun volume production of its HBM3E (High Bandwidth Memory 3E) solution. Micron’s 24GB 8H HBM3E will be part of NVIDIA H200 Tensor Core GPUs, which will begin shipping in the second calendar quarter of 2024.

“Will be part” supports planned use. The quarter refers to expected GPU
shipping. R1 uses the exact memory entity because the immediately following
sentence names it, but the production sentence itself says only HBM3E. PM-1
should review that variant attribution. An exact production or launch date
would require explicit evidence. Publication dates record when the statements
became available.

- `D2-compare` supports historical P5 use of H100. The passage leaves P5’s
  general availability unstated.
- `D2-launch` directly states AWS offered H200 in production, but `OFFERS`
  requires an instance object. The permitted representation links AWS to
  P5e and P5e to H200. The P5en/P5e variant relationship and hardware
  details outside the registry and type rules remain in the passage text.
- Actual installation of Micron memory, exclusive supply, direct supply
  agreements, P5en general availability and business impacts remain
  unsubstantiated within the selected passages.

### 2. Validate offline before connecting

- [x] In `retrieval/src/dataset.py`, assemble the four arrays in memory.
  Read paths relative to the module. Use JSON Schema Draft 2020-12 with
  date format checks, then enforce [type rules](../../shared/schema/relationship_types.json).
- [x] Check ID uniqueness, valid endpoint kinds, nonempty evidence, all
  references and each passage's document. Reject conflicting IDs and
  duplicate claims under different IDs. Print the offending field and ID.
- [x] In `retrieval/tests/test_dataset.py`, cover the actual batch, missing
  references, reversed endpoints, invalid status/date, conflicting IDs,
  merged citations and preserved status history. Include a case where two
  claims share one passage. Run these tests without Docker or an API key.

The validated batch contains 10 entities (4 companies and 6 products),
2 documents, 5 passages and 7 claims. The projected graph has **24 nodes
and 29 edges**, comprising 7 `SUBJECT`, 7 `OBJECT`, 10 `SUPPORTED_BY`
and 5 `IN_DOCUMENT` edges. The validator operates offline and exits with
an error on invalid input.

All 17 retrieval tests, the five shared contract checks from the root README
and the validation CLI passed on Python 3.9.6. Original source verification
and live graph checks remain part of Phase 1B.

## Phase 1B · Load and inspect the graph

### 3. Start only the retrieval database

- [x] Add the Neo4j Python driver to the existing offline validation dependencies
  in `retrieval/requirements.txt`. Use the root virtual environment.
- [x] Follow the [local setup](../../README.md#local-neo4j-instances) once for
  the ignored password file if missing. Reuse existing credentials. Never
  log the password or commit a database, environment file or volume.

Run from the repository root after setup.

```sh
docker compose -f integration/docker-compose.yml -f retrieval/compose.browser.yml config --quiet
docker compose -f integration/docker-compose.yml -f retrieval/compose.browser.yml up -d --wait retrieval-dev
docker compose -f integration/docker-compose.yml -f retrieval/compose.browser.yml ps retrieval-dev
```

- [x] Verify connectivity to `bolt://localhost:7689`, user and database
  `neo4j`. Restrict seed writes to this target. Check that an attempted
  write to ports 7687 or 7688 fails before connecting. Keep future
  integration reads separate from the seed command.
- [x] Inspect existing data. Use a clean Compose project for a fresh run
  if the volume contains unrelated data. Stop the previous retrieval
  service first to free the ports. Avoid automatic deletion or resets.

### 4. Load in one transaction

- [x] Implement `retrieval/src/seed_graph.py` with parameterised Cypher.
  Merge entities, documents and passages by stable ID. Link passages to
  their parent documents. Merge claims as nodes, then connect their
  endpoints and supporting passages. Use the fixed labels below.

```text
(Relationship)-[:SUBJECT]->(Company or Product)
(Relationship)-[:OBJECT]->(Company or Product)
(Relationship)-[:SUPPORTED_BY]->(Passage)-[:IN_DOCUMENT]->(Document)
```

- [x] Preserve scalar properties and alias lists. Map missing Neo4j
  `effective_on` back to null. Check existing IDs for conflicting data
  before merging. Verify matched row counts and roll back the batch on
  any missing endpoint, conflicting record or invalid cardinality.

The verified graph contains 24 nodes and 29 directed edges, including all
10 evidence links. The loader retains disconnected registry entities and
refuses to modify a nonempty graph with different contents.

### 5. Check paths and evidence after one load

- [x] In `retrieval/tests/test_graph.py`, run live checks explicitly against
  the isolated instance. Compare the complete set of IDs, fields and
  directed links to the input. Check one subject, one object and at least
  one citation per claim, and one document per passage. Count orphan
  claims separately because a successful inner match can hide them.
- [x] Inspect evidence via the driver. For manual inspection in
  [Neo4j Browser](http://localhost:7476/browser/), use the query below. Compare every returned text and locator to the local record
  and open both source URLs. Check the tense and model names.

```cypher
MATCH (s)<-[:SUBJECT]-(r:Relationship)-[:OBJECT]->(o)
MATCH (r)-[:SUPPORTED_BY]->(p:Passage)-[:IN_DOCUMENT]->(d:Document)
RETURN r.relationship_id, s.name, r.type, o.name, r.status, properties(r)['effective_on'] AS effective_on,
       p.passage_id, p.locator, p.text, d.document_id, d.published_on, d.url
ORDER BY r.relationship_id, p.passage_id
```

Use the following as graph checks before building the question interface.
Filter citations by publication date during reads. Leave the stored graph intact.

| Check | Expected for the draft scenario |
| --- | --- |
| 9 Sep 2024 inclusive | Trace Micron through memory to H200 and back through P5e and P5en to AWS. Verify the P5/H100 comparison separately. |
| 8 Sep 2024 inclusive | Micron evidence remains available. No AWS passage qualifies. |
| Omit the memory-to-GPU claim in a test copy | The path stops at memory. Its production evidence survives. |
| Multiple citations | One claim can have several passages. An ineligible citation cannot hide an eligible one. |

If a path is missing, identify the first failed step in extraction, validation,
loading or reading. Preserve the discrepancy for review instead of adding
unsupported links to make a test pass.

### 6. Handoff

- [x] Run both [test suites](../PLAN.md#verification-log) and report live
  checks separately from offline checks.
- [x] Record one traceable claim, path and citation results and unresolved
  review items in [PLAN.md](../PLAN.md).
  Mark Milestone 1 complete only after the live checks pass. Proceed to
  entity matching with the same database and a read-only query interface.
