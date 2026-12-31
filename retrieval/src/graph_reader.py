"""Read claim properties from a verified graph inside the caller's read transaction."""

from .seed_graph import verify_graph


class GraphReader:
    def __init__(self, tx, batch):
        verify_graph(tx, batch)
        self.tx = tx

    def neighbours(self, ids):
        return self._claims("s.entity_id IN $ids OR o.entity_id IN $ids", ids)

    def claims_for_passages(self, ids):
        return self._claims("any(pid IN r.evidence_passage_ids WHERE pid IN $ids)", ids)

    def _claims(self, predicate, ids):
        if not ids:
            return []
        rows = self.tx.run(
            """
            MATCH (s)<-[:SUBJECT]-(r:Relationship)-[:OBJECT]->(o)
            WHERE """
            + predicate
            + """
            RETURN properties(r) AS claim ORDER BY r.relationship_id
        """,
            ids=sorted(ids),
        )
        return [row["claim"] for row in rows]


class MemoryReader:
    """Reference reader for unit tests and in-memory deletion diagnostics."""

    def __init__(self, batch):
        self.claims = batch["relationships"]

    def neighbours(self, ids):
        return [
            c for c in self.claims if c["subject_id"] in ids or c["object_id"] in ids
        ]

    def claims_for_passages(self, ids):
        return [
            c for c in self.claims if set(c["evidence_passage_ids"]).intersection(ids)
        ]
