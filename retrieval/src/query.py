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
        return {"status": "clarify", "query": query, "cutoff": cutoff}
    with retrieval_session() as session:
        result = session.execute_read(
            lambda tx: assemble(GraphReader(tx, batch), batch, resolver, query)
        )
    return dict(result, cutoff=cutoff)


def render_text(result):
    """Provide a short review view. The default JSON retains the whole trace."""
    if result["status"] == "clarify":
        return "Please specify the company or product using its full name."
    if result["status"] == "no_evidence":
        return "No supporting claims were found in this snapshot."
    answer = result["answer"]
    lines = [result["cutoff"], answer["assessment"]]
    for key in answer["paths"]:
        lines.append(" → ".join(result["paths"][key]["entities"]))
    for key in ("conditions", "unknowns"):
        if answer[key]:
            lines.extend(["", key.title(), *("- " + item for item in answer[key])])
    lines.extend(["", "Supporting statements"])
    sources = {}
    for row in answer["statements"]:
        pid = row["passage_id"]
        lines.append(f"- {row['text']} [{pid}]")
        sources[pid] = (
            f"[{pid}] {row['publisher']} · {row['published_on']} · "
            f"{row['locator']}\n{row['url']}"
        )
    return "\n".join([*lines, "", *sources.values()])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question", required=True)
    parser.add_argument("--cutoff", required=True)
    parser.add_argument(
        "--follow-up", help="Ask a follow-up grounded in the original question"
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--evidence-only", action="store_true")
    output.add_argument(
        "--text", action="store_true", help="Show a readable cited answer"
    )
    args = parser.parse_args(argv)
    try:
        result = retrieve(args.question, args.cutoff, args.follow_up)
    except (ValueError, OSError, Neo4jError, DriverError) as exc:
        print(f"Retrieval failed: {exc}", file=sys.stderr)
        return 1
    if not args.evidence_only and result.get("claims"):
        from .answer import generate

        try:
            result.update(generate(result))
        except ValueError as exc:
            print(f"Generation failed: {exc}", file=sys.stderr)
            if args.text:
                print("Evidence was retrieved. Run with --evidence-only to inspect it.")
            else:
                print(json.dumps(result, ensure_ascii=False, sort_keys=True))
            return 2
    if args.text:
        print(render_text(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
