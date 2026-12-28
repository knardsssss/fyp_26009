# Shared contract

PM-2 maintains entity IDs, aliases, definitions and answer keys. PM-1 owns
source review and manual labels. Both developers agree on interface changes.
Keep the schema, examples, tests and docs/04-spec.md consistent in one change.
Record the reason, affected readers and migration steps in the review.
Keep independent extraction, temporary examples, pipeline output and reviewed
labels separate. Never use an answer key as runtime input.
