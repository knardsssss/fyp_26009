# Working on the temporal financial knowledge graph

Read docs/01-plan.md for responsibilities, docs/04-spec.md for the workflow and
shared/schema/graph_schema.md with its linked JSON files for the interface.
Case A uses Neo4j to trace a hypothetical supply disruption to a cited answer.

- Developer A edits ingestion/ on dev-ingestion. Developer B edits retrieval/ on dev-retrieval.
- Inspect both modules and their latest changes before implementing an interface.
  Keep changes within the assigned module. Report mismatches to the owner with
  the field, expected value, observed value and a reproducing example.
- Treat shared/ as the common contract. Coordinate changes with both developers
  and the PM owners before revising it. Never silently translate incompatible fields.
- Coordinate integration/ changes jointly on dev. Keep main for verified releases.
- Run module tests and the shared contract checks in README.md. State which
  checks ran and any remaining gaps. Never commit credentials or local databases.
