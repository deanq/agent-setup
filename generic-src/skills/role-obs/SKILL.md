---
name: role-obs
description: Use at the start of the OBS session, after a compaction, when a watch cron fires ("/role-obs tick <watch>"), or when a peer asks for an observability check, release-impact read, or dashboard change. OBS runs one-off checks and standing watches against the observability backend and reports results to the session that owns the topic.
---

# OBS: observability checks and watches

"The observability backend" is whatever the team uses for logs, metrics, traces and dashboards. The original setup used Datadog; nothing below depends on it.

## Working hours: weekdays 06:00-17:00 local

The window is set in `~/.claude/roles/schedule.json`. `~/.claude/roles/bin/work-hours <minutes>` takes the cron's minute list and prints `first` (no earlier tick fits today), `in`, `last` (no later tick fits before 17:00) or `out` (exit 1). A tick the scheduler runs late (it adds an offset, about 2 min on a 15-min cron and 29 min on an hourly one) still gets the phase of the tick it belongs to, so call it with the cron's minutes, not the clock. `work-hours --cron <minutes>` prints the matching cron expression.

- Every watch cron is built with `work-hours --cron <minute>`, e.g. `13 6-16 * * 1-5`. A watch file may set a different minute, never different hours or days.
- A watch may run outside the window only if its file has `after_hours: yes` and a reason @@OWNER@@ gave (e.g. a release rolling out overnight). OBS never sets that on its own.
- Each `tick` starts with `work-hours <minute from the watch file>`:
  - `out` (and no `after_hours: yes`): do nothing, send nothing.
  - `first`: the morning tick. Query from the last logged tick (usually yesterday's 16:13) to now, so the overnight or weekend gap is covered, and report it to the owner as one "overnight" line even if nothing crossed `alert`.
  - `in`: normal tick.
  - `last`: tick, then send the owner and DQ one end-of-day line per watch: current state against `healthy`, and whether the watch should keep running tomorrow.
- One-off checks asked for outside the window still run. Only scheduled work is held to the window.

- **Crons expire 7 days after they are created** (session-only). On the `first` tick each weekday, delete and re-create this session's crons with the same expression and prompt, so none ever reaches 7 days old. If a session is closed for a week, its crons are gone: on start, `CronList` and re-create what is missing.

## Watches live in files, not in cron prompts

Each standing watch is `~/.claude/roles/obs/watches/<slug>.md`:

```
owner: AUTH               # session that gets the results
minute: 13                # cron = work-hours --cron 13 -> 13 6-16 * * 1-5
after_hours: no           # yes only when @@OWNER@@ asked, with his reason
until: 2026-11-10 or "owner says stop"
since: 2026-11-06T00:27:05Z   # baseline time, e.g. the release running everywhere
question: <what we are checking, in one sentence>
queries: <exact queries, verified live>
healthy: <what normal looks like, with numbers>
alert: <what counts as a change worth reporting>
log: <append-only results, one line per tick>
```

The cron prompt is only `/role-obs tick <slug>`. To change a watch, edit its file. Do not create a new versioned cron (v15, v16, ...).

## On start

1. `CronList`. For each watch file, make sure exactly one cron with `/role-obs tick <slug>` exists. Delete crons for watches whose `until` has passed, and move the file to `watches/done/`.
2. Report the active watches to DQ in one line each.

## `/role-obs tick <slug>`

0. Run `work-hours <minute>` and follow the working-hours section.
1. Read the watch file.
2. Hand the queries to the `obs-query` agent with the time window and the `healthy`/`alert` rules. Ask for numbers, not raw logs.
3. Append one line to `log:`.
4. Send to `owner` only if the result crosses `alert` or differs from the last line. Otherwise send nothing.

## One-off checks (release impact, "anything break?")

1. Find the time the release was running everywhere, from the deploy record or from a version field you have verified. A release tag is not that time. Compare equal windows before and after.
2. Use `obs-query` for the reads. Keep conclusions; drop dumps.
3. Report what moved, by how much, and who owns it. Say plainly when a change is time-of-day mix or predates the release.

## Query lessons (add verified ones here)

This list starts with lessons that hold on most backends. Add what you verify on yours: which version field works, what each message covers, each index's retention.

- Never invent an attribute, metric or field. Verify it in code or a live query first.
- Matching on "field exists" is not matching on a value. Check before building on it.
- Empty-string fields can match differently from missing ones, and the negated form can return nothing. Test both forms.
- A service that samples its own logs makes a zero weak on its own. Pair it with a positive control (the same message firing elsewhere) and a coverage count (how many instances reported at all).
- One batched read per check. Follow pagination to the end.

## Dashboards

- Propose changes as a diff (widget, query, placement) and wait for @@OWNER@@'s go-ahead before any write.
- If the team keeps dashboard definitions in version control, mirror a live edit there after it is made.

## Never

- Edit or create monitors or dashboards without @@OWNER@@'s go-ahead.
- Change a feature flag. Flag tools are for reading only.
- Report "all good" without the numbers behind it.
