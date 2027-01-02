# Developer B · Retrieval and QA

Start with the [living development plan and builder handoff](PLAN.md).
See the [decision log and presentation notes](plan_logs.md) for the design history.
The [v0.2 migration](milestones/01c-evidence-migration.md) moves evidence
to JSON. The local [schema](data/graph_schema_v02.json) is an exact copy of
the isolated v0.2 draft. Switch to the shared schema once v0.2 lands.

Work on `dev-retrieval`. Source code lives in `src/` and automated tests
live in `tests/`.

## OpenRouter setup

For live answers, set `OPENROUTER_API_KEY` in the ignored `retrieval/.env`
using [the empty template](.env.example). The lookup order is the exported variable,
`retrieval/.env`, then `integration/.env`. Empty values are skipped. Keep the database credentials in `integration/.env`.
The selected model is `deepseek/deepseek-v4.1-flash`. Offline checks and
evidence lookup require no OpenRouter key.

## Validate the temporary dataset

From the repository root with Python 3.9 or later, run the following offline
checks after installing the dependencies. Use an existing root virtual
environment if one is available.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r retrieval/requirements.txt -r integration/tests/requirements.txt
.venv/bin/python -m retrieval.src.dataset
.venv/bin/python -m unittest discover -s retrieval/tests -v
.venv/bin/python -m unittest discover -s integration/tests -v
```

`load_dataset()` in `retrieval.src.dataset` returns the validated exchange
dictionary with `entities`, `documents`, `passages` and `relationships`.
It reads the shared entity registry and manifest and the local passages and
claims. The CLI prints the dataset counts and the projected clean-graph
totals. Validation failures identify the offending field or record and exit
with a nonzero status. These checks run without a database or an API key.
Review citation choices and modelling questions in the [milestone](milestones/01-temporary-graph.md#extraction-review).

## Load and inspect the temporary graph

Use the [local setup](../README.md#local-neo4j-instances) to create
`integration/.env` only if missing. Keep the existing password when restarting.
From the repository root, after installing the dependencies above, run

```sh
docker compose -p fyp-26009-v02 -f integration/docker-compose.yml -f retrieval/compose.browser.yml up -d --wait retrieval-dev
.venv/bin/python -m retrieval.src.seed_graph
RUN_RETRIEVAL_LIVE=1 .venv/bin/python -m unittest discover -s retrieval/tests -v
```

The loader targets only `bolt://localhost:7689`, database and user `neo4j`.
It checks the complete graph inside one transaction and reads it back after
commit. An identical graph is left alone. If the existing data differs,
the loader stops without replacing it. Live checks are read-only and are
skipped by default. The missing-link case uses an in-memory copy.
The mixed-date case uses synthetic support during dataset preparation.

Open [Neo4j Browser](http://localhost:7476/browser/) and connect to
`bolt://localhost:7689` using the password from `integration/.env`.

The [Browser override](compose.browser.yml) advertises the published host
port 7689 for routing. Starting with the base Compose file alone can restore
the container port 7687 in discovery. If Browser remembers the wrong port,
run the startup command above, reload Browser and select the direct
`bolt://localhost:7689` connection. Keep port 7687 free for integration.

To see all 17 nodes and 14 edges, including disconnected companies, run

```cypher
MATCH (n)
OPTIONAL MATCH (n)-[r]->(m)
RETURN n, r, m
```

Inspect the passage references stored on the seven claims with

```cypher
MATCH (s)<-[:SUBJECT]-(r:Relationship)-[:OBJECT]->(o)
RETURN s.name, r.type, o.name, r.status, r.evidence_passage_ids
```

Resolve all ten references from the local JSON after verifying graph contents.

```sh
.venv/bin/python -m retrieval.src.evidence_store
```

The frozen fixture assembles the exchange from local files. For an exported
four-array exchange, `EvidenceStore.from_json(path)` builds the same lookup
dictionaries. Joint run selection and export verification remain pending.

### Switch snapshots or roll back

Only one project can use ports 7476 and 7689. Stop the current service
before starting another. Keep the named volumes. From the repository root
use these commands to inspect the Micron-only snapshot and restore the full one.

```sh
retrieval_compose() {
  docker compose -f integration/docker-compose.yml -f retrieval/compose.browser.yml "$@"
}
retrieval_compose -p fyp-26009-v02 stop retrieval-dev
retrieval_compose -p fyp-26009-v02-early up -d --wait retrieval-dev
.venv/bin/python -m retrieval.src.seed_graph --cutoff 2024-09-08
RETRIEVAL_CUTOFF=2024-09-08 RUN_RETRIEVAL_LIVE=1 .venv/bin/python -m unittest discover -s retrieval/tests
.venv/bin/python -m retrieval.src.evidence_store --cutoff 2024-09-08
retrieval_compose -p fyp-26009-v02-early stop retrieval-dev
retrieval_compose -p fyp-26009-v02 up -d --wait retrieval-dev
```

To view the preserved v0.1 database, stop the active v0.2 project and use
`retrieval_compose -p fyp-26009 up -d --wait retrieval-dev`. Stop that
service before returning to v0.2. The new loader rejects v0.1 contents.

## Ask a question

Start the matching snapshot as described above. Use this command from the
repository root to inspect the retrieved evidence without calling a model.

```sh
.venv/bin/python -m retrieval.src.query --cutoff 2024-09-09 \
  --question "If Micron experiences a major production disruption, how could this affect Amazon's AWS business?" \
  --evidence-only
```

Use `--follow-up "Would all AWS services be equally affected?"` or
`--follow-up "Can we estimate the financial impact on Amazon?"` on a fresh
invocation of the same command. Only the original question and its resolved
roles are carried forward. Changing the date requires the matching graph.
Paths are bounded at four claims. A partial path or a comparison alone
cannot establish supply impact.

### Generate a cited answer

Omit `--evidence-only` for live generation. This sends the question, original
question for follow-ups, selected graph facts and public evidence to
OpenRouter and uses API credits. Use `--text` for a readable answer.

```sh
.venv/bin/python -m retrieval.src.query --cutoff 2024-09-09 --text \
  --question "If Micron experiences a major production disruption, how could this affect Amazon's AWS business?"
```

Without either flag the command prints JSON containing the evidence trace,
answer and generation metadata. Path arrows in text mode show traversal
order. JSON also shows stored relationship directions. The CLI checks
reference membership and coverage of cited paths. Human review is still
needed for wording, assumptions and whether citations entail each statement.
In particular, the production sentence names the memory family. The next
sentence names the 24GB 8H variant for planned GPU use.

A retrieval error exits with code 1. A generation error exits with code 2
and prints a diagnostic. In JSON mode stdout still contains the evidence.
In text mode, use `--evidence-only` to inspect the evidence separately.
Ambiguous questions and empty results skip the model. There is no
automatic retry or fallback model. The CLI supports B's prepared fixtures.
A's joint export and the evaluation harness remain separate work.
