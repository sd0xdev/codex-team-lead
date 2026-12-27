# Changelog

## 0.6.0 — 2026-12-27

- Rename the project to **Codex Team Lead**, in the repository `sd0xdev/codex-team-lead`. The recommended skill name is now `codex-team-lead`.
- Keep `codex-dev-team` as a complete skill that installs and works on its own. It is generated from the new one, and CI rejects any difference beyond the name.
- Add `install.py --name`. A new installation uses the new name; where only the old name is installed, `--update` backs it up and updates it in place.
- Make sd0x-harness optional. Plain Claude Code and each project's own tests, review and verification are now the default, with no plugin to install, check or configure. Repos that chose or require the harness keep its full readiness and gates.
- Report every required check as passed, failed, not run or nonexistent, with evidence. Where none exists, verify the change another workable way.
- Suggest the harness at most once, only for unusually complex work with a concrete benefit, and install nothing without explicit agreement. Each repo in a multi-repo task keeps its own workflow.
- Fix the event watcher missing finished turns in Claude Code sessions without an `agentctl` status line. It now recognizes the native end-of-turn line and spinner, including in a mostly empty terminal.
- Read applicable rules in full before acting. Confirm a conversation's owner, session ID and current entry point before opening, dispatching or recovering; a different display name alone never causes a restart or resend.

## 0.5.0 — 2026-12-23

- Let a lead PM manage several Claude devs directly or through sub-PMs that each manage one or more devs. The ledger now has one row per dev with one responsible PM.
- Separate changing the PM, which can happen while Claude runs, from changing the Claude dev, which requires stopped writes and a verified baseline. Add limits for technical exchanges between devs.
- Add an optional read-only probe that checks named sessions in one query, and guidance for continuing natively started sessions within their recorded limits.
- Keep resumable work in a durable directory, and check host, processes, Git state, last dispatch and actual writes before continuing.
- Clarify the research, design, development and acceptance stages, when a PM may step in on a technical blocker, and separate choices of designer and implementer. Claude remains the default for both.

## 0.4.1 — 2026-12-07

- Document how PMs sharing a checkout check active writers, queue overlapping assignments and transfer ownership before dispatch.

## 0.4.0 — 2026-11-24

- Focus Codex on product scenarios and business acceptance while Claude owns architecture, implementation and its required technical review/verify loop.
- Add optional per-team sub-PM coordination with a persistent main Claude conversation, a sole dispatch owner and explicit ownership handover.
- Add Claude-designer defaults, scoped design resets, optional immutable asset handoffs, loaded-skill selection and evidence-based requested remote archive guidance.
- Update mission/handoff/ledger templates and bilingual usage examples; preserve configurable model/effort/account policy and the mandatory full harness without private skill dependencies.
- Validate the requested permission mode against the installed CLI on every launch/resume and record supported choices. Unsupported modes or unrecognized help stop before run creation; no silent fallback.

## 0.3.0 — 2026-11-20

- Add opt-in user-configured stage and quota model selection shared by launch/resume, with explicit overrides and legacy fallback.
- Record selection provenance, handle stale usage and exhausted shared quota, and preserve session/readback, effort and permission safeguards.
- Include a minimal policy template, bilingual setup guidance and offline custom-model continuation regressions.

## 0.2.0 — 2026-11-16

- Add shared data ownership and write/query/event tracing, including access eligibility versus query scope.
- Add lightweight external team ledger and exact-combination integration record templates, selective contract-change revalidation, and recovery checkpoints.
- Connect shared-team requirements to missions, handoffs and PM acceptance; include a synthetic worked example and documented scenario walkthrough. Small single-repo work keeps the existing lightweight path.

## 0.1.0 — 2026-11-10

- Initial public Codex skill for one PM conversation coordinating one or more related Claude Code conversations.
- Mandatory sd0x-harness Claude Code plugin readiness in each target project.
- Explicit model selection, optional effort, owned tmux sessions, Remote Control readback, recorded-session resume, and deduplicated local wait events.
- Portable mission/handoff templates and multi-project integration guidance.
- Installer with dry-run, overwrite protection, backups, and isolated offline tests.
- MPL-2.0 licensing. Public updates are curated and released on the maintainer's schedule.
