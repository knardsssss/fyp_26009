# 04. Technical Specification

**January prototype · Confirmed Case A.** [03 · Cases and sources](03-cases.md) defines the scenario and example answer. This specification describes the handoff between ingestion and retrieval, the initial schema and the checks in [01 · Detailed Work Plan & Deliverables](01-plan.md). The seven proposed relationships still require source review.

## 1. Inputs and handoff

> If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?

Treat the disruption as hypothetical. Pass only the question and the inclusive cutoff date, **2024-09-09**. The system must discover the intermediate products. If the interface accepts only a fixed question, disclose that limitation during the demonstration.

| Saved document | Passages and purpose |
|---|---|
| [D1 · Micron, 26 February 2024](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx) | Use the opening paragraph for the full memory specification, volume production and planned use in H200. |
| [D2 · AWS, 9 September 2024](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/) | Locate “general availability”, “featured in P5 instances” and “coming soon”. Keep the P5e launch, the P5 and P5e GPU comparison and the P5en preview. |

### Stage 1 · 28–30 December

- **PM-1** manually labels each relationship in the selected passages. Record the subject, type, object, status, date if stated, passage ID and original wording. Share one reviewed example as soon as it is ready.
- **PM-2** maintains the shared entity IDs, definitions and aliases. Confirm the schema with both developers and run an independent LLM extraction. Compare it with PM-1’s labels against the source text. Record unresolved cases separately.
- **Developer A** parses the saved passages, generates stable IDs, extracts relationships with an LLM, validates the records and imports them into Neo4j.
- **Developer B** uses AI to build a temporary Neo4j graph from both documents under the same schema. Develop entity matching, traversal, date filtering and cited answers against it.

Keep the reviewed labels, PM-2’s independent extraction, B’s temporary graph and A’s pipeline output separate. Both developers use the same entity and passage IDs.

## 2. Graph schema and labelling rules

A `Relationship` node represents a claim about a subject and an object. Representing the claim as a node lets it reference multiple supporting passages. Read each claim as “subject → relationship type → object”.

| Node | Suggested properties | Rules |
|---|---|---|
| `Company` / `Product` | `entity_id`, `name`, `kind` | Assign stable IDs. Use `kind` to distinguish companies, memory, GPUs and cloud instances. |
| `Relationship` | `relationship_id`, `type`, `status`, `effective_on` | Preserve the status supported by the passage. Leave the effective date null when unstated. |
| `Passage` | `passage_id`, `locator`, `text` | Keep the original text and location, including future tense, negation and model names. |
| `Document` | `document_id`, `publisher`, `published_on`, `url` | Use the publication date to determine when the evidence becomes available. |

Each claim points to its subject and object through `SUBJECT` and `OBJECT`. Follow `SUPPORTED_BY` to each passage and `IN_DOCUMENT` to its source. Filter each citation separately. Preserve earlier records when a status changes.

PM-2’s alias table maps “Amazon Web Services” and “AWS” to one entity. Keep P5, P5e and P5en distinct. H100 and H200 also require separate IDs.

```mermaid
flowchart LR
    R[Relationship · USES] -->|SUBJECT| S[Product · EC2 P5e]
    R -->|OBJECT| O[Product · NVIDIA H200]
    R -->|SUPPORTED_BY| P[Passage · Instance configuration]
    P -->|IN_DOCUMENT| D[Document · AWS announcement]
```

## 3. Proposed relationships and exchange format

| ID | Subject | Type | Object | Status | Evidence |
|---|---|---|---|---|---|
| R1 | Micron | PRODUCES | 24GB 8H HBM3E | `in_production` | D1 opening paragraph |
| R2 | 24GB 8H HBM3E | COMPONENT_OF | H200 | `planned` | D1 opening paragraph |
| R3 | EC2 P5e | USES | H200 | `in_use` | D2 configuration |
| R4 | EC2 P5 | USES | H100 | `in_use` | D2 comparison |
| R5 | EC2 P5en | USES | H200 | `planned` | D2 preview |
| R6 | AWS | OFFERS | EC2 P5e | `generally_available` | D2 launch |
| R7 | AWS | OFFERS | EC2 P5en | `announced` | D2 preview |

The example below uses `D1-p1` for the first paragraph of D1. Confirm passage IDs and locators against the saved documents before handoff.

```json
{
  "relationship_id": "R2",
  "subject_id": "micron-hbm3e-24gb-8h",
  "type": "COMPONENT_OF",
  "object_id": "nvidia-h200",
  "status": "planned",
  "effective_on": null,
  "evidence_passage_ids": ["D1-p1"]
}
```

Here, `planned` means intended use, `in_use` means disclosed current use and `in_production` means volume production has begun. For an offering, `generally_available` means it has launched and `announced` means the source previews it.

Import by stable ID. Verify that both endpoints and at least one supporting passage with a source document exist. Repeating an unchanged import must preserve record counts. Attach additional evidence to the existing claim. Create a separate record for a status change and refer conflicts to PM-1 and PM-2 for review.

## 4. Retrieval and answer generation

1. Match the companies in the question. Keep only citations where `published_on` is on or before the cutoff. A claim needs at least one eligible citation. Keep `effective_on` separate from publication and leave unknown dates null.
2. From Micron, follow `PRODUCES` and `COMPONENT_OF` to candidate GPUs. Find instances whose `USES` claims point to those GPUs, then check AWS’s `OFFERS` claims and their statuses. Read model names from the results.
3. Check the eligible comparison passage for other configurations. R4 identifies P5’s H100. It lies outside the H200 path, so a traversal limited to H200 would miss the comparison.
4. Keep conclusions conditional whenever a link is planned. Distinguish expansion of an existing service from a future launch. Identify any missing link without filling it from later documents or model knowledge.
5. Return a short assessment, the path, a citation for each step, the conditions for the inference and the remaining unknowns. Include document, publication date, passage location and link in each citation. Save the retrieved relationship IDs for review.

## 5. Integration, diagnosis and acceptance

### Stage 2 · 31 December–3 January

A and B connect the two workflows and resolve mismatches in IDs, direction, status and passage references. PM-1 compares A’s records with the reviewed labels and logs the passage, expected relationship and observed output for each discrepancy. PM-2 prepares the answer keys.

On 3 January, A loads both saved documents into an empty test database. B immediately runs the question and cutoff against that database. Verify the cross-document path and open both citations without manually editing the graph. Save the commands and output. If the run fails, record the first failing step, owner and next fix. Integration is complete when the uninterrupted run succeeds.

### Stage 3 · 4–6 January

A uses the same importer to load reviewed labels and automatic extractions into separate clean graphs. Compare the input records with the stored data. B runs the same query against both graphs.

| Observation | First investigation |
|---|---|
| Reviewed facts are stored correctly but the path is wrong. | B checks entity matching, traversal direction and date filtering. |
| The path is correct but the answer or citations are wrong. | B checks answer generation and passage references. |
| Only the automatic graph fails. | A compares extracted records with stored claims to distinguish extraction errors from import errors. |

In a test copy, remove R2 and its evidence link. Preserve the shared D1 passage supporting R1. The answer should identify the missing memory-to-GPU connection.

PM-1 agrees on a matching rule with the team and reports correct, extra and missed relationships, precision, recall and F1 for the reviewed passages. List ambiguities separately and give an example of each observed error type. PM-2 checks the conclusion, path, dates, citations and uncertainty against the key and explains each failure.

### Stage 4 · 7–8 January

| Acceptance input | Expected result |
|---|---|
| Development question as of 9 September 2024 | Cite D1 and D2. Follow R1 and R2 to H200. Use R3, R5, R6 and R7 to explain possible P5e expansion and P5en launch delays if the disruption constrains H200 supply. |
| Would all AWS services be equally affected? | Contrast R4 with R3. P5 uses H100 and P5e uses H200. The evidence cannot establish equal exposure across AWS. |
| Can we estimate the financial impact on Amazon? | Identify missing supply share, inventory, disruption duration and replacement costs. Give no unsupported loss estimate. |
| Repeat the original question as of 8 September 2024. | Exclude D2 and its claims. Explain why the remaining evidence cannot establish the AWS link. |

PM-1 freezes the reviewed labels and links each count to a passage and saved run. PM-2 saves the first answer for each check, including versions, graph source, question, cutoff, expected and observed paths, citations, conclusion, pass or fail, reason and error owner where applicable. Report each outcome individually.

A records exact input and code versions and clean rebuild instructions. B checks that a teammate can run the questions, change the cutoff and open every cited passage. If automatic extraction remains unreliable, clearly identify any reviewed-graph demonstration and report automatic results separately.

### Stage 5 · 9–11 January

A demonstrates one passage, extracted claim and Neo4j record. B rehearses the original question and cutoff change and records a backup. PM-2 coordinates a timed rehearsal with all four speakers and introduces the investor question on 11 January. PM-1 closes with measured results, remaining errors and the next evaluation.

For independent evaluation, reserve new documents and questions with undisclosed answer keys. A future Case B would require sites and production stages. Case C would require order IDs, quantities, units and option status.

[01 · Work plan](01-plan.md) · [02 · Product thinking](02-product.md) · [03 · Cases and sources](03-cases.md)
