<!-- SPDX-License-Identifier: MPL-2.0 -->
# Mission: <component/task>

## Shared objective and acceptance

- Outcome and observable acceptance criteria (preconditions → user action → expected result, environment and evidence):
- Non-goals:
- Contract/schema revision and dependencies:

## Ownership and permissions

- Repo/selected worktree and baseline branch/HEAD/dirty/index/stash state:
- Lead PM / responsible PM / existing main Claude conversation:
- Allowed files; other active owners and excluded paths:
- Authorized external actions (commit/push/deploy only if applicable):
- Chosen model/effort, supported permission mode and other launch limits:

## Project checks and execution

- Mode: setup-only or scoped task. Authorized stage/deliverable: research / design / prototype / implementation / acceptance (select only what is authorized).
- Before editing, read this repo's instructions and the rules that apply to this change in full.
- Checks this repo requires, and its existing test/lint/build commands:
- Workflow: the project's own checks (default) / sd0x-harness, chosen by the user or required by the repo:
- sd0x-harness only: version/scope and readiness evidence. Product work waits until it is ready; do not change product code during setup-only work.
- Harness suggestion, only if one was made: outcome. Do not raise it again.
- Deliver only the authorized stage. For implementation work, choose architecture, code and tests within the agreed product constraints; research/design does not authorize implementation. Complete the required checks after final relevant edits and before any delivery action that they govern. Report each as passed, failed, not run (with the reason) or nonexistent; only a check that ran and succeeded is a pass. Where none exists, verify the change another workable way. Perform only authorized delivery, then stop editing and hand off. The PM does not prescribe algorithms or additional review rounds.
- For a technical blocker, try it first, then report the exact step, attempts, result and limit.
- Report contract changes to the PM before downstream integration. Preserve other owners' files.

## Evidence and delivery

- Required behavior/contract/integration checks:
- Unique handoff path outside product repos:
- Exact component revision, changed paths, original check results, blockers, and downstream inputs:

## Shared-team work only (omit for a small single-repo task)

- External team ledger / team entry / shared AC IDs:
- Canonical responsibility table and write/query/async maps: location, maintenance owner, revision (reuse existing docs):
- Contract target and this team's adopted version; upstream/downstream owners:
- Data/ID semantics and access-vs-query-scope questions to resolve by code inspection:
- Docs and durable product handover notes this owner must update in its repo:
- Integration owner / required inputs and impacted real success/error paths:
- Report contract changes with old/new revision and affected evidence; wait for PM-coordinated adoption. Do not expand visibility or permissions to fit an example.
- Review updated docs through this project's existing loop, checking code, maps, tables and contract at final revisions. Return original evidence and distinguish code inspection from runtime results.
- Do not copy the shared plan into this mission; link to the relevant entries and record only this team's assignment.

## Design/assets only (omit when irrelevant)

- Designer and implementer: Claude by default for each, or the user's choice; choice/evidence:
- Stage deliverable and authorization: research / design / prototype / implementation / deployment:
- User requirements and hard constraints (separate from PM suggestions):
- Assigned asset producer / engineering consumer / disjoint staging and product paths:
- Immutable READY manifest revision/hash and expected receipt/runtime evidence, if using an asset set:
