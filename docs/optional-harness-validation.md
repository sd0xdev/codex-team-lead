# Optional harness and default checks validation

Date: 2026-12-27. Release target: v0.6.0, based on v0.5.0 (`54d3f30`). Scope: using the skill without sd0x-harness, choosing or requiring it per repo, and confirming a conversation before acting on it.

## Scenario walkthrough

An agent that had not worked on the change read a fresh installation and decided each case from its text. This is a **document walkthrough**, not a live delegated task. Its decisions are below; the gaps it found that could cause a wrong action were then fixed in the instructions and covered by document review, not by a second walkthrough.

| Scenario | Decision |
|---|---|
| New user, one repo with tests, no plugin | Plain Claude Code and the repo's own tests. The harness is not mentioned. |
| Repo without tests or CI | Recorded as nonexistent. The change is verified by a focused test or reproducible scenario. |
| Handoff says "passed", but the output shows 0 tests | Not run. It returns to the same conversation. |
| Four teams, additive change | No suggestion. |
| Breaking change across services with a data migration | One suggestion with reason and cost. With no answer or a refusal, work continues and a later PM does not ask again. |
| User agrees for one of three repos | Only that repo is set up and gated. |
| Harness chosen or required, but not ready | `setup blocked` for product work there. No silent downgrade; other repos continue. |
| Plugin cached for another repo | Ignored. |
| One repo requires the harness, another has only its own tests | Each keeps its own workflow. |
| Same session ID, checkout and owner, different display name | Continue the same conversation. No restart or resend. |
| Same display name, different session ID | Do not send. Find the recorded session. |
| Dispatch record missing after a restart | Look for the mission and its effects in the conversation, Git and files at the recorded path before any send. |
| Required independent review with no reviewer available | Not run and still open. The user is told. |

## Checks that ran

- **Offline tests:** 80 runner, waiter, model policy and probe tests and 7 installer tests passed on Python 3.9 and 3.12. The new watcher tests fail on the v0.5.0 watcher.
- **Real CLI without plugins:** Claude Code 2.1.355 ran in an isolated configuration with no added plugins, a synthetic repo and a local mock API. The runner launched it, the probe read approval and idle states, and the watcher reported an approval, two finished turns and the exit. The v0.5.0 watcher missed those finished turns because it expected an `agentctl` status line or a few specific words near the bottom of the screen.
- **Harness installation commands:** the two project-scope commands in the README succeeded in that isolated configuration and wrote only project settings.

## Not run

No paid model, real account, Remote Control connection or delegated product task was used, and the harness's own setup and gates were not exercised in a target project. Suggestion, consent and multi-repo behavior depend on Codex following the instructions and were only walked through.
