"""Small-graph baseline. Each frontier uses one batched lookup."""

from itertools import combinations, product

SUPPLY = [
    ("PRODUCES", "forward"),
    ("COMPONENT_OF", "forward"),
    ("USES", "reverse"),
    ("OFFERS", "reverse"),
]


def traverse(reader, query, max_hops=4):
    if max_hops < 1:
        raise ValueError("max_hops must be positive")
    sources, targets = query["source_ids"], query["target_ids"]
    anchors = set(query["mentions"] + sources + targets + query["context_ids"])
    pairs = (
        product(sources, targets)
        if sources and targets
        else combinations(sorted(anchors), 2)
    )
    frontier = [(target, [start], []) for start, target in pairs if start != target]
    claims, adjacency = {}, {}

    def expand(ids):
        fresh = set(ids).difference(adjacency)
        if not fresh:
            return
        adjacency.update({i: [] for i in fresh})
        for claim in reader.neighbours(fresh):
            rid = claim["relationship_id"]
            claims[rid] = claim
            a, b = claim["subject_id"], claim["object_id"]
            if a in fresh:
                adjacency[a].append((rid, b, "forward"))
            if b in fresh:
                adjacency[b].append((rid, a, "reverse"))

    expand(anchors)
    neighbours = sorted(claims)
    paths, partials = [], []
    while frontier:
        expand(nodes[-1] for target, nodes, steps in frontier if nodes[-1] != target)
        following = []
        for target, nodes, steps in frontier:
            current = nodes[-1]
            path = {"entities": nodes, "steps": steps, "target": target}
            if current == target:
                pattern = [(claims[s["id"]]["type"], s["direction"]) for s in steps]
                inverse = [
                    (t, "reverse" if d == "forward" else "forward")
                    for t, d in reversed(SUPPLY)
                ]
                path["kind"] = (
                    "supply" if pattern in (SUPPLY, inverse) else "connection"
                )
                paths.append(path)
                continue
            options = sorted(
                edge for edge in adjacency[current] if edge[1] not in nodes
            )
            if not options or len(steps) == max_hops:
                partials.append(
                    dict(path, stop="depth_limit" if options else "dead_end")
                )
                continue
            for rid, other, direction in options:
                step = {
                    "id": rid,
                    "start": current,
                    "end": other,
                    "direction": direction,
                }
                following.append((target, nodes + [other], steps + [step]))
        frontier = following
    selected = set(neighbours)
    for path in paths + partials:
        selected.update(s["id"] for s in path["steps"])
    return {
        "paths": paths,
        "partials": partials,
        "neighbours": neighbours,
        "claims": {i: claims[i] for i in sorted(selected)},
        "diagnostics": {"expanded": len(adjacency), "max_hops": max_hops},
    }
