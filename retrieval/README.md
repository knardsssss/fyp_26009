# Developer B · Retrieval and QA

Start with the [living development plan and builder handoff](PLAN.md).

Use `dev-retrieval` and [start retrieval-dev](../README.md). Put implementation
in src/ and automated tests in tests/. This directory is a scaffold.

1. Build a disposable graph from both sources using the [contract](../shared/schema/graph_schema.md).
   The draft examples can test shape and direction before passages are available.
2. Accept a question and inclusive cutoff. Discover products from eligible facts.
   Check the comparison branch separately and cite every step.
3. Run the [acceptance cases](../shared/test_cases/expected_answer.json) in a
   test harness. Pass only the input fields to the application. Test the missing
   link on a copy. Document the query command and citation checks here.
4. Switch the connection to integration and repeat against A’s unmodified import.
