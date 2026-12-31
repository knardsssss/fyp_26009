"""Local Case A question interface. The caller selects the prepared snapshot."""
import argparse
import hashlib
import json
import sys

from neo4j.exceptions import DriverError, Neo4jError

from .context import assemble
from .dataset import load_dataset
from .graph_reader import GraphReader
from .question import Resolver
from .seed_graph import retrieval_session


def retrieve(question, cutoff, follow_up=None):
    batch = load_dataset(cutoff)
    fingerprint = hashlib.sha256(json.dumps(batch, sort_keys=True).encode()).hexdigest()
    run = f"fixture:{cutoff}:{fingerprint}"
    resolver = Resolver()
    query = resolver.resolve(question, run)
    if follow_up and not query["clarification"]:
        query = resolver.resolve(follow_up, run, previous=query)
    if query["clarification"]:
        return dict(status="clarify", query=query, cutoff=cutoff)
    with retrieval_session() as session:
        result = session.execute_read(lambda tx: assemble(GraphReader(tx,batch), batch, resolver, query))
    return dict(result, cutoff=cutoff)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question", required=True)
    parser.add_argument("--cutoff", required=True)
    parser.add_argument("--follow-up", help="Ask a follow-up grounded in the original question")
    parser.add_argument("--evidence-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = retrieve(args.question, args.cutoff, args.follow_up)
    except (ValueError, OSError, Neo4jError, DriverError) as exc:
        print(f"Retrieval failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
