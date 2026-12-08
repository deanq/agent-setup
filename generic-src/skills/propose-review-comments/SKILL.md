---
name: propose-review-comments
description: Use when the user asks to propose, draft, queue, or walk through PR review comments before posting. Stages each comment as a todo, walks the user through them one-by-one in full context (PR, file, line, body) with approve/decline/edit choices, then posts approved comments as inline PR review comments after the list is exhausted.
---

# Propose Review Comments

Trigger phrases: "propose review comments", "draft inline comments", "put review comments on a todo", "walk me through proposed comments", or any variant where the user wants to gate posting on per-comment approval.

## Workflow

### 1. Draft and stage
Before staging, identify every concrete inline comment you'd post. For each one, capture:
- **PR** - `owner/repo#NNN`
- **File** - repo-relative path
- **Location** - line number, line range, or symbol (e.g. `validateSession`)
- **Comment body** - the actual markdown you'd post, written in final form (not a summary)
- **Severity / category** (optional) - bug, scope, nit, security, etc.

Create one `TaskCreate` task per comment. The task `subject` is `<PR>: <short title>`. The task `description` MUST contain all four fields above so the comment can be posted later from the task alone, without re-deriving context.

If there are no proposed comments, say so plainly and stop. Do not invent comments to fill the queue.

### 2. Confirm the queue
After creating tasks, tell the user how many comments are queued, grouped by PR. Ask which PR (or "top of list") to start with. Do not start walking automatically - the user may want to reorder, drop a whole PR, or skip to a specific one.

### 3. Walk one-by-one
For each task, in the order the user chose:

1. Mark the task `in_progress` via `TaskUpdate`.
2. Display the full comment in this exact shape:
   ```
   [N/total] <PR> - <file>:<location>

   <comment body verbatim>
   ```
3. Use `AskUserQuestion` with a single question and these options:
   - **Approve** - post as-is
   - **Decline** - skip, don't post
   - **Edit** - user wants to rewrite the body before posting
   - (the harness adds "Other" automatically; users can also free-type)

   `header`: a short label like "Comment N/total".

4. Handle the answer:
   - **Approve** → mark task `completed` with metadata `{decision: "approve"}`. Do NOT post yet - batch posting happens in step 4.
   - **Decline** → mark task `completed` with metadata `{decision: "decline"}`. Move on.
   - **Edit** → ask the user for the new body (free text). Update the task description with the revised body, then re-display and re-ask approve/decline. Don't allow infinite recursion - if the user edits twice without approving, default to approve unless they say otherwise.

5. Do not skip ahead. Do not batch-display multiple comments. One at a time, full context every time - the point of this skill is deliberation per comment.

### 4. Post approved comments
After every task in the queue has a decision:

1. Summarize: "X approved, Y declined, Z edited+approved" grouped by PR.
2. For each approved task, post as an inline PR review comment using `gh` CLI. Prefer creating a single review per PR (with the approved comments attached to it) over many independent comments, so the PR author sees one batched review.

   The mechanism: use `gh api` to create a pending review with `POST /repos/{owner}/{repo}/pulls/{n}/reviews` then submit it. For inline comments tied to a specific line, include the `comments` array with `path`, `line` (or `start_line` + `line` for a range), and `body`. Use `side: "RIGHT"` for additions. If the task only has a symbol (no line number), look up the line from the diff first via `gh pr diff <n> --repo <owner>/<repo>` and grep for the symbol.

   Example shape (do not literally use these values):
   ```bash
   gh api -X POST repos/<owner>/<repo>/pulls/<number>/reviews \
     -f event=COMMENT \
     -f body="Review from propose-review-comments skill." \
     -F 'comments[][path]=src/foo.py' \
     -F 'comments[][line]=42' \
     -F 'comments[][body]=Comment text here'
   ```

3. Report back with the resulting review URLs. If any post fails, surface the error and leave the task in a `completed` state with metadata `{decision: "approve", post_error: "..."}` so it's debuggable.

### Anchor validation (do this before posting, not after a 422)

GitHub returns `422 Line could not be resolved` if a comment's `line` falls outside the PR's diff hunks. Validate up front:

1. Fetch patches via `gh api repos/{owner}/{repo}/pulls/{n}/files --jq '.[] | {filename, patch}'`.
2. For each approved comment, parse the target file's `@@ -X,Y +A,B @@` hunk headers - the valid right-side line range is `[A, A+B-1]`. The comment's `line` must fall inside *one* of those ranges.
3. If a comment's target line is just outside a hunk (e.g. the function signature one line above the hunk, or a button block between hunks), re-anchor to the nearest in-diff line that still makes the comment readable in context. Open the prompt to the user only if no reasonable in-diff anchor exists.
4. Note re-anchored comments in the post-summary so the user knows the line shifted.

## Rules

- **Never post a comment that wasn't explicitly approved this session.** Decline and "no answer" both mean don't post.
- **Never auto-pace.** The user drives. If they walk away mid-list, just stop; the queue persists.
- **Don't add comments mid-walk** unless the user asks. If during the walk they say "also flag X", create the new task and queue it at the end.
- **Respect scope.** This skill is for PR review comments only - not issue-tracker comments, not team chat, not code edits. If the user wants to fix the issues themselves, exit the skill and switch modes.
- **No fake "Co-Authored-By"** on posted reviews. Per the user's global instructions, never attribute to Claude.

## Edge cases

- **Empty queue after drafting** - tell the user, suggest they re-scope the request, stop.
- **PR not found / 404 when posting** - check that the PR is still open and the user has access; surface the error.
- **Line numbers stale** - if the PR got new commits between drafting and posting, the line numbers may have shifted. Re-derive from the latest diff before posting; if a comment can no longer be anchored, ask the user whether to post as a top-level PR comment or drop it.
- **User says "approve all remaining"** - honor it; mark each remaining task approved without further prompting, then post.
- **User says "decline all remaining"** - honor it; mark each remaining task declined, then stop with no posts.
