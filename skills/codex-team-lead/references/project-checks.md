<!-- SPDX-License-Identifier: MPL-2.0 -->
# Project checks

Plain Claude Code is enough for every stage of this workflow. Use each project's own instructions, tests, review and verification. Unless a row below calls for sd0x-harness, do not look for it, ask about it, install it or change settings for it.

## Default workflow

1. Before editing, Claude reads the repo's instructions and the rules that apply to the change in full. It identifies the checks they require and the test, lint, build and CI commands that already exist.
2. It implements, tests and fixes, then runs the checks after the last relevant edit: every check the repo requires, plus the existing tests that cover the change even if nothing calls them mandatory.
3. The handoff lists each check with its command or reviewer, result, revision and original output.

| Result | Meaning and next step |
|---|---|
| Passed | It ran on the delivered revision and succeeded. |
| Failed | Fix it, or hand back the failure as open. |
| Not run | Give the reason. This includes a skipped step, an unavailable tool or reviewer, and a command that ran no tests. The check stays open. |
| None exists | Say so, then verify the change in a workable way, such as a focused test with tools the repo already has, or a reproducible scenario with its observed result. |

Only the first row is a pass. Substitute verification does not close a check that the repo requires. If the repo requires independent review, a person, tool, subagent or separate session that did not write the change performs it, as far as the repo's rules allow, and the original verdict is kept. If no such reviewer is available, the review is not run: tell the user and keep it open. If it requires none, record that rather than claiming a review.

## Decide per repo

| Situation | Workflow |
|---|---|
| The repo requires no particular harness and the user chose none | The default above |
| The user chose sd0x-harness for this repo, now or in an earlier choice that still stands | [Harness workflow](harness.md) |
| The repo's instructions or project settings require sd0x-harness, including a local setup that Claude loads there | [Harness workflow](harness.md) |
| The repo requires another workflow or gate | That workflow, with the same honest results |

A cached or merely enabled plugin, leftover files or an installation in another repo is neither a choice nor proof of readiness. If the repo's instructions conflict with what the user chose, ask which applies before changing product files.

Once a harness is chosen or required, missing readiness does not turn it back into the default workflow. Only the user can withdraw their choice, and only a change to the repo's rules removes its requirement. Existing projects that already use the harness keep doing so. Asking to install a missing required harness is not the optional suggestion below, and no answer leaves that repo blocked rather than on the default.

In multi-repo work, record the workflow for each repo. One repo's harness adds no requirement to the others, and their simpler checks do not relax it.

## When to suggest the harness

Suggest it at most once per task, and only when the work is unusually complex and the benefit is concrete: for example, a breaking change across services combined with a data migration. Several teams or repos alone are not a reason.

State why it helps here, what it costs (setup that writes files and settings into each chosen repo, restarts, its [runtime and reviewer requirements](https://github.com/sd0xdev/sd0x-harness#quick-start), and extra review time and usage), and that it is optional. Keep working with the default workflow meanwhile. If the user declines or does not answer, continue that way and do not ask again, including after a resume or PM change. Record the suggestion and its outcome in the mission or ledger. If you cannot tell whether it was already made, do not raise it.

Install or change settings only after the user explicitly agrees, and only in the repos they named. If they agree during the work, finish the current edit and stop product changes in that repo, complete the setup, then continue there under the harness; its gates cover the whole change.
