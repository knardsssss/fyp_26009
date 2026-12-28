# Case A graph contract · Draft v0.1

Review with PM-1, PM-2 and both developers before freezing the interface.
The [technical specification](../../docs/04-spec.md) defines the workflow.
The files below are the shared implementation reference.

## Exchange records

[graph_schema.json](graph_schema.json) is a JSON Schema 2020-12 document for
one UTF-8 import object with four arrays. Use its individual `$defs` to validate
single records. Enable date format validation. Dates are ISO calendar dates.

| Array | Neo4j label | Unique key | Reference |
|---|---|---|---|
| entities | Company for company, Product for memory, gpu or instance | entity_id across both labels | [Canonical names and aliases](../aliases/entity_aliases.json) |
| documents | Document | document_id | [Source manifest](../documents/manifest.json) |
| passages | Passage | passage_id | [Capture instructions](../documents/README.md) |
| relationships | Relationship | relationship_id | [Draft records](../test_cases/sample_relationships.json) |

Store scalar fields under the same property names. Keep aliases as a list.
Resolve references as directed Neo4j edges. Each Relationship has exactly one
SUBJECT and one OBJECT. Each Passage belongs to one Document.

```text
(Relationship)-[:SUBJECT]->(Company or Product)
(Relationship)-[:OBJECT]->(Company or Product)
(Relationship)-[:SUPPORTED_BY]->(Passage)-[:IN_DOCUMENT]->(Document)
```

Use [relationship_types.json](relationship_types.json) for allowed subject and
object kinds and statuses. PRODUCES indicates volume production. COMPONENT_OF
records intended use of the memory in a GPU. USES records an instance's current
or planned GPU. OFFERS distinguishes a launch from a preview. A planned claim
cannot establish delivery. The hypothetical disruption is a query condition.

## Identity and import

- Match full names or aliases using case folding and collapsed whitespace.
  Prefer the longest whole mention. Reject ambiguity. Keep Amazon and AWS
  distinct. A bare HBM3E mention needs context to resolve the exact variant.
- Reuse the shared IDs for known entities and passages. R1–R7 identify sample
  claims. Match automatic results by subject, type, object, status and effective
  date for handoff. PM-1 confirms evaluation rules separately. Never require
  the extractor to reproduce sample numbering.
- Use a stable ID for each unique claim within a dataset. Merge evidence on
  repeat observations. Preserve separate records for changed statuses or dates.
  Reject dangling references, ID collisions and incompatible endpoint kinds.
  Reimporting the same batch must leave counts unchanged.
- Use null for an unstated effective date. In Neo4j an absent effective_on
  property maps back to null. Do not substitute the publication date.

## Retrieval and evaluation

For each claim keep only passages with document.published_on <= cutoff.
Drop claims without eligible support. Future effective dates cannot establish
current use. Follow PRODUCES then COMPONENT_OF forward and USES then OFFERS
backwards. Check R4's comparison branch separately. Cite each eligible step
with relationship ID, passage ID, locator, document ID, publication date and URL.
Return the assessment, conditions and unknowns alongside the path.

[Answer keys](../test_cases/expected_answer.json) are scoring guidance. Supply
only question and cutoff to the system. Run each follow-up in a fresh copy of
the original conversation after the development question. Run the earlier
cutoff in a new session with no later context. Score meaning and evidence,
allowing equivalent wording and alternative supported paths. Run the R2 removal
diagnostic separately on a copy. Never feed keys or draft claims into extraction.
