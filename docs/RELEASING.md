# Maintainer release procedure

Public releases are curated snapshots. There is no automatic synchronization with another repository and no fixed release lag. The maintainer chooses when to publish updates; urgent correctness or security fixes may ship sooner.

1. Work on the public tree only. Edit the skill only in `skills/codex-team-lead`, then run `python3 tools/sync_legacy_skill.py` to regenerate the complete old-name copy in `skills/codex-dev-team`; CI rejects a difference. Copy selected source changes without importing another repository's Git history, runtime artifacts, credentials, or personal configuration.
2. Preserve explicit model selection and portable paths. Keep plain Claude Code and each project's own checks as the default, with sd0x-harness optional. When its instructions change, verify its current install/setup interface. Update both READMEs when user-visible behavior changes.
3. Run the offline runner/waiter tests and installer tests documented in README. Run Codex's skill validator when available. Test installation into a temporary skills root, including both skill names and update/backup behavior. Do not replace a maintainer's private skill to test packaging.
4. Review the complete staged diff, local paths, identifying examples, links, license notices, and all files in the release. Verify the source version and installed-copy hashes separately when extracting changes.
5. Update VERSION and CHANGELOG. In both READMEs, point the install and update commands for both skill names at the new tag; the packaging tests compare them with VERSION. Keep the note about earlier releases accurate. Commit, push, and wait for CI on that exact commit. Create the matching `vX.Y.Z` tag and GitHub release from that commit.
6. From a clean clone of the tag, install each skill name into its own temporary root and compare file contents and executable bits with its directory under `skills`. Install both paths with Codex's `$skill-installer` as well. Read back the GitHub repository visibility, release tag/target, and CI result.

Offline tests use synthetic CLI/tmux fixtures. They do not prove a paid Claude task, live RC access, project gates, or real multi-project integration ran. Record any live compatibility checks separately, with versions and scope.

## Offline validation in GitHub Actions

[Offline validation](../.github/workflows/ci.yml) runs on pull requests, pushes to `main`, and all tags. A new run supersedes only an older run for the same PR. For a branch without a PR, use **Actions → Offline validation → Run workflow** and select the branch.

Both Linux jobs always run the full suite, including README version checks and the independent installation under the old name. A PR or `main` push can skip both macOS jobs only when the complete diff contains just `README.md`, `README.zh-TW.md`, `CHANGELOG.md`, or Markdown files directly under `docs/`. Changes inside either skill, changes to `VERSION`, and empty or uncertain diffs keep both macOS jobs. Tags and manual runs always use all four platform and Python combinations.
