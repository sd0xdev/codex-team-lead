![Codex Team Lead: a blue Codex terminal with a conductor's baton directs three orange Claude Code terminals for web, code and data](docs/assets/codex-team-lead-banner.webp)

# Codex Team Lead

**One Codex conversation leads a team of Claude Code conversations.**

English | [繁體中文](README.zh-TW.md) · [Install](#install)

**30-second concept film** · An event sells out. Codex coordinates work on the signup page, waitlist API, and notification emails. You decide how long to hold a spot.

https://github.com/user-attachments/assets/033644f1-ba42-4b2b-9162-3b6d5afb805c

Formerly **Codex Dev Team**. The `$codex-dev-team` skill name [still works](#keep-using-the-old-name). The [blog introduction](https://blog.sd0x.dev/blog/codex-dev-team-en/) covers the workflow, intended audience and practical examples.

Codex handles product goals, business rules, scope, dependencies, and user-scenario acceptance. Claude Code chooses the architecture and handles implementation, tests, and the review and verification each project requires. Plain Claude Code is enough; the [sd0x-harness](https://github.com/sd0xdev/sd0x-harness) plugin is optional.

Start with one Claude conversation for a focused task. Add more when the work spans **related features or components that need joint integration**—for example, a web app, API service, and shared SDK across three repositories. Keep unrelated work in separate Codex conversations.

```mermaid
flowchart TD
    User[You: outcome and boundaries] --> PM[One Codex PM conversation]
    PM --> A[Claude conversation A: API]
    PM --> B[Claude conversation B: SDK]
    PM --> C[Claude conversation C: Web app]
    A --> HA[API project's checks]
    B --> HB[SDK project's checks]
    C --> HC[Web project's checks]
    HA --> I[Codex: user scenarios + integration acceptance]
    HB --> I
    HC --> I
```

This is a **Codex skill**, with Python helpers for individual Claude runs. Codex coordinates the conversations; there is no hidden fleet scheduler or automatic cross-session chat. Any reviewer conversations a project's workflow starts are separate from the PM conversation.

## Install

Requirements: Codex with skills support, Python 3.9+, Git, tmux, and an authenticated Claude Code CLI on macOS or Linux. Choose an available model for your account. There is no hard-coded model or subscription policy.

Install one skill name: `codex-team-lead`, or `codex-dev-team` if you want to [keep the old name](#keep-using-the-old-name). Both contain the same skill, so having both offers Codex duplicate choices. Neither needs a Claude Code plugin.

In Codex, ask the built-in installer:

```text
Use $skill-installer to install the skill at
https://github.com/sd0xdev/codex-team-lead/tree/v0.6.0/skills/codex-team-lead
```

Or install a versioned checkout yourself:

```bash
git clone --branch v0.6.0 --depth 1 https://github.com/sd0xdev/codex-team-lead.git
cd codex-team-lead
python3 install.py
```

`install.py` copies only the skill into `~/.agents/skills`. Use `--target /path/to/skills` for another Codex skills root, including a custom `$CODEX_HOME/skills`, and `--dry-run` to preview. It does not install Claude, sign you in, modify Codex settings, or install any plugin. Start a new Codex session if the skill is not yet listed.

An identical installation is a no-op. A differing copy is refused unless you pass `--update`, which first backs up the entire old directory beside the skills root, under `.codex-team-lead-backups` or `.codex-dev-team-backups`, and prints its location. Other skills are untouched.

### Keep using the old name

If your prompts use `$codex-dev-team`, you can keep it. The old name is a complete skill with the same features and does not need the new one.

- **Existing installation:** [update it](#updates-and-removal) from a v0.6.0 checkout. When the skills root holds only the old name, that copy is backed up and updated in place. Files you added or edited inside the skill are kept only in the backup, so copy them back if you still need them.
- **New installation:** from the checkout above, run `python3 install.py --name codex-dev-team`, or give `$skill-installer` this address:

```text
https://github.com/sd0xdev/codex-team-lead/tree/v0.6.0/skills/codex-dev-team
```

To switch names, install the new one with `python3 install.py --name codex-team-lead`, adding `--target` if the old one is in another root. Then move the old `codex-dev-team` directory out of the skills root and keep it until you have copied over any changes you made to it. Run records and Claude conversations are stored elsewhere and continue to work under either name.

### Earlier releases

v0.5.0 and earlier have only the old name and require sd0x-harness in every project. To stay on one, follow the README of that tag, such as [v0.5.0](https://github.com/sd0xdev/codex-team-lead/blob/v0.5.0/README.md). After updating, projects that already use the harness keep using it.

## Project checks and optional sd0x-harness

**You do not need a Claude Code plugin.** Claude reads each project's instructions and runs the tests, review and verification it already requires. The handoff lists each check as passed, failed, not run or nonexistent, with its output. A missing or skipped check is never reported as a pass; where a project has none, Claude verifies the change another workable way and says so. See [project checks](skills/codex-team-lead/references/project-checks.md).

[sd0x-harness](https://github.com/sd0xdev/sd0x-harness) adds a stricter workflow if you want one: required independent review and verification after every final edit, with reminders when a step is still open. You can choose it for any repo, and repos that already require it keep doing so. Codex may suggest it once for unusually complex work, such as a breaking change across services with a data migration. It explains the reason and cost, and carries on without it unless you agree. Nothing is installed without your consent.

To use it, meet its [runtime and reviewer requirements](https://github.com/sd0xdev/sd0x-harness#quick-start), then run this in each chosen repository:

```bash
claude plugin marketplace add sd0xdev/sd0x-harness --scope project
claude plugin install sd0x-dev-flow@sd0xdev-marketplace --scope project
```

Start a new Claude Code process, run the full `/project-setup` inside Claude, then restart and verify that its rules, hooks and runners are effective. Codex can coordinate this as a setup-only task. In a repo that uses the harness, product work waits until it is ready; a gap is reported as `setup blocked`. See the [harness procedure](skills/codex-team-lead/references/harness.md) and the [validation record](docs/optional-harness-validation.md) for both paths.

## Use it

In a Codex conversation with access to your project:

```text
Use $codex-team-lead to implement pagination in this API.
Agree the acceptance criteria and delegate implementation to Claude Code.
Use my selected model and permission mode. Run this repo's required checks
and review the final handoff and evidence. Do not push or deploy.
```

Codex records a mission, verifies prerequisites, and starts an owned tmux/Remote Control session. It checks the actual session and model before dispatching. Claude implements and completes the project's checks. Codex then accepts the agreed product scenarios and references the original check results, without adding a competing technical review loop. RC can remain available for you to inspect the conversation. If you explicitly choose non-RC execution, the helper supports recorded print-mode runs.

## Optional automatic model selection

Introduced in v0.3.0.

Configure once with the [minimal JSON template](skills/codex-team-lead/assets/model-policy.example.json), replacing the placeholder IDs with models available to you. Keep it outside the skill and product repos, then set:

```bash
export CODEX_DEV_TEAM_MODEL_POLICY='/absolute/private/path/model-policy.json'
```

Tell Codex to use that policy. The PM classifies each mission and supplies `--stage research`, `design`, `acceptance`, `development`, or `test-writing` on launch/resume, without asking for a model every round. Executing existing tests and checking results is **acceptance**; adding/modifying tests alone is **test-writing**; code changes plus tests use **development**.

The order is this run's explicit `--model` > an enabled matching quota rule > the stage model. With no applicable configuration, launch still requires `--model` and resume retains the previous choice. Model IDs, quota strategy, freshness, thresholds, and the pressure model are user-controlled. Missing/stale usage falls back to the stage; a fresh exhausted shared quota blocks a new run because changing models cannot restore it. Quota handling is disabled in the minimal example. No credentials or private usage API are needed.

An optional personal example uses Fable 5.2 for research/design/acceptance and Opus 5.5 for development/test-writing, with Opus 5.5 under predicted quota pressure. These are illustrative display names, not bundled defaults or guaranteed CLI IDs. See the [configuration guide](skills/codex-team-lead/references/model-selection.md) for both quota strategies, snapshot format, and the seven-day example where 60% usage at day 2 versus day 6 leads to different decisions.

The guide also demonstrates the same recorded session progressing through **research → development with tests → a separate acceptance phase**, with inherited effort, RC and permission settings and fresh actual-model readback. A same-session acceptance phase does not replace an independent reviewer where the project requires one. Changes happen only after the previous process exits; no background model switching or automatic cross-session injection is introduced.

## Product PM, team ownership and design

Codex defines what users should observe and the boundaries that must hold. Claude owns technical decisions and the project's checks. When a product scenario fails, the PM returns expected versus observed behavior to the original Claude conversation; it does not take over implementation or prescribe extra review rounds. Required repository gates remain applicable. See [product acceptance](skills/codex-team-lead/references/product-acceptance.md).

Small tasks and revisions stay with the original Claude dev; independently deliverable work gets its own resumable conversation. The lead PM can manage several devs directly or, where the host supports it, assign sub-PMs that each manage one or more devs. The shared ledger has one row per dev, with one responsible PM for dispatch and waiting. A PM can hand over while Claude keeps running; changing the Claude dev requires stopped writes and a verified baseline.

Claude investigates technical blockers first. The PM supplies missing information and steps in only when that fails and it has a workable, authorized method, then returns the work to the original dev.

For visual work, Claude designs and implements by default. You can choose Codex for either role separately, with an explicit handover and one implementer at a time. A design-only request does not authorize development or deployment. Optional asset sets use immutable revisions, engineering receipts and runtime acceptance, with no private asset-plugin dependency. Read [design and asset handoff](skills/codex-team-lead/references/visual-design.md) and the [Claude skill selection guide](skills/codex-team-lead/references/claude-skill-guide.md).

Completed idle RC conversations stay available by default. Archive happens only when requested, and requires a verified remote outcome; local exit alone is insufficient. See [archive guidance](skills/codex-team-lead/references/remote-archive.md).

## Check and continue sessions

Codex passes on only what changed and checks known sessions together. An optional read-only probe reads the sessions you name through the installed Claude CLI, without calling a model or printing other sessions:

```bash
python3 '<skill-dir>/scripts/claude_probe.py' --session '<uuid-A>' --session '<uuid-B>'
```

It separates unknown, not found, awaiting approval, needs attention, possible draft, busy, idle and done. Draft checks also need the recorded terminal pane, taken from a run directory or given explicitly. A reading tells Codex what to inspect next; it is not acceptance.

Choose a durable directory for work you may resume. Codex identifies a conversation by its session ID, owner, checkout and current entry point. A display name is only a label, so a different name alone never causes a restart or resend. After reopening, Codex checks the host and processes, Git state, last dispatch and actual writes before continuing. If something is missing it investigates instead of resending. See [session continuity](skills/codex-team-lead/references/session-continuity.md), including how to continue a session started natively without widening its recorded limits.

## Coordination records

For teams sharing data, contracts, or service dependencies, the PM keeps one external [team ledger](skills/codex-team-lead/assets/templates/team-ledger.md), while canonical architecture/contracts and durable product handover notes stay in their repos. Reuse existing records rather than duplicate them. Track data ownership and actual write/query/event paths, each team's adopted contract and revision, and a named owner's [integration record](skills/codex-team-lead/assets/templates/integration-record.md) for the exact tested combination.

When PMs share a checkout, identify the physical worktree and active writers before assigning edits. Queue overlapping writes until the outgoing owner releases the scope and the incoming owner confirms the current workspace state.

Contract changes invalidate only affected evidence for the new target, preserving historical results; updates are delivered at the existing safe session boundaries. Recovery reconciles the ledger with original session metadata and evidence before any dispatch. Small single-repo changes still use only the ordinary mission/handoff. See the [coordination procedure](skills/codex-team-lead/references/team-coordination.md), [complete synthetic example](skills/codex-team-lead/references/team-example.md), and [document walkthrough results](docs/coordination-validation.md). The delegation and session rules have their own [walkthrough](docs/delegation-validation.md). These coordination resources were introduced in v0.2.0.

## Scenarios and examples

These are example workflows, not claims of benchmark results or completed customer projects.

### 1. A focused feature in one repository

**Task:** add cursor pagination without breaking existing API consumers.

One Codex PM defines compatibility, ordering, and boundary cases. One Claude conversation changes the API and tests, completes the repo's required checks, and hands back evidence. Codex checks the acceptance criteria and sends a bounded revision if needed. More conversations are unnecessary when one owner can finish the work coherently.

### 2. Three projects that must work together: web + API + SDK

**Task:** introduce a searchable activity page backed by a new API and a shared client SDK.

```text
Use $codex-team-lead to coordinate these related repositories:
- /workspace/activity-api: endpoints, pagination, and API tests
- /workspace/client-sdk: typed client and contract tests
- /workspace/web-app: activity page, loading/error/empty states

Keep one Codex PM conversation and use one Claude conversation per repository.
First agree the shared API contract. Follow each project's own checks.
Parallelize independent work after the contract is stable. Track exact component
revisions, then verify the real web → SDK → API path in a local test environment.
No publishing, push, or deployment is authorized by this request.
```

| Conversation | Owns | Handoff to integration |
|---|---|---|
| Claude API | API repo, schema, endpoint behavior | Contract revision, local endpoint, check results |
| Claude SDK | SDK repo, request/response types, client errors | Exact SDK revision, compatibility tests, check results |
| Claude Web | Web repo, UI and user-visible states | Exact app revision, UI tests, check results |
| Codex PM | Shared decisions, dependencies, acceptance | Verified component versions and end-to-end result |

An API contract change goes through Codex and is relayed to affected conversations. Consumers may use clearly labeled fixtures while waiting, but fixtures do not prove real integration. Once component owners stop editing, the designated integration owner wires the exact revisions together. Codex verifies required success and failure paths. Three green unit-test suites alone do not mean the feature is integrated.

### 3. Related services and a compatibility rollout

**Task:** change an event schema used by a producer and two consumers.

Codex fixes the compatibility contract and rollout order. Separate Claude conversations own producer, consumer A, and consumer B. They test old/new payload compatibility within each repo's checks. Codex verifies the full event path and records which rollout stages are validated. Deployment remains a separate, explicitly scoped action. If this also involved a risky data migration, Codex could suggest sd0x-harness once; you decide.

### 4. Related modules in one monorepo

**Task:** update checkout UI and its payment adapter together.

Use separate Claude conversations only with disjoint file ownership, or user/project-selected isolated worktrees and one integration owner. Shared generated types, lockfiles, and Git operations must have a single owner. If that separation costs more than it saves, use one Claude conversation and execute sequentially.

## What the skill keeps track of

- Each conversation's repo, owned files, run directory, Claude session ID, tmux socket/pane, model, and authorization.
- Each project's required checks and their original results after final edits, plus harness readiness where one is in use.
- Shared contract revisions, dependencies, blockers, and component handoffs.
- Separate outcomes for local tests, review, verification, CI, deployment, runtime readback, and integration acceptance.

The runner verifies the chosen permission mode against the installed CLI on launch/resume, records the supported choices, and stops on unsupported or unrecognized help without silently choosing another mode. It refuses permission bypass, does not reuse run directories, and prevents blind initial mission replay. The watcher is read-only, deduplicates stop events, and preserves unsent prompt text. A stopped event, exit code, or “done” message is never acceptance by itself.

## Updates and removal

Public releases are curated by the maintainer; there is no automatic synchronization or fixed lag. See the [changelog](CHANGELOG.md) for what changed. To switch an existing checkout to v0.6.0:

```bash
git fetch --depth 1 origin tag v0.6.0
git switch --detach v0.6.0
```

Then use the command for the way you first installed the skill. `$skill-installer` uses a different skills root and does not replace an existing skill itself.

```bash
# Installed with install.py in its default root
python3 install.py --update

# Installed with $skill-installer in its default root
python3 install.py --target "${CODEX_HOME:-$HOME/.codex}/skills" --update
```

If you originally chose a custom skills root, pass that same path: `python3 install.py --target /path/to/skills --update`.

A checkout of the earlier `codex-dev-team` repository works too; GitHub redirects its address. Start a new Codex session after updating. Inspect the printed backup path before removing it. To uninstall, remove only the `codex-team-lead` or `codex-dev-team` directory from the skills root you selected; this does not remove plugins or runtime artifacts from your projects.

## Limits and validation

The helpers are tested offline with synthetic Claude/tmux fixtures. Terminal-state detection is heuristic; unsupported UI formats may require manual inspection. Authentication, account model availability, RC connectivity, paid execution, and actual multi-project delivery must be verified in your environment. More concurrent sessions can cost more; the skill imposes no private quota policy and makes no automatic speedup guarantee.

Run the tests without contacting a model:

```bash
python3 -m unittest discover -s skills/codex-team-lead/scripts -p 'test_*.py'
python3 -m unittest discover -s tests -p 'test_*.py'
```

Edit only `skills/codex-team-lead`; `python3 tools/sync_legacy_skill.py` generates the old-name copy, and CI checks that they match. See the [rename and installation checks](docs/rename-validation.md), [release procedure](docs/RELEASING.md) and [changelog](CHANGELOG.md). Runtime artifacts can contain project data and should stay outside this repo.

## License

[MPL-2.0](LICENSE). When distributing modified covered files, their source remains available under MPL-2.0; separate files in a larger work can use other licenses. See [Mozilla's FAQ](https://www.mozilla.org/en-US/MPL/2.0/FAQ/). The optional sd0x-harness plugin is distributed separately under its own license. This community project is not an official OpenAI or Anthropic product.
