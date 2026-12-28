# Developer A · Ingestion

Use `dev-ingestion` and [start ingestion-dev](../README.md). Put implementation
in src/ and automated tests in tests/. This directory is a scaffold.

1. Parse the [selected documents](../shared/documents/README.md), preserving exact
   wording and locations. Map mentions to shared IDs and extract claims independently.
2. Validate records against the [contract](../shared/schema/graph_schema.md).
   Save pre-import records for comparison. Report unresolved aliases and conflicts.
3. Load a clean graph. Check endpoints, direction, provenance and counts after
   a second identical import. Test missing references and multiple citations.
4. Document the actual rebuild command, input versions and counts here. For
   integration, load both documents into the agreed clean instance and hand
   B the connection details and one traceable passage ID.
