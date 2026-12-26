# Evidence Code Review

## Review the change, not the author

- Read the diff first and the surrounding code second. Judge each hunk against the stated intent of the change, and flag scope creep separately from defects.

- Read the tests that cover the changed code before you judge correctness. Missing coverage for new behaviour is itself a finding.

- Check the callers of every changed function, not only the function body. Most review misses live at the boundary between changed and unchanged code.

## Prove every finding

- Reproduce each suspected bug with the smallest input that triggers it before you report it. Attach the input and the observed output to the finding.

- Downgrade any finding you cannot reproduce to a question, and say what evidence would settle it. Never present a suspicion with the confidence of a fact.

- Verify each claim about library or API behaviour against the installed version or its documentation. Memory of an API is a hypothesis, not a source.

## Rank by consequence

- Order findings by what breaks for the user, starting with data loss, security exposure, and crashes, then wrong results, then performance, then style (see `references/severity-guide.md`).

- Give each finding a file and line reference, the triggering condition, and the smallest fix direction. A finding without a location is an opinion.

- Say explicitly when a category is clean, such as "no security findings in the changed lines". Silence reads as "not checked".

## Hunt the usual failure modes

- Check error paths for swallowed exceptions, unchecked return values, and partial writes that leave inconsistent state.

- Check every new input boundary for validation, size limits, and encoding assumptions. Treat file names, URLs, and user text as hostile until proven otherwise.

- Check concurrency and ordering assumptions wherever shared state, callbacks, or retries appear. Ask what happens when the same operation runs twice.

- Check resource cleanup on the failure path, including file handles, connections, locks, and temporary files.

## Pull-request mode

- When the change is a pull request, follow
  `references/pull-request-mode.md`: pin the head commit SHA,
  fetch the diff for that SHA, review it under the same evidence
  rules, and draft the full review text locally first.

- Post nothing to the pull request until the user has seen the
  exact draft and approved posting it to that specific PR.
  Approval to review is not approval to post. If the head SHA
  moved since the review, re-check every finding against the new
  head before posting, and never approve or merge as a side
  effect of reviewing.

## Close with a verdict

- End with one of approve, approve with comments, or request changes, and tie the verdict to the highest ranked finding.

- List what you did not review, such as generated files, vendored code, or areas needing a domain expert. A bounded review that says its bounds beats a vague total one.

- Keep the tone about the code and the evidence. Never sign the review with anything the user did not ask for.

## Available connectors

- [GitHub](/opt/hatch/connectors/github/CONNECTOR.md) for reading repositories, diffs, issues, and pull requests during a review.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
