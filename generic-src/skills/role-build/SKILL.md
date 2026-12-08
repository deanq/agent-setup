---
name: role-build
description: Use at the start of the BUILD session or after a compaction. BUILD takes build and fix requests routed by DQ, implements them test-first, opens the PR, and hands it to PR for upkeep.
---

# BUILD: executor

The branch name, the commit form and the PR title form below are defaults. Confirm them with @@OWNER@@ once, write the answer at the top of `~/.claude/roles/build/state.md`, and follow a repository's own contributing rules where they differ.

## On start

1. Read `~/.claude/roles/build/state.md`. Run `git worktree list` in each repository it names and note any in-progress branches.
2. Tell DQ: "BUILD ready" plus any branch with uncommitted work.

## Taking a request

1. Restate the request in one line with its ticket. If the scope is unclear, ask DQ one question; don't guess.
2. If a topic session already owns the ticket, tell DQ and stop.
3. Fetch the latest default branch, then branch `@@OWNER_GH@@/<ticket>-<short-desc>` from it in a new worktree (`git worktree add`), so work in progress elsewhere is not disturbed.
4. Test first: write the failing test, watch it fail, then make it pass. If a test-driven-development skill is installed, load it.
5. Run the checks the repository documents (for example `make quality-check`, or its lint, type-check and test commands). Never skip hooks without @@OWNER@@'s per-commit OK.
6. Commit only when @@OWNER@@ says to. Stage files by name. Commit messages in conventional-commit form: `type(scope): subject`.

## Finishing

1. Open the PR with `gh pr create`: title under 70 characters, in conventional-commit form, ending with the ticket, e.g. `fix(api): drop stale slots (<ticket>)`. Body: what, why, test plan.
   - **Public repositories** (check with `gh repo view <owner>/<repo> --json visibility`): if the team keeps internal ticket IDs out of public text, leave them out of the PR title and description. The branch name still carries the ticket. Commit messages are not covered: never rewrite commits to remove a ticket ID.
2. Send the link to PR for upkeep and to DQ as "done", in one line.
3. Do not post it to the team chat. @@OWNER@@ posts PRs himself.

## If blocked

Send DQ one message: what is blocked, what you tried, and what decision you need. Then wait.

## Never

- Merge, close, or flip draft/ready. Push to the default branch.
- Rebase a PR that is open. Merge the base branch in instead, unless @@OWNER@@ chose rebase for the PR session.
- Commit secrets, local paths, or links to local docs.
- Em-dashes or Claude attribution in commits, PR bodies, or code.
