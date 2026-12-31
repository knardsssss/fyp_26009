"""Attach only cited evidence and distinguish comparisons from graph paths."""

from .evidence_store import EvidenceStore
from .traversal import traverse


def assemble(reader, batch, resolver, query):
    graph = traverse(reader, query)
    store = EvidenceStore(batch)
    claims = graph["claims"]
    paths = {f"path-{n}": p for n, p in enumerate(graph["paths"], 1)}
    direct = {pid for c in claims.values() for pid in c["evidence_passage_ids"]}
    # An importer may only cite the configuration paragraph for USES.
    # Also find an explicit same-document comparison mentioning two instances.
    instances = {e["entity_id"] for e in batch["entities"] if e["kind"] == "instance"}
    comparisons = set()
    for c in claims.values():
        if c["type"] != "USES":
            continue
        docs = {store.passages[p]["document_id"] for p in c["evidence_passage_ids"]}
        for pid, p in store.passages.items():
            if p["document_id"] in docs and pid not in direct:
                found = instances.intersection(resolver.resolve(p["text"])["mentions"])
                if len(found) > 1 and c["subject_id"] in found:
                    comparisons.add(pid)
    related = {}
    for c in reader.claims_for_passages(direct | comparisons):
        rid = c["relationship_id"]
        if rid not in claims:
            support = set(c["evidence_passage_ids"])
            related[rid] = {
                "shared": sorted(support & direct),
                "comparison": sorted(support & comparisons),
            }
            claims[rid] = c

    passages, documents, citations = {}, {}, {}
    for rid in sorted(claims):
        claim = claims[rid]
        citations[rid] = []
        for row in sorted(store.resolve(claim), key=lambda r: r["passage_id"]):
            pid, did = row["passage_id"], row["document_id"]
            passages[pid] = store.passages[pid]
            documents[did] = store.documents[did]
            citations[rid].append(pid)
    return {
        "query": query,
        "paths": paths,
        "partials": graph["partials"],
        "neighbours": graph["neighbours"],
        "related": related,
        "claims": claims,
        "citations": citations,
        "passages": passages,
        "documents": documents,
        "diagnostics": graph["diagnostics"],
        "status": "connected" if paths else "partial" if claims else "no_evidence",
    }
