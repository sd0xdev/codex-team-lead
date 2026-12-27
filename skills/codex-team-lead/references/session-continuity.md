<!-- SPDX-License-Identifier: MPL-2.0 -->
# Check, continue and recover recorded sessions

Use for sessions already recorded as yours, whether [the runner](orchestration.md) or a person started them. Work from the exact session UUID on the session's host, as the same OS user with the same Claude configuration. Recording a session you do not manage does not make it yours to operate.

## Confirm the conversation

Before opening a conversation, dispatching or recovering, look for one already recorded for the task. Match:

- the task, its owner and responsible PM;
- the host, OS user and checkout path;
- the session UUID.

For a live session, also read its entry point now rather than from an old record: the terminal pane if it has one, and the RC URL if RC is enabled. An exited session has neither: confirm that its process is gone, then [continue it](#continue-a-session). In interactive mode, read the new entry point before sending. In print mode, check the identity, authorization, settings and mission before `resume`, because starting the run submits the mission; do not dispatch it separately.

Also read the displayed name, but treat it as a label: names can change or repeat, so a matching name proves nothing. The runner also gives each resume a new name. If only the name differs, record the current name and continue in that conversation. The name is no reason to restart it, open another or resend the mission. If the UUID, checkout or owner differs or cannot be confirmed, do not send.

## Spend PM turns only on changes

- Check related sessions together by UUID instead of opening each one. If a reading and the handoff are unchanged, stop there: do not reread the transcript, the pane or old evidence.
- Pass on differences: the changed requirement, contract revision or failed scenario, with a pointer to the rest.
- For a known wait, prefer the host's own sleep or completion notice when it has one. Otherwise use the [event watcher](orchestration.md#wait-for-evidence). Use one waiting method per run. On resuming a wait, reuse its record rather than starting a second one.

## Read status

```bash
P='<skill-dir>/scripts/claude_probe.py'
python3 "$P" '<run-dir-A>' '<run-dir-B>'
python3 "$P" --session '<uuid-A>' --session '<uuid-B>'
python3 "$P" --session '<uuid>' --tmux-socket '<recorded-socket>' --tmux-target '<recorded-pane>'
```

The probe is optional and read-only. It makes one `claude agents --json --all` query and prints one line per requested session. It never prints other sessions, names, paths or pane text. With a recorded pane it also checks an idle prompt for a draft, after confirming that the pane runs that session.

| Reading | Meaning | Next step |
|---|---|---|
| `unknown` | The query failed, or this CLI reported something unrecognized; see `reason` | Fix the check or inspect the session. Do not treat it as stopped. |
| `not_found` | The query worked but has no such session | Check host, OS user and configuration, then [recover](#recover-after-an-interruption). Exited interactive sessions are not listed. |
| `awaiting_approval` | A permission or sandbox decision is open | Decide within existing authorization, or ask the user. |
| `needs_attention` | Claude asked a question, or another dialog or error needs someone | Inspect once and answer. |
| `possible_draft` | The idle prompt holds text: a draft, a suggestion or a menu | Leave it untouched and inspect. Do not submit or clear it. |
| `busy` | A turn is running, or work continues between turns | Wait. This does not prove your mission is what it is working on. |
| `idle` | The session is not in a turn | Check the prompt, final reply, background work and handoff. It may not have started. |
| `done` | A background session finished its last turn | Same checks as `idle`. This is not acceptance. |
| `failed`, `stopped` | A background session ended | Inspect the cause before continuing. |

`prompt: empty` means that the visible input box looked blank at that moment. `unchecked`, `pane_unverified` and `not_visible` leave the draft question open. In every case, look at the whole input box yourself immediately before sending. If the installed CLI lacks these options, inspect the owned pane instead. For print-mode runs use `claude_run.py status`.

## Continue a session

- **Started by the runner:** use its [resume](orchestration.md#continue-the-recorded-conversation), which carries over most recorded settings. Pass `--no-rc-reason` again if the user chose non-RC execution, and any `--setenv` values that are still needed.
- **Still open and idle:** send the bounded revision in that conversation after confirming it is yours, the prompt is empty and no background work remains.
- **Started natively and now exited:** first verify that no process still holds the UUID. In its original checkout, start it again in an owned terminal with the recorded choices:

```bash
claude --resume '<uuid>' --model '<recorded-model>' --permission-mode '<recorded-mode>' --remote-control
```

Repeat every launch limit that was recorded, such as `--tools`, `--disallowedTools`, `--strict-mcp-config`, `--mcp-config`, `--add-dir` and `--settings`: Claude Code [does not restore these flags](https://code.claude.com/docs/en/sessions#flags-to-pass-again-when-you-resume). Omit `--remote-control` only if the user chose that. If a recorded limit is unknown, find it before resuming rather than starting with wider access. Then read back the identity, model, permission mode, RC and empty prompt, and send the mission once. Never select a session with `--continue`, a name or a guess.

A missing dispatch record does not mean that nothing was sent, and the runner can refuse a second `dispatch` only while that record exists. If the send result is unknown, look for the mission in that conversation and for its effects in the checkout. Resend only when evidence shows that it never arrived.

## Keep resumable work in a durable place

Ask the user where resumable work should live if they have not said. Keep the original checkout, missions, run directories, receipts and handoffs there, with orchestration records outside the product repos. Avoid temporary directories, which a restart or cleanup can empty. Record the checkout path, session UUID, host and launch limits when work starts.

## Recover after an interruption

After reopening the machine, the app or a PM conversation, establish these facts before sending anything:

1. **Host and processes:** the recorded host and OS user, and whether the session, its terminal and any background work are still running.
2. **Checkout:** the recorded path still exists, with its branch, HEAD, and staged, unstaged and untracked content.
3. **Last dispatch and actual writes:** what was sent, whether it arrived, and what changed since. Compare the send record, conversation, handoff and Git state.
4. **Working choices:** the recorded project checks for each repo, and any harness suggestion already made. Do not reopen them.

If they agree, continue the same session from the next unfinished step. If the terminal is gone but the process still runs, find what holds the session before starting another. If a checkout, receipt or session is missing, look for evidence of the same task at the same recorded path: Git history and reflog, files actually written, and the handoff. Another copy or a similarly named session does not count. Report any remaining gap. Do not recreate it or resend the mission to fill the hole. Start a replacement conversation only when the user agrees or the original is confirmed gone, and give it only the unfinished work.
