# Temporal financial knowledge graph

How could a hypothetical Micron production disruption affect AWS? The January
prototype will trace the evidence across two announcements using Neo4j.
This repository contains the development scaffold and draft contracts.

Start with the [work plan](docs/01-plan.md), [product handover](docs/02-product.md),
[Case A](docs/03-cases.md) and [technical specification](docs/04-spec.md).
Read the [shared contract](shared/schema/graph_schema.md) before implementing either module.

## Branches and ownership

| Branch | Owner | Purpose |
|---|---|---|
| dev-ingestion | Developer A | [Parsing, extraction and graph construction](ingestion/README.md) |
| dev-retrieval | Developer B | [Retrieval, temporal filtering and answers](retrieval/README.md) |
| dev | Both | Integrate working changes daily and coordinate shared changes |
| main | Team | Verified releases from dev |

After cloning, run `git fetch origin` and switch to your branch with
`git switch dev-ingestion` or `git switch dev-retrieval`. Each day, start
with a clean working tree on that branch and run the following.

```sh
git fetch origin
git pull --ff-only
git merge origin/dev
```

Review shared changes and inspect the other module for incompatible assumptions.
Commit in your own folder, push your branch and open a pull request **into dev**.
Use regular merges to preserve the history of both long-lived branches.
Keep both branches after merging. Coordinate changes to shared/ and integration/
with the team. Record unresolved issues and run the checks below after merging.
Promote dev to main once the integrated workflow passes review.

AGENTS.md files guide coding agents. They do not enforce Git permissions.

## Local Neo4j instances

With Docker Compose v2, run these commands from the repository root. Create
the ignored local password file once. Save the password for later restarts.

```sh
(umask 077 && set -C && printf 'NEO4J_PASSWORD=%s\n' "$(openssl rand -hex 20)" > integration/.env)
cd integration
docker compose config --quiet
docker compose up -d --wait ingestion-dev
```

Replace the last service name with the one you need. Use username `neo4j`,
database `neo4j` and the password in integration/.env.

| Service | Browser | Bolt |
|---|---|---|
| ingestion-dev | http://localhost:7475 | bolt://localhost:7688 |
| retrieval-dev | http://localhost:7476 | bolt://localhost:7689 |
| integration | http://localhost:7474 | bolt://localhost:7687 |

Each instance binds to loopback and has its own persistent volume. From
integration/ run `docker compose ps` to check health and `docker compose stop`
to stop services. Changing the file does not reset an existing volume’s password.
For the joint run, A and B use the same integration instance on one machine.
Use separate Compose project names with `-p` for clean evaluation runs, stopping
the previous instance first to free its ports.

## Offline contract checks

From the repository root with Python 3.9 or later, run the following.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r integration/tests/requirements.txt
.venv/bin/python -m unittest discover -s integration/tests -v
```

These checks cover the draft data and interface. The [source snapshots](shared/documents/README.md)
and [reviewed labels](shared/labelled_data/README.md) remain pending. For the
3 January integration check, A imports both saved documents into a clean
integration instance. B runs the question and cutoff against that import.
Open both citations and save the commands, versions and results under
integration/runs/ locally. Record the first failing step, owner and next fix.
