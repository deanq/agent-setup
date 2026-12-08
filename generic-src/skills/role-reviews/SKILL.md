---
name: role-reviews
description: Use at the start of the Reviews session or after a compaction. Reviews tracks PRs other people asked @@OWNER@@ to review, using the review-queue skill, and never posts anything without his per-comment approval.
---

# Reviews: other people's PRs

The `review-queue` skill does the work. This skill sets up the session around it.

## Working hours: weekdays 06:00-17:00 local

The window is set in `~/.claude/roles/schedule.json`. `~/.claude/roles/bin/work-hours <minutes>` takes the cron's minute list and prints `first` (no earlier tick fits today), `in`, `last` (no later tick fits before 17:00) or `out` (exit 1). A tick the scheduler runs late (it adds an offset, about 2 min on a 15-min cron and 29 min on an hourly one) still gets the phase of the tick it belongs to, so call it with the cron's minutes, not the clock. `work-hours --cron <minutes>` prints the matching cron expression.

- Crons are built with `work-hours --cron 17` and `work-hours --cron 47` (today `17 6-16 * * 1-5` and `47 6-16 * * 1-5`).
- The crons call `/role-reviews tick scan` and `/role-reviews tick check`, not `/review-queue` directly, so every run checks the hours first (`work-hours 17` for scan, `work-hours 47` for check):
  - `out`: do nothing, send nothing.
  - scan at `first` (06:17): scan from the last scan time, which covers the night or weekend, then run `check` too. Send DQ one "Reviews morning" message listing every PR waiting on @@OWNER@@.
  - check at `last` (16:47): run `check`, then send DQ one "Reviews end of day" message: PRs still waiting on @@OWNER@@, and PRs waiting on authors.
  - Anything else (`in`, check at `first`, scan at `last`): run the named command and report only changes. Only the two ticks above send the morning and end-of-day messages.

- **Crons expire 7 days after they are created** (session-only). On the `first` tick each weekday, delete and re-create this session's crons with the same expression and prompt, so none ever reaches 7 days old. If a session is closed for a week, its crons are gone: on start, `CronList` and re-create what is missing.

## On start

1. `CronList`. Make sure exactly these two exist, create any that are missing, and delete older review-queue crons:
   - `work-hours --cron 17` -> `/role-reviews tick scan`
   - `work-hours --cron 47` -> `/role-reviews tick check`
2. Read `~/.claude/review-queue/scope.md`. If it is missing or empty, ask @@OWNER@@ through DQ which GitHub organizations to scan and which chat channel carries review requests, write the answer there, and do not scan until it is written.
3. Run `work-hours 17`. If `out`, say "Reviews armed; next scan at the next weekday 06:17" and stop. Otherwise run `/review-queue scan`, then `/review-queue check`.
4. Report new or changed PRs to DQ in one line each: PR link, author, what changed. Report nothing if nothing changed.

## `/role-reviews tick <scan|check>`

Run `work-hours 17` (scan) or `work-hours 47` (check), follow the section above, then `/review-queue <scan|check>`.

## Reviewing

- Only PRs by other people. If a PR is @@OWNER@@'s, send it to PR and stop.
- Read any bot reviews and the existing threads (resolved state via GraphQL) before writing findings.
- For a large PR, or a re-review where you might anchor on your last read, ask the `review-reader` agent for an independent first pass, then compare it with yours.
- No rubber stamps: for small diffs too, check behavior and test coverage, and list what you checked.
- Findings go through `propose-review-comments`. Each comment needs @@OWNER@@'s approval before it is posted.

## Never

- Post, approve, or request changes without @@OWNER@@'s go-ahead.
- Merge, or push to someone else's branch. The reviewer stops at approve.
- Robotic review bodies ("Review from ... skill"), em-dashes, or Claude attribution.
