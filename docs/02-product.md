# 02. Product Thinking & Handover

_Initial product direction, assumptions and next steps_

## 1. Purpose of this document

Version 0.1 gives the developers a starting point for the 8 January 2027 prototype. [01 · Detailed Work Plan & Deliverables](01-plan.md) sets the sprint scope and responsibilities. Beyond this sprint, the PM team should independently test the assumptions below and decide what to keep, change or replace. The developers will update the specification accordingly.

## 2. What problem are we trying to solve?

Imagine an Amazon shareholder hears that a Micron plant has stopped production. Should they worry about interruptions to existing AWS services or delays in adding capacity? They may have no idea which products connect the two companies.

The investor could read news reports, company announcements and financial filings, or ask a large language model (LLM). The hard part is connecting scattered evidence, determining which businesses are exposed and identifying what was knowable at the time. What new information would change the assessment? Interviews should establish how investors investigate these questions today and which steps take the most time.

Conventional retrieval-augmented generation (RAG) retrieves passages for a model to use in its answer. With two short documents, that may work well. Our research question concerns cases involving similar model names, multiple companies and changing disclosures. **Can a knowledge graph linking each relationship to its evidence help investors assess the scope of a risk more accurately and verify each step?**

## 3. How did we arrive at the current direction?

| Decision | Choice for v0.1 | Rationale |
|---|---|---|
| Which financial question comes first? | Trace product supply chains. | Ownership links are easy to verify, but the team wants to understand how production disruptions affect downstream businesses. |
| How much detail matters? | Keep individual products and model numbers. | Services from the same provider can use different chips and face different risks. |
| How should we handle time? | Filter evidence by the analysis date and preserve the status of each claim. | A later announcement can distort a historical answer. A preview can be mistaken for a launch. |
| Why keep the source text? | Link every relationship to the relevant passage. | Investors can check whether the wording supports the inference. |
| How large should the prototype be? | One scenario, two documents, one main question and two follow-ups, plus a date change. | Integrate by 3 January, evaluate by 8 January and present on 11 January. |
| Which sources qualify? | Allow official announcements alongside SEC filings. | Product announcements often specify configurations and launch status, making it easier to match models across companies. |

## 4. Current product hypotheses

All six hypotheses remain open. Counterexamples may warrant a change in scope, sources or research method.

| Hypothesis | Question for the PM team | Suggested test |
|---|---|---|
| H1 · Investors need to understand indirect effects. | How often does this need arise? Does the answer change what they investigate next? | Ask investors to reconstruct a recent event, their original question and what they did next. |
| H2 · Product details improve the analysis. | Do model numbers change the perceived scope of exposure? | Compare company-only answers with answers that identify products. Check whether readers can rule out unsupported connections. |
| H3 · A knowledge graph improves reasoning across documents. | Which links does each method miss or infer incorrectly? | Give an LLM the source text directly, then compare its answers with vector RAG and graph retrieval on the same questions and documents. |
| H4 · Time information improves historical accuracy. | Which conclusions change with the cutoff? | Ask the same question before and after an announcement. Check for later evidence and plans presented as completed events. |
| H5 · Public disclosures support a useful supply network. | How often can we verify the model, direction and date? How quickly do disclosures appear? | Sample companies and years. Record confirmed relationships, missing fields and labelling time. |
| H6 · Investors value evidence they can verify. | When do readers need a short citation, the original passage or a graph? | Try each format and ask readers to identify the evidence, the inference and the conditions still to verify. |

## 5. January prototype

**[Case A · Micron, NVIDIA and AWS](03-cases.md) is confirmed.** Each announcement supplies a necessary part of the path. The small set of passages lets us check cross-document retrieval, model matching, date filtering and citations.

> If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?

The disruption is hypothetical. Supply only the question and **9 September 2024** as the cutoff. The system must discover the intermediate products.

The [Micron announcement](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx) describes memory production and planned GPU use. The [AWS announcement](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/) identifies instance configurations and launch status. The [technical specification](04-spec.md) describes how each relationship links to its status, supporting passage and publication date.

### Example answer as of 9 September 2024

> The first thing to investigate is whether AWS can add AI computing capacity on schedule. [Micron](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx) said it planned for its 24GB 8H HBM3E memory to be used in NVIDIA’s H200. [AWS](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/) announced general availability of H200-based P5e instances and previewed P5en instances using the same GPU.
>
> If the affected plant makes this memory and a shortage limits H200 deliveries, AWS could face delays expanding P5e capacity or launching P5en. P5 uses H100, so this evidence does not establish the same exposure for P5.
>
> To assess the scale of any impact, check the plant’s product lines, Micron’s actual supply share, inventories and alternative sources. These announcements alone cannot establish an outage or quantify a loss.

### Follow-ups and date check

- **Would all AWS services be equally affected?** Use the H100 and H200 distinction to explain why the evidence cannot support an AWS-wide conclusion.
- **Can we estimate the financial impact on Amazon?** Identify missing inputs, including supply share, inventory, disruption duration and replacement costs.
- **Repeat the original question as of 8 September 2024.** The AWS announcement was still unavailable. Explain why the selected evidence cannot establish the AWS link at that cutoff.

These four checks test the workflow on known documents. They cannot establish investor demand, data coverage across companies or a consistent advantage over conventional RAG.

## 6. What should the PM team follow up on?

### January handover

| Stage | PM-1 · Data and evaluation | PM-2 · Product and research |
|---|---|---|
| 28–30 December | Label the selected passages manually, including direction, status, dates where stated and supporting text. Share one reviewed example with its passage ID early. | Maintain IDs and aliases, agree on the schema with both developers and run an independent LLM extraction. Reconcile differences with PM-1 and log unresolved labels separately. |
| 31 December – 3 January | Compare Developer A’s output with the reviewed labels. Flag missing or incorrect links that block integration. | Prepare answer keys for the main question and both follow-ups. Separate disclosed facts, conditional inferences and unsupported claims. Allow equivalent wording. |
| 4–6 January | Agree on matching rules and report correct, extra and missed relationships, precision, recall, F1 and error examples. | Score the conclusion, path, dates, citations and uncertainty. Explain failed checks and draft the presentation outline. |
| 7–8 January | Freeze the reviewed labels and link results to saved runs and passages. | Save the first answer for each acceptance check. Record expected and observed results, pass or fail, and the reason. Review findings with the team. |
| 9–11 January | Present the dataset, labelling method, results and a worked error diagnosis. | Coordinate the timed rehearsal and introduce the investor question. Cover motivation, progress, limitations and next steps in the presentation. |

### Longer-term research and product direction

PM-2 leads the next proposal. PM-1 maintains the labelled dataset and assesses whether new sources provide enough evidence for evaluation.

- **User research.** Interview investors about recent questions, how they verified answers and where they spent the most time.
- **Use case selection.** Revisit [Cases A–C](03-cases.md) and develop further proposals based on interviews. Potential topics include tracing funds in circular financing, detecting duplicate AI chip orders and checking data centre delivery milestones.
- **Data feasibility.** Sample disclosures across companies and years to estimate how often key relationships appear, what remains unknown and how much labelling costs.
- **Existing solutions.** Try the same questions in financial research tools and question-answering systems. Record which needs they meet and which claims still require manual verification.
- **Research contribution.** Choose a testable question, such as whether date filtering reduces the use of future evidence in historical answers.
- **Evaluation design.** Reserve independent documents and questions, define human scoring rules and compare conventional RAG, static graph retrieval and date-filtered graph retrieval under the same conditions.
- **Roadmap.** Use investor feedback, data availability and experimental results to prioritise questions and sources and identify features that can wait.

**For v0.2**, explain which hypotheses the evidence supports, which need revision and what to test next. If the team recommends a new direction, explain why and how it changes development scope.

[01 · Work plan](01-plan.md) · [03 · Cases and sources](03-cases.md) · [04 · Technical specification](04-spec.md)
