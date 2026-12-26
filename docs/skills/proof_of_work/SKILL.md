# Proof of Work

## State the claim before you verify it

- Write down what "done" means for this task before you start changing anything. Name the observable behaviour, the files that should exist, and the command that proves it.

- Separate what you changed from what you merely read or planned. Only the changed part needs proof, and only the changed part may be claimed.

- Treat your own summary as a claim to be checked, never as evidence. Evidence is a command output, a test result, a diff, or a file read back from disk.

- For anything bigger than a one-line fix, copy `references/claim-checklist.md` into the task notes before editing and fill it in as you go; a line you cannot fill in moves to its "Unverified" section instead of being deleted.

## Reproduce first, then fix

- Reproduce the reported problem before you fix it when the task is a bug. Save the failing output so the same check can show the change afterwards.

- Run the reproduction again after the fix and compare the two outputs directly. A fix that was never seen failing is a guess.

- Add or update a test that fails without your change and passes with it when the project has a test suite. Name the test in your report.

## Verify with the bundled checker

- Run `python3 scripts/verify.py <project-root>` from this skill folder before you report completion on any coding task. Pass each file you claimed to create with `--claim`.

- Read the verdict literally. `VERIFIED` lets you report done. `FAILED` sends you back to fix the named check. `INCONCLUSIVE` means you must say what could not be checked and why.

- Diff modes: default scans staged and unstaged changes plus untracked files. Use `--staged` before committing to scan only the index, and `--since <ref>` (e.g. `--since origin/main`) to scan committed branch changes (`git diff <ref>...HEAD`) during review. The secret/debug/TODO scan follows the selected mode. Outside a git repository the scan cannot run and the verdict is inconclusive, never verified.
- Pass `--test-command` when detection picks the wrong suite or finds none. Never skip the test run silently and never report tests as passing when they did not run.
- A project may pin defaults in `.nobluff.toml` at its root (`test_command`, `claim_files`, `exclude` scan-exclusion globs); flags override the config, and `--claim` adds to its `claim_files`. Unknown keys are an error, and the report names the config and its exclusions — an excluded path is skipped, never hidden.

- Fix every secret finding before you report anything else. Explain each debug leftover and each new TODO you keep, or remove it.

## Check the diff like a reviewer

- Read the full diff of your own change before you finish. Look for edits outside the task scope, accidental formatting churn, and files you do not remember touching.

- Confirm the change handles the edge cases the task implies, such as empty input, missing files, and the failure path of any external call you added.

- Revert or justify every hunk that does not serve the stated claim. Smaller diffs are easier to trust and easier to review.

## Report evidence, not adjectives

- Lead the final report with the verdict and the exact commands you ran. Quote the test result line and the diff summary instead of writing "all good".

- State plainly what remains unverified, such as hardware behaviour, a live service, or a platform you could not test on. Unverified is acceptable, hidden is not.

- Never write "fixed", "done", or "working" about anything you did not run. Write "changed" for unrun code and say what would prove it.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
