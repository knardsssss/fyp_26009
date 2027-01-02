# Developer B

Read PLAN.md before starting. Update its checklist and handoff after each
work session with verified results, outstanding gaps and the next action.
Record significant design decisions, trade-offs and presentation findings
in plan_logs.md. Distinguish proposals from locally verified and joint results.

Work on dev-retrieval within retrieval/. Own the temporary graph, question
interpretation, traversal, controlled dataset selection, citations and answer generation.
Resolve all linked evidence through the paired JSON. Keep the pinned v0.2
schema until shared/ adopts it. Inspect ingestion/ for compatibility without editing it. Follow shared/ and
report mismatches. Build temporary data only in retrieval-dev. Query A’s
integration graph without patching it. Test both cutoffs and missing evidence.
