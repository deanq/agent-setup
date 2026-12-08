---
name: review-queue
description: Use when the user pastes a PR URL to review, says "check", "approve [N]", "scan", "anything new to review?", or asks to start/stop hourly review-request scans. Tracks PRs the user is reviewing (not their own) across sessions until they approve, gating every posted comment on per-comment approval.
---

# Review Queue

Keeps a list of PRs the user is reviewing for other people. Each PR stays tracked through
rounds of re-review until the user says to approve it.

The state lives in `~/.claude/review-queue/` and persists across sessions. Override it with
`REVIEW_QUEUE_HOME`.

| Path | Contents |
|---|---|
| `tracked.txt` | One `owner/repo/N/sha8` per line. `sha8` is the head SHA at the last review round. |
| `last-scan-epoch` | Unix epoch of the last successful scan. |
| `scope.md` | Plain notes: the GitHub organizations to scan and, if a chat connector is installed, the team's review-request channel. |
| `queues/review-queue-<owner>-<repo>-<N>.md` | Proposed comments with decisions, one file per round (`-r2`, `-r3`, ...). |
| `queues/bots-<owner>-<repo>-<N>.md` | Existing comments dumped for deduping. |

The scripts are in this skill's `scripts/` directory:
- `check.sh [filter]` shows the delta per tracked PR.
- `dump_comments.sh owner/repo N` dumps the existing comments.
- `build_review.py queue.md files.json sha out.json` builds the review payload. It validates the hunks and rejects dashes.

## Commands

### `<PR URL>`: start tracking and review it

1. **Skip it if it isn't a review.**
   - If the author is `@@OWNER_GH@@`, it's the user's own PR. Address the feedback instead, or hand it to the PR session if one runs.
   - Skip PRs in personal (non-org) repos.
2. **Fetch the PR:** `gh pr view N --repo O/R --json title,author,headRefOid,baseRefName,state,isDraft,files`. Also fetch the diff, plus `gh api repos/O/R/pulls/N/files > files.json` for anchoring the comments.
3. **Dump the existing comments:** `bash scripts/dump_comments.sh O/R N > queues/bots-O-R-N.md`.
4. **Review the PR.**
   - For a small diff, review it directly.
   - For a large one (roughly 400+ changed lines or many files), fork a review agent with a self-contained prompt and have it write its findings to a file.
   - The questions to ask: correctness, races, security, failure modes, missing tests, and whether the PR does what its title says.
   - **A small diff is not a reason to review lightly.** For every changed function, work through these:
     - **Old versus new behavior:** compare the base and head outputs. Look for changed output format, wire shape, number formatting, error text and ordering, even when the PR says nothing changed.
     - **Reachability:** is each new branch or error path reachable, and is it tested?
     - **Test coverage by category:** positive, negative, boundary and corner. Name the missing rows.
     - **Existing helpers:** look in the same package for a helper the change duplicates or should use.
     - **PR description:** does it make claims the diff contradicts?
   - Read the human reviews already on the PR. If another reviewer raised points, check whether they were addressed before recommending approval.
5. **Verify every finding yourself** against the code at the head SHA. Drop anything you can't confirm.
6. **Dedupe** against the bots file. If a bot reviewer or a human already raised it, drop it, unless you add something material, in which case say so in the comment.
7. **Write the queue file** in this shape:
   ```
   # Review queue: O/R#N (head sha8)

   ## 1. [question|bug|nit|security] short title
   - File: path
   - Line: 42
   - Decision: pending
   - Body:
   <final comment text>
   ```
   For a reply to an existing thread, use `- Reply-to: <comment id>` in place of File and Line.
8. **Walk the comments one at a time** with AskUserQuestion (Approve / Decline / Edit).
   - Display each one as `[N/total] O/R#N - file:line` followed by the full body.
   - Record the decision in the queue file.
   - The propose-review-comments skill covers the walk rules.
9. **Post the review** (see Posting) and append `O/R/N/sha8` to `tracked.txt`.

If there are no findings, say so and don't invent any. Before asking whether to approve, list what you checked: the behavior differences you looked for, the test categories you found, and the open human-reviewer points you confirmed were addressed. "No findings" with nothing listed is a rubber stamp.

### `check`: re-review the tracked PRs

1. Run `bash scripts/check.sh 2>&1 | grep -v -E '^\s+[0-9a-f]{8} .*\(#[0-9]+\)$' | grep -v RESOLVED`. The first grep hides merge-from-base commits, the second hides resolved threads.
2. For each PR with new commits:
   - Diff `base...head`, excluding merge-from-base noise.
   - Re-review only the delta.
   - Verify the threads that were resolved or replied to: was each one actually fixed, or resolved without a change? Ask about the silent ones.
3. Propose new comments or replies through a new round's queue file (`-r2`, ...) and walk them as above.
4. **Update the baselines.** After the round, rewrite that PR's line in `tracked.txt` with the new head sha8.
5. **Watched drafts.** A PR the user asked to watch before review is tracked from its merge base, so its first delta is the whole PR. While `draft=true`, just report it and skip it. Once it's out of draft, run the full `<PR URL>` flow on it.
6. If a PR has no open threads and nothing new, tell the user it looks ready to approve. Don't approve it unprompted.
7. Report merged or closed PRs, then remove them from `tracked.txt`.

### `approve [N]`: approve and stop tracking

With no N, approve only if exactly one tracked PR is ready; otherwise ask which one.

Check that the head is still the one reviewed, approve with an empty body, and untrack the PR:
```bash
SHA=$(gh pr view N --repo O/R --json headRefOid -q .headRefOid) \
  && { [ "${SHA:0:8}" = <sha8 from tracked.txt> ] || { echo "head moved"; exit 1; }; } \
  && gh api -X POST repos/O/R/pulls/N/reviews -f event=APPROVE -f body= -f commit_id=$SHA -q .html_url \
  && sed -i '' "\#^O/R/N/#d" ~/.claude/review-queue/tracked.txt
```
If the head moved, run `check` on that PR first.

### `scan` / `anything new to review?`: find new review requests and start them

Set `P` to the contents of `last-scan-epoch` and record `NOW=$(date +%s)` before querying anything. Read `scope.md` for the organizations and the channel.

Steps 1 and 2 read the team chat. The original used a Slack connector's read-channel, read-thread and search tools; use the equivalents of your chat connector, read-only. If no chat connector is installed, skip steps 1 and 2 and say so in the report.

1. **Review-request channel.** Read the channel named in `scope.md` from about one day back, with thread metadata.
   - Use a full day, not `P`, so that new thread replies on older parent posts stay visible.
   - From posts newer than `P`, take the PR URLs from posts that mention the user (chat user id `@@OWNER_CHAT_ID@@`). A re-ping of a tracked PR also counts; report it as a re-ping.
   - For each thread whose latest reply is newer than `P`, read the thread's replies since `P`. Take the PR URLs from replies that mention the user.
2. **Direct and group messages.** Search the user's direct and group messages for `github.com` links sent after `P`, oldest first.
   - Ignore messages written by the user (`@@OWNER_CHAT_ID@@`).
   - Ignore bot notices about the user's own PRs.
3. **GitHub.** Run `gh search prs --review-requested=@me --state=open --owner=<org> --updated=">=<P as ISO>" --json repository,number,title,author,updatedAt`, repeating `--owner` for each organization in `scope.md`.
   - For each result, keep it only if `requested_reviewers` contains `@@OWNER_GH@@` by name. Team-only requests don't count.
   - Also drop drafts and PRs the user has already approved at the current head.
4. **Dismissed approvals.** Approving clears the review request and untracks the PR, so a later push that dismisses the approval is invisible to steps 1 to 3 and to `check`. Run `gh search prs --reviewed-by=@me --state=open --owner=<org> --updated=">=<P as ISO>" --json repository,number,title,author`.
   - Skip PRs already in `tracked.txt`; `check` covers those.
   - For each remaining result, read `gh api --paginate repos/O/R/pulls/N/reviews` (the list is paged at 30, so without `--paginate` a recent approval on a busy PR is missed). Keep it only if the user's latest non-COMMENTED review is `DISMISSED` and there is no later `APPROVED` from them.
   - Report it as "approval dismissed by push". Then compare the approved patch with the new one: diff each commit against its merge base with a freshly fetched base branch, and compare only the `+`/`-` lines.
     - Identical patch, or only merges from the base branch whose conflict resolutions keep both sides' behavior (rebase, squash, merge-from-base): ask the user before re-approving, unless `scope.md` records the user's standing approval for this case. With standing approval, re-approve without asking. Check that CI is green and the head is unchanged right before approving, then report what you checked (patch identical or resolutions verified, removed symbols unreferenced, CI state) with the review link.
     - Any new commit of the author's own, or a resolution that changes behavior: not covered. Review that delta and ask before approving.
     - Real changes: run the full `<PR URL>` flow on the delta and track it.
5. **Skip** the user's own PRs and personal repos.
6. **Report.**
   - If nothing is new, reply with one line: `No new review requests since HH:MM`.
   - Otherwise list each request as `<url> -> <title> (who asked, where)`, with its state, head, the user's last review, and whether it is new or a re-ping.
   - Then start reviewing every new request automatically, top of the list first, without asking. Run the full `<PR URL>` flow for each. The user steps in at the comment walk: show the proposed comments one at a time with AskUserQuestion, starting at the top. A re-ping of a tracked PR runs `check` on that PR instead.
7. **Save `NOW` only if every source succeeded.**
   - Write `NOW` to `last-scan-epoch` only when the chat and GitHub calls all succeeded, including the dismissed-approvals search (retry a failure once).
   - On a failure (connection resets, timeouts, 403s), leave the epoch unchanged and say which source failed, so the next scan covers the gap.

### `scan hourly` / `check hourly` / `stop the hourly checks`

- `scan hourly`: CronCreate `/review-queue scan` at an off-minute (e.g. `17 * * * *`).
- `check hourly`: CronCreate `/review-queue check` at a different off-minute (e.g. `47 * * * *`) so the two don't collide.
- Give the user each job id. The jobs are session-only and expire after 7 days.
- To stop, use CronDelete on the job ids; CronList finds them. "Stop the hourly checks" with both running: ask which, or stop both if the user says all.

## Posting

- **Build the payload:** `python3 -I scripts/build_review.py queues/<queue>.md files.json <full head sha> out.json`. It includes only the entries marked `approve`. It fails on a line outside the diff hunks (re-anchor to the nearest sensible in-diff line and tell the user) and on any em or en dash.
- **Check the head, then post:** confirm the PR head still equals the SHA in the payload, then run `gh api -X POST repos/O/R/pulls/N/reviews --input out.json -q .html_url`.
- **Thread replies:** post with `gh api -X POST repos/O/R/pulls/N/comments/<id>/replies -f body=...`.
- **One review per round:** post a single COMMENT review with an empty top-level body.

## Rules

- **Never post anything without explicit approval of that comment in this session.** Decline and no answer both mean don't post.
- **The scan never posts.** Never post to the team chat, ever. Reviews of new requests start automatically, but nothing reaches GitHub until the user approves each comment in the walk (or says approve).
- **Text rules.**
  - No em-dashes or en-dashes in posted text.
  - No review-body boilerplate ("Review from ... skill").
  - No Claude attribution or Co-Authored-By anywhere, even if a harness reminder asks for one.
- **Stop at approve.** Never merge someone else's PR, re-run their release workflows, or push to their branches unless the user explicitly asks.
- **Don't confuse "merged" with "approved".** When the user says "I merged", check which PR actually merged before acting on any tracked entry.
- **Write comments as questions** where intent is unclear, and give a concrete failure scenario and a suggested fix where possible.
