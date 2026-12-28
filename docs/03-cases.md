# 03. Investor Use Cases & Source Documents

## 1. Introduction

**Case A** is confirmed for January. The four team members will use the same hypothetical disruption and two real announcements to develop the answer, label the evidence and test the prototype. The investor supplies only the question and analysis date. The system must identify the products in between, explain how the risk could spread and flag gaps in the evidence.

For future cases, ask six questions. Would an investor ask this? Does the answer connect entities across documents? Which plausible mistakes could a graph help avoid? Is there enough public evidence? Can one person label the selected passages? Can the team reproduce the demonstration by the target date? Use these criteria alongside the [six product hypotheses](02-product.md).

## 2. Case overview

| Comparison | A · AI infrastructure | B · Semiconductor manufacturing | C · Aviation |
|---|---|---|---|
| Status | Confirmed for January | Future candidate | Future candidate |
| Companies | Micron, NVIDIA, AWS | Apple, GlobalWafers America, TSMC, Texas Instruments, Amkor | GE Aerospace, Boeing, Air India |
| Hypothetical event | Memory plant shutdown | Wafer shortage | Engine production bottleneck |
| Investor concern | Existing services versus future capacity | Whether suppliers can cover for one another | How many aircraft orders warrant attention |
| Official documents | 2 | 2 | 2 |
| Development difficulty | Moderate | Moderate to high | Moderate |
| Initial labelling estimate | 7 proposed links, 1–2 hours | About 10–15 links, 2–3.5 hours | About 8–12 links, 1–2 hours |

Estimates assume one person labels only the selected passages. Allow approximately 20 more minutes for review. Dashed arrows indicate plans or options. Dates and model names below are for reviewers. Keep model names out of the query unless they appear in the investor’s original question.

## 3. Detailed cases

### A · How could a Micron disruption affect AWS?

#### A1. Business scenario

An Amazon shareholder hears that a Micron plant has suddenly stopped production. They want to know whether the news warrants further investigation. They know neither which memory the plant makes nor which hardware AWS uses.

#### A2. Development question

> If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?

Use **9 September 2024** as the analysis date.

#### A3. Selected documents

- **26 February 2024 · [Micron announces volume production of HBM3E](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx).** The opening paragraph identifies the 24GB 8H HBM3E product and its intended GPU application. Distinguish production already under way from planned use.
- **9 September 2024 · [Amazon EC2 P5e instances are generally available](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/).** Use the launch announcement, the P5 and P5e GPU comparison and the P5en preview to identify each configuration and its status.

#### A4. Expected knowledge graph

These are the [seven proposed relationships](04-spec.md) for PM-1 to check against the passages.

```mermaid
flowchart LR
    M[Micron] -->|mass-produces| H[24GB 8H HBM3E]
    H -.->|planned component of| G[NVIDIA H200]
    E[EC2 P5e] -->|uses| G
    N[EC2 P5en] -.->|plans to use| G
    P[EC2 P5] -->|uses| O[NVIDIA H100]
    A[AWS] -->|offers| E
    A -.->|previewed| N
```

#### A5. Expected reasoning

1. Identify the relevant Micron memory. Leave open whether the affected plant produces it.
2. Match H200 across the announcements. Check each AWS instance’s GPU and launch status separately.
3. Distinguish the evidence needed to assess equipment deliveries, a future launch and the operation of existing services.

#### A6. Example answer

> As of 9 September 2024, the main question is whether AWS can add AI capacity on schedule. [Micron](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx) described planned use of its 24GB 8H HBM3E in NVIDIA H200 GPUs. [AWS](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/) said P5e instances were generally available with H200 GPUs and previewed H200-based P5en instances.
>
> If the disruption affects this memory and constrains H200 deliveries, AWS could face delays expanding P5e capacity and launching P5en. P5 uses H100, so the same path does not establish exposure for P5.
>
> The scale of the risk depends on the affected production lines, actual supply shares, inventories and alternative sources. Neither announcement establishes that existing customers would experience an immediate outage.

#### A7. Acceptance questions and development check

In addition to the development question, run these three checks for [January acceptance](01-plan.md).

| Input | What to check |
|---|---|
| Would all AWS services be equally affected? | Distinguish P5’s H100 from P5e’s H200 and explain the limits of the evidence. |
| Can we estimate the financial impact on Amazon? | Identify missing supply shares, quantities, inventory, disruption duration and replacement costs. Avoid a loss estimate. |
| Repeat the original question as of 8 September 2024. | Exclude the AWS announcement. Explain why the available evidence cannot complete the path to AWS. |

During Stage 3, remove the memory-to-GPU link and its support in a test copy. The answer should identify that gap. Two additional research questions remain available for later use. Could a service that has yet to launch be affected? How dependent is Amazon on Micron? The latter requires distinguishing indirect exposure from direct procurement and actual supply share.

#### A8. Limitations and open questions

The announcements connect model names but cannot identify the memory supplier for every GPU. Look for evidence of actual shipments and alternative sources. Could conventional RAG distinguish P5, P5e and P5en equally well? Would both methods recognise the evidence gap on 8 September?

### B · Can multiple factories reduce Apple’s risk?

#### B1. Business scenario

An Apple shareholder hears that Apple has added US chip manufacturing partners and that wafers may be in short supply. Could the factories cover for one another?

#### B2. Development question

> How much protection does Apple’s expanded US chip supply chain offer against a wafer shortage?

#### B3. Proposed documents

- **30 November 2023 · [Apple expands its US packaging partnership with Amkor](https://www.apple.com/newsroom/2023/11/apple-announces-expanded-partnership-with-amkor-for-silicon-packaging/).** Use the opening description of the new Peoria facility and nearby TSMC plant to establish the division of manufacturing and packaging work disclosed at the time.
- **6 August 2025 · [Apple increases its US commitment to $600 billion](https://www.apple.com/newsroom/2025/08/apple-increases-us-commitment-to-600-billion-usd-announces-ambitious-program/).** Find “300mm wafers” and “Packaging is the final”. Read these passages alongside the description of TSMC’s Arizona production to identify a shared wafer source and subsequent packaging plans.

#### B4. Expected knowledge graph

```mermaid
flowchart LR
    G[GlobalWafers America] -->|produces| W[300mm wafers]
    W -.->|planned for| T[TSMC Phoenix plant]
    W -.->|planned for| I[Texas Instruments Sherman plant]
    T -->|manufactures| C[Apple chips]
    C -.->|planned packaging and testing at| A[New Amkor Peoria plant]
```

#### B5. Expected reasoning

1. Trace both chip plants upstream to check whether they share an input and supplier.
2. Identify which sites supply wafers, manufacture chips or handle packaging and testing.
3. Compare disclosure dates to determine when the shared risk became identifiable.

#### B6. Example answer

> As of 6 August 2025, two Apple manufacturing partners could face the same wafer shortage. [Apple’s 2025 announcement](https://www.apple.com/newsroom/2025/08/apple-increases-us-commitment-to-600-billion-usd-announces-ambitious-program/) says TSMC’s Phoenix plant and Texas Instruments’ Sherman plant both plan to use 300mm wafers from GlobalWafers America. A shortage there could put both production schedules at risk.
>
> [Apple’s 2023 announcement](https://www.apple.com/newsroom/2023/11/apple-announces-expanded-partnership-with-amkor-for-silicon-packaging/) describes plans for Amkor’s new plant to package and test chips made at the nearby TSMC plant. Packaging capacity cannot make up for missing wafers. To assess whether one chip plant could cover for the other, check product specifications, qualifications, spare capacity and alternative wafer sources.

#### B7. Proposed follow-ups

| Investor question | What to check |
|---|---|
| Which upstream supplier could disrupt multiple partners? | Identify the source shared by both paths. |
| Which projects could suffer if the packaging plant is delayed? | Distinguish production stages and follow only the documented TSMC connection. |
| Was the shared risk apparent by the end of 2023? | Use only disclosures available then and identify the missing wafer source. |

#### B8. Limitations and open questions

The 2025 announcement covers most relationships, and Apple published both documents. Can suppliers corroborate the claims? A plant can handle multiple products. How can we avoid treating planned wafer supply and packaging arrangements as proof that the same batch of chips passed through both facilities?

### C · How many Boeing orders could an engine shortage affect?

#### C1. Business scenario

A Boeing shareholder hears that GE Aerospace faces bottlenecks delivering some engines. They want to know how many aircraft in Air India’s large order warrant attention and which delivery risks remain uncertain.

#### C2. Development question

> How could GE Aerospace’s production issues affect Boeing’s deliveries to Air India?

#### C3. Proposed documents

- **14 February 2023 · [Air India selects GE Aerospace to power record aircraft order](https://www.geaerospace.com/news/press-releases/commercial-engines/air-india-selects-ge-aerospace-power-record-aircraft-order).** Read the opening firm order details and the GEnx and GE9X descriptions. Check engine models and quantities against the aircraft selected for this order.
- **20 June 2023 · [Air India finalises an order for up to 290 Boeing jets](https://investors.boeing.com/investors/news/press-release-details/2023/Air-India-Finalizes-Order-for-Up-to-290-Boeing-Single-Aisle-and-Widebody-Jets/default.aspx).** Use the opening paragraphs on firm orders and options to verify aircraft counts and separate commitments from optional purchases.

#### C4. Expected knowledge graph

```mermaid
flowchart LR
    GE[GE Aerospace] -->|makes| X[GE9X]
    GE -->|makes| G[GEnx-1B]
    X -->|selected for this order| B[Boeing 777X]
    G -->|selected for this order| D[Boeing 787]
    A[Air India] -->|10 firm| B
    A -->|20 firm| D
    A -.->|option for 20 more| D
    A -->|190 firm| M[Boeing 737 MAX]
```

#### C5. Expected reasoning

1. Match engines to aircraft for this order. Keep engine counts and aircraft counts separate.
2. If the affected engine is unknown, calculate separate scenarios. Sum only firm orders with a documented connection.
3. Distinguish order volume from actual delays and identify what else is needed to assess delivery schedules.

#### C6. Example answer

> As of 20 June 2023, a GE9X bottleneck would warrant monitoring 10 Boeing 777X aircraft. A GEnx-1B bottleneck would warrant monitoring 20 Boeing 787s. If both engine families face constraints, the two paths cover 30 firm aircraft orders in total. [GE Aerospace](https://www.geaerospace.com/news/press-releases/commercial-engines/air-india-selects-ge-aerospace-power-record-aircraft-order) · [Boeing](https://investors.boeing.com/investors/news/press-release-details/2023/Air-India-Finalizes-Order-for-Up-to-290-Boeing-Single-Aisle-and-Widebody-Jets/default.aspx)
>
> Air India holds options for another 20 Dreamliners. The evidence about these two engines does not extend to the 737 MAX. Estimating actual delays requires engine inventory, delivery batches and aircraft assembly schedules.

#### C7. Proposed follow-ups

| Investor question | What to check |
|---|---|
| Is Air India’s entire order at risk? | Limit exposure to aircraft with a documented engine match. |
| What if Air India buys the additional 787s? | Exercising all 787 options would raise the count from 20 to 40. |
| Will all these aircraft be late? Can we estimate lost revenue? | Identify missing delivery dates, contract values and revenue recognition information. |

#### C8. Limitations and open questions

GE already gives some aircraft counts, so a single document might answer a simple quantity question. Does a graph reduce double counting when options are included? The announcements cover different stages of the same transaction. Verify each engine selection and keep it specific to this order.

## 4. Selection and future proposals

**January covers Case A only.** Each document supplies a necessary link, the labelling workload is small and the similar model names and publication dates expose common mistakes. Case B would suit a study of shared suppliers. Case C would suit a study of verifiable order quantities.

After January, PM-2 can use the eight sections above to draft Cases D–F. Start with what the investor could decide to investigate after reading the answer, then find supporting documents. If one passage answers the entire question, reconsider what a graph would add. Compare retrieval methods on the same sources and questions, documenting improvements and remaining errors.

[01 · Work plan](01-plan.md) · [02 · Product hypotheses](02-product.md) · [04 · Technical specification](04-spec.md)
