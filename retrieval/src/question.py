"""Deterministic mention and role resolution independent of the active graph."""

import json
import re
from collections import defaultdict

from .dataset import SHARED_DIR


class Resolver:
    def __init__(self, entities=None):
        if entities is None:
            entities = json.loads(
                (SHARED_DIR / "aliases/entity_aliases.json").read_text(encoding="utf8")
            )
        names = defaultdict(set)
        for entity in entities:
            for spelling in [entity["name"], *entity["aliases"]]:
                names[" ".join(spelling.casefold().split())].add(entity["entity_id"])
        self.patterns = [
            (
                re.compile(
                    r"(?<!\w)" + r"\s+".join(map(re.escape, name.split())) + r"(?!\w)",
                    re.IGNORECASE,
                ),
                sorted(ids),
            )
            for name, ids in names.items()
        ]

    def spans(self, text):
        matches = [
            (m.start(), m.end(), ids)
            for pattern, ids in self.patterns
            for m in pattern.finditer(text)
        ]
        matches += [
            (m.start(), m.end(), [])
            for m in re.finditer(r"\bHBM3E\b", text, re.IGNORECASE)
        ]
        picked = []
        for a, b, ids in sorted(matches, key=lambda x: (x[0] - x[1], x[0])):
            if not any(a < end and b > start for start, end, _ in picked):
                picked.append((a, b, ids))
        return [
            {"start": a, "end": b, "text": text[a:b], "candidates": ids}
            for a, b, ids in sorted(picked)
        ]

    def resolve(self, text, run=None, previous=None):
        spans = self.spans(text)
        ambiguous = [s for s in spans if len(s["candidates"]) != 1]
        named = [(s, s["candidates"][0]) for s in spans if len(s["candidates"]) == 1]
        mentions = list(dict.fromkeys(i for _, i in named))
        context = [
            i
            for (s, i), (t, _) in zip(named, named[1:])
            if re.fullmatch(r"['’]s\s+", text[s["end"] : t["start"]], re.IGNORECASE)
        ]
        anchors = [(s, i) for s, i in named if i not in context]
        source, target, unresolved = [], [], []
        cue = re.search(
            r"\b(affected by|impacted by|affects?|impacts?)\b", text, re.IGNORECASE
        )
        if cue:
            source = [i for s, i in anchors if s["end"] <= cue.start()]
            target = [i for s, i in anchors if s["start"] >= cue.end()]
            if cue.group().lower().endswith("by"):
                source, target = target, source
            if not source or not target:
                if re.search(r"\bif\b", text, re.IGNORECASE):
                    unresolved.append(
                        text[: cue.start()] if not source else text[cue.end() :]
                    )
                source, target = [], []
        prior = None
        if previous and run and previous["run"] == run and not source and not ambiguous:
            prior = previous["question"]
            source = previous["source_ids"]
            target = previous["target_ids"]
            context = list(dict.fromkeys(previous["context_ids"] + context))
        if not mentions and not prior:
            unresolved.append(text)
        return {
            "question": text,
            "run": run,
            "spans": spans,
            "mentions": mentions,
            "source_ids": list(dict.fromkeys(source)),
            "target_ids": list(dict.fromkeys(target)),
            "context_ids": context,
            "prior_question": prior,
            "ambiguous": ambiguous,
            "unresolved": unresolved,
            "clarification": bool(ambiguous or unresolved),
            "hypothetical": bool(
                re.search(r"\b(if|suppose|assume|hypothetical)\b", text, re.IGNORECASE)
                or (prior and previous["hypothetical"])
            ),
        }
