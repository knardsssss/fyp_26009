"""Load the validated Case A fixture into retrieval-dev only."""

import argparse
import sys
from collections import Counter
from contextlib import contextmanager

from dotenv import dotenv_values
from neo4j import GraphDatabase
from neo4j.exceptions import DriverError, Neo4jError

from .dataset import RETRIEVAL_DIR, dataset_counts, load_dataset

URI = "bolt://localhost:7689"
ID_KEYS = {
    "Company": "entity_id",
    "Product": "entity_id",
    "Relationship": "relationship_id",
}


@contextmanager
def retrieval_session(uri=URI):
    if uri != URI:
        raise ValueError(f"Temporary graph access is restricted to {URI}")
    password = dotenv_values(RETRIEVAL_DIR.parent / "integration/.env").get("NEO4J_PASSWORD")
    if not password:
        raise ValueError("Set NEO4J_PASSWORD in integration/.env as described in README.md")
    with GraphDatabase.driver(uri, auth=("neo4j", password), connection_timeout=5) as driver:
        with driver.session(database="neo4j") as session:
            yield session


def expected_graph(batch):
    """Project the v0.2 graph. Evidence stays in the exchange file."""
    nodes = {}
    edges = []
    labels = {}
    for entity in batch["entities"]:
        label = "Company" if entity["kind"] == "company" else "Product"
        labels[entity["entity_id"]] = label
        nodes[label, entity["entity_id"]] = entity
    for claim in batch["relationships"]:
        key = ("Relationship", claim["relationship_id"])
        nodes[key] = claim
        for role in ("SUBJECT", "OBJECT"):
            entity_id = claim[role.lower() + "_id"]
            edges.append((key, role, (labels[entity_id], entity_id)))
    return nodes, edges


def verify_graph(tx, batch):
    """Compare all nodes and edges, including isolates, orphans and duplicate links."""
    expected, edges = expected_graph(batch)
    by_element = {}
    seen = set()
    for row in tx.run("MATCH (n) RETURN elementId(n) AS id, labels(n) AS labels, properties(n) AS props"):
        labels = row["labels"]
        if len(labels) != 1 or labels[0] not in ID_KEYS:
            raise ValueError(f"Unexpected node labels {labels}")
        label = labels[0]
        key = (label, row["props"].get(ID_KEYS[label]))
        props = row["props"]
        wanted = expected.get(key)
        if label == "Relationship" and wanted is not None:
            ids = props.get("evidence_passage_ids")
            if not isinstance(ids, list) or not all(isinstance(pid, str) for pid in ids):
                raise ValueError(f"Invalid evidence list on {key}")
            props = dict(props, evidence_passage_ids=sorted(ids))
            wanted = dict(wanted, evidence_passage_ids=sorted(wanted["evidence_passage_ids"]))
        if key in seen or wanted != props:
            raise ValueError(f"Duplicate, conflicting or unexpected node {key}")
        seen.add(key)
        by_element[row["id"]] = key
    if seen != expected.keys():
        raise ValueError(f"Missing nodes {expected.keys() - seen}")

    rows = tx.run("""
        MATCH (a)-[r]->(b)
        RETURN elementId(a) AS src, type(r) AS role, elementId(b) AS dst
    """)
    actual = Counter((by_element[r["src"]], r["role"], by_element[r["dst"]]) for r in rows)
    wanted = Counter(edges)
    if actual != wanted:
        raise ValueError(f"Missing edges {wanted - actual}, extra edges {actual - wanted}")


def _seed(tx, batch):
    # Never merge a fixture into an unrelated or partially populated database.
    if tx.run("MATCH (n) RETURN 1 LIMIT 1").single():
        verify_graph(tx, batch)
        return "Already present"

    nodes, edges = expected_graph(batch)
    # Only these fixed schema identifiers enter the query text. Data uses parameters.
    for label, field in ID_KEYS.items():
        rows = [props for (kind, _), props in nodes.items() if kind == label]
        tx.run(f"""
            UNWIND $rows AS row
            MERGE (n:{label} {{{field}: row.{field}}})
            SET n += row
        """, rows=rows).consume()

    for (source, sid), role, (target, tid) in edges:
        # Case A has only a few dozen links. Verify each endpoint match.
        count = tx.run(f"""
            MATCH (a:{source} {{{ID_KEYS[source]}: $sid}})
            MATCH (b:{target} {{{ID_KEYS[target]}: $tid}})
            MERGE (a)-[:{role}]->(b)
            RETURN count(*) AS matches
        """, sid=sid, tid=tid).single(strict=True)["matches"]
        if count != 1:
            raise ValueError(f"Expected one match for {sid} {role} {tid}, got {count}")
    verify_graph(tx, batch)
    return "Loaded"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cutoff", default="2024-09-09")
    args = parser.parse_args()
    try:
        batch = load_dataset(args.cutoff)
        with retrieval_session() as session:
            action = session.execute_write(_seed, batch)
            session.execute_read(verify_graph, batch)
        counts = dataset_counts(batch)
        print(f"{action} and verified on {URI}: {counts['expected_nodes']} nodes, "
              f"{counts['expected_edges']} edges.")
        return 0
    except (OSError, ValueError, DriverError, Neo4jError) as error:
        print(f"Temporary graph setup failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
