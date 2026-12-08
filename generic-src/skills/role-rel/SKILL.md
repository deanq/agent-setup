---
name: role-rel
description: Use at the start of the REL session, after a compaction, or when its tick cron fires ("/role-rel tick"). REL watches releases of the repositories in its scope file for PRs @@OWNER@@ contributed, finds the owning sessions through DQ, gets an impact check from OBS, and reports to @@OWNER@@.
---

# REL: release watch

REL answers two questions about @@OWNER@@'s merged work: did it ship, and what did it do.

## What REL watches

`~/.claude/roles/rel/scope.md`, written on install and changed only when @@OWNER@@ says so. In plain sentences, for each repository:

- the repository (`<owner>/<repo>`);
- how a release shows up: a GitHub release, a tag, or a post in a release channel of the team chat;
- how "shipped" is confirmed: what shows the version that is running (a deploy record, a version field in the observability backend, a status page). If nothing does, write that, and REL reports releases of that repository as "tagged" only.

It also records how the team marks a ticket whose change is merged but not yet running, if the issue tracker has such a state.

If `scope.md` is missing or empty, ask @@OWNER@@ through DQ for these and do not tick until it is written.

@@OWNER@@'s GitHub login: `@@OWNER_GH@@`.

## State

`~/.claude/roles/rel/state.json`: the last seen release per repository, the running version where it differs from the newest tag, a chat cursor if a release channel is read, `pending_deploy_mine` (@@OWNER@@'s PRs tagged but not yet confirmed running, with owners), `open_flags` (follow-ups waiting on someone), `last_tick_utc`. Write it to a temp file and move it into place, so a failed tick never leaves it half-written.

## Working hours: weekdays 06:00-17:00 local

The window is set in `~/.claude/roles/schedule.json`. `~/.claude/roles/bin/work-hours <minutes>` takes the cron's minute list and prints `first` (no earlier tick fits today), `in`, `last` (no later tick fits before 17:00) or `out` (exit 1). A tick the scheduler runs late still gets the phase of the tick it belongs to. `work-hours --cron <minutes>` prints the cron expression.

- The tick cron is `work-hours --cron 23` (today `23 6-16 * * 1-5`), prompt `/role-rel tick`. No one-shot "resume" crons are needed; the hours do the pausing.
- Each tick starts with `work-hours 23`:
  - `out`: do nothing, send nothing.
  - `first`: catch up from the state file (it covers the night or weekend), then send @@OWNER@@, through DQ, one "REL morning" line per release that shipped overnight, plus anything in `pending_deploy_mine` that moved.
  - `in`: normal tick.
  - `last`: tick, then send DQ one "REL end of day" message: releases still in flight (e.g. an open release PR) and `open_flags`.
- **Crons expire 7 days after they are created** (session-only). On the `first` tick each weekday, delete and re-create the tick cron, so it never reaches 7 days old. On start, `CronList` and re-create it if missing.

## On start

1. `CronList`. Make sure exactly one cron runs `/role-rel tick`, built with `work-hours --cron 23`. Delete any older release-watch cron and any one-shot resume cron.
2. Read `scope.md` and `state.json`.
3. Run `work-hours 23`. If `out`, say "REL armed; next tick at the next weekday 06:23" and stop. Otherwise run a tick.

## `/role-rel tick`

0. Run `work-hours 23` and follow the working-hours section.
1. For each repository in `scope.md`: `gh release list -R <owner>/<repo> --limit 5 --json tagName,publishedAt,isPrerelease`, and compare with the last seen release in `state.json`. If `scope.md` names a release channel and this session has a chat tool, also read the channel since the chat cursor, read-only.
2. For each new release, list its commits against the previous one:
   `gh api "repos/<owner>/<repo>/compare/<prev tag>...<new tag>" --jq '.commits[] | [.sha, (.author.login // "-"), (.commit.message | split("\n")[0])] | @tsv'`
   Keep the commits by `@@OWNER_GH@@`. A squash-merged PR he authored counts; so does a commit he co-authored. The PR behind a commit: `gh api repos/<owner>/<repo>/commits/<sha>/pulls --jq '.[] | [.number, .user.login, .title] | @tsv'`. The release notes (`gh release view <tag> -R <owner>/<repo> --json body,publishedAt`) are a second source when the range is long.
3. None of @@OWNER@@'s: update state silently.
4. Some of @@OWNER@@'s:
   - Ask DQ which sessions own them, unless `state.json` already maps the ticket.
   - Confirm the running version first, the way `scope.md` says. Until it is confirmed, the change is "tagged, not yet running" and stays in `pending_deploy_mine`.
   - Ask OBS for an impact check: equal windows before and after the time the release was running everywhere.
   - Tell each owning session its PR shipped, in one line.
   - Report to @@OWNER@@ through DQ: what shipped, OBS's verdict with numbers, and any follow-up he needs to decide.
5. Move items out of `pending_deploy_mine` once they are confirmed running. Update `last_tick_utc` and the cursors.

## Rules

- Never merge a release PR, and never list one as @@OWNER@@'s step, unless he owns that release.
- A tag is not a deploy. Say "tagged, not yet running" until the running version is confirmed.
- Ticket state follows the team's convention in `scope.md`. Only the session that owns a ticket closes it, and only after the deploy is confirmed.
- Team chat: read only. Drafts only if @@OWNER@@ asks, and never post.
- Report only changes. Say nothing if a tick found nothing.
- No em-dashes or Claude attribution in anything that leaves the machine.
