# 6 · Evaluate retrieval, answers and the demonstration

**6–8 January · Presentation 9–11 January** · [Roadmap](../PLAN.md)

**January question.** Can we trace a hypothetical disruption across two
disclosures, show each source and explain how the conclusion changes with
available information? These known examples establish functional behaviour.
Claims about comparative quality require independent questions and documents.

## Before inspecting model answers

- [ ] With PM-1 and PM-2, agree on required and optional claim tuples,
  acceptable alternative paths, comparison claims, supporting passage IDs,
  unacceptable conclusions and acceptable abstentions for each case.
  Freeze versions. Never pass labels, sample numbering or answer keys to
  the application. Keep the provisional fixture separate from human review.
- [ ] Build a test harness under `retrieval/tests/` with offline scoring
  helpers. Only send question and date plus permitted same-run history.
  Save the first response, including failures. Log graph source, run ID,
  horizon, versions, parameters, path trace, evidence IDs, answer, timing
  and diagnostics. Keep generated results in the agreed ignored run folder.
- [ ] Run B's fixture, the reviewed graph when available and A's automatic
  graph separately. For extraction errors compare missing or extra claims
  before traversal. For retrieval errors inspect mentions, paths and context.
  For reasoning errors inspect cited statements against their source text.

## Report by case

Run the [four acceptance cases and missing-link diagnostic](../../shared/test_cases/expected_answer.json).
Run the diagnostic on a copy, locating the claim by tuple. Preserve the
shared paragraph. Save an expected-versus-observed row for every run.

| Measure | Calculation or review rule |
| --- | --- |
| Entity resolution | Compare explicit names and roles to reviewed IDs. Distinguish a recognised company from a connected one. |
| Essential claim recall | Required tuples retrieved divided by required tuples. Also report which required tuples were absent from the input graph. |
| Claim precision | Retrieved tuples judged essential or useful divided by all retrieved tuples. Mark unknown if labels are incomplete. |
| Complete path coverage | Required dependency chains fully supported divided by chains required. Count accepted alternatives once per requirement. |
| Citation correctness | Check claim–passage membership automatically. Independently check wording, tense, locator and scope with a reviewer. |
| Negative cases | Record whether the system abstained correctly, the first missing link and any leaked later evidence. |
| Answer quality | Score the conclusion, distinctions between statuses, conditions, unknowns and unsupported claims separately. |

Use distinct four-field tuples for claims and ordered steps for paths.
Show raw counts. A zero denominator is N/A. For missing paths, score correct
abstention directly. Separate retrieval on available claims from end-to-end
recall against reviewed evidence. Do not pool fixture and automatic results.

## Justify the few parameters

- [ ] Compare three, four and five logical hops on the same inputs. Four
  matches the length of the known chain. Report any added paths, failures,
  claims, expansions and latency. Include a synthetic longer path. Do not
  claim that four is optimal for unseen questions.
- [ ] Switch shared-passage expansion off and on. Count both distinct
  passages and claims. On this fixture, R4 adds a structured comparison
  while its paragraph is already cited by R3. Test a second fixture where
  overlapping support genuinely adds a new passage.
- [ ] Capture a simple all-passages comparison on the same two documents
  if time permits. With only five paragraphs this is an important control.
  Keep model, question, disclosure horizon and answer rubric fixed. Do not
  attribute a quality gain to graph retrieval from a single example.

## Presentation and backup

On 9–10 January prepare the live commands, verified outputs and labelled
backup. Rehearse switching runs before presenting on 11 January. Show the
8 September partial path, both 9 September paths, the P5 comparison and
the exact supporting text. Explain why disclosure time differs from
validity and why no financial estimate follows. Report whether the demo
uses automatic, reviewed or provisional records. Include failures and the
first failing stage. Move to [the research comparison](07-agent.md) after
the baseline and evaluation process are stable.
