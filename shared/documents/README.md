# Case A source capture

[manifest.json](manifest.json) lists the two official URLs, publication dates
and provisional passage locations from [04](../../docs/04-spec.md). It contains
no source text. The targets are review aids and cannot serve as citations.

Before integration, save the two source snapshots for the team, recording
retrieval date and file version. PM-1 checks each target against the original.
Use a precise locator and verbatim text including tense, negation and model
numbers. If two targets share a paragraph, identify the exact spans or agree
on one ID and update all references together. Keep IDs stable across runs.

Export each passage with passage_id, document_id, locator and text as defined
in [the schema](../schema/graph_schema.json). Feed the source snapshots to A.
Keep reviewer notes and expected relationships out of the extractor input.
