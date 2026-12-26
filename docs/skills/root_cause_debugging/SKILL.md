# Root Cause Debugging

For anything not obvious in the first few minutes, copy
`references/investigation-log.md` into the task notes and fill it in
as you go; when narrowing down, follow
`references/bisection-playbook.md`.

## Make the failure happen on demand

- Reduce the problem to the smallest reproduction you can run repeatedly before you change any code. Record the exact input, environment, and observed output.

- State what correct behaviour would look like for that reproduction. Debugging without an expected result turns into wandering.

- Check whether the failure is deterministic. Run the reproduction several times and note any pattern in when it passes and when it fails.

## Hypothesise, then falsify

- Write down at least two competing explanations for the failure before you test any of them. A single hypothesis invites confirmation bias.

- Design the cheapest check that can prove your favourite hypothesis wrong, and run that check first. Evidence against your idea is progress, not setback.

- Change one variable at a time between runs. Two changes at once destroy the information the run was meant to give you.

## Narrow the search space mechanically

- Bisect the change history when a regression appeared at a known good point. Let the tool find the introducing commit instead of reading diffs at random.

- Bisect the input when a large input triggers the failure. Halve it until the smallest failing case remains, then read that case closely.

- Bisect the code path with targeted logging or breakpoints at the boundaries between subsystems. Confirm which side of each boundary the corruption appears on.

- Read the actual error, stack trace, and versions in front of you before searching memory. Quote the decisive line in your notes so later reasoning stays grounded.

## Fix the cause, not the symptom

- Trace the bad value back to where it was created and fix it there. A guard at the crash site that hides corrupt data moves the bug, it does not remove it.

- Ask what else shares the root cause. Search for the same pattern elsewhere in the codebase and fix or report every instance.

- Keep the fix as small as the cause allows. Refactors during a bug fix hide the change that mattered and complicate review.

## Prove the fix and prevent the return

- Run the original reproduction and show it passing. Then run the surrounding test suite and show nothing else broke.

- Add a regression test that encodes the smallest failing case. Name it after the behaviour, not the ticket number.

- Report the root cause in one sentence, the evidence that identified it, and the check that now guards it. If the cause is still unknown, say so and describe the workaround as a workaround.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
