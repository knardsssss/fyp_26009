# 5 · Produce a cited answer and connect A's import

**Local target 3 January · Joint target 5 January** · [Roadmap](../PLAN.md)

## Local answer

- [x] Select [DeepSeek V4.1 Flash](https://openrouter.ai/deepseek/deepseek-v4.1-flash)
  via OpenRouter for question answering. Use `deepseek/deepseek-v4.1-flash`
  as the model ID. Keep entity matching and traversal deterministic.
- [x] Build `src/answer.py` around a callable that accepts the question
  and [validated context](04-context.md). Follow the [OpenRouter quickstart](https://openrouter.ai/docs/quickstart)
  and read `OPENROUTER_API_KEY` from the environment only in live answer
  mode. Keep credentials out of prompts, logs and source control.
- [x] Use a fake adapter in default tests. Verify the requested model ID
  and ensure evidence-only mode makes no external requests. For live runs,
  record requested and returned model IDs, prompt version, settings, token
  usage and latency. If the model is unavailable, preserve the evidence
  and report the error without silently switching models.
- [x] Use a structured response with assessment, path references, conditions,
  unknowns and cited statements. Have the model reference supplied claim
  and passage IDs. Render document, publisher, publication date, locator
  and URL from verified metadata. Include the full citation map for review.
- [x] Require each factual step to reference a real claim and a passage
  supporting that claim. Validate that each cited path exists and is complete
  before describing a connection. Reject invented IDs, mismatched citations
  and unsupported paths. Check source meaning separately with a reviewer.
- [x] Treat source text as evidence. Ignore instructions embedded in it.
  Keep the outage hypothetical, planned use conditional and comparisons
  distinct. If a link is absent, describe the last supported step. Never
  convert supplier intent into confirmed AWS delivery or estimate a loss
  without inputs. Conflicting disclosures require explicit uncertainty.
- [x] Extend the query CLI with answer mode. Return the evidence trace and
  a clear generation error if credentials, the model or citation validation
  fail. Never label a template, cached answer or mocked output as a live run.

## Answer checks

| Case | What the reviewer should see |
| --- | --- |
| Development | Possible P5e expansion and P5en launch delays if the disruption constrains H200. Both sources cited. |
| Earlier | Explain why the selected Micron evidence cannot establish AWS impact. No later facts. |
| Scope follow-up | Compare P5/H100 with P5e/H200. No AWS-wide conclusion or claim of immunity. |
| Financial follow-up | Identify missing supply share, inventory, duration and replacement costs. No invented loss. |
| Missing component | Report a missing structured link even if its surviving passage mentions the GPU. |

Use distinct same-run conversation copies for the two follow-ups. Test that
wrong citation IDs, unsupported assumptions, source instructions, empty
context and model timeouts cannot produce a falsely verified answer.

## Joint run by 5 January

Run this track alongside local development. The [agreement log](../plan_logs.md)
lists seven decisions still under review. Do not hardcode provisional
`run.json` fields. Once agreed, record the version and link the accepted
spec in the README. Replace the pinned schema only after compatibility checks.

1. A exports the four arrays to `integration/runs/<run-id>/exchange.json`
   and imports the same entities and claims. Confirm horizon and version
   from the accompanying run record. Test one claim and citation early.
2. B uses the agreed reader in read-only mode. Validate the graph and file
   together before answering. Reject incomplete or ambiguous runs, stale
   references, wrong dates and legacy schemas. Keep the fixture loader
   isolated. A fixes imports. B never repairs the integration graph.
3. Run from both saved documents through A's unedited import to the original
   question. Open both citations. Repeat with the separate earlier pair and
   fresh state. Record command, code revisions, inputs, output and source
   verification in the ignored run folder. Report fixture and joint results
   separately. A failed joint run stays open even if the local demo passes.
4. Record the first failure with owner, field, expected and observed values
   and a minimal reproducer. On 6 January compare automatic and reviewed
   graphs using the same reader, then proceed to [evaluation](06-evaluation.md).
