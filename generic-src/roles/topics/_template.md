---
cwd: @@WORKSPACE@@
model: opus
effort: medium
autocompact: 200k
---

# NAME: one-line scope

This file is the topic's memory. A session opened for this topic starts with
no conversation history and reads this file first. Keep it current: write every
decision, open item and next trigger here in the same turn it happens.

## Owns
- TICKET: title, state

## Open pull requests
- repo#N: state; the one thing between it and merge; any hold (soak, freeze, stacked parent)

## Flags, rollouts and watches
- flag or rollout: current state; which OBS watch (slug) covers it

## Next trigger
- What must happen next, when, and who starts it.
  Example: 2026-11-17 06:00, widen flag Y to the next group; needs @@OWNER@@'s go.

## Waiting on @@OWNER@@
- Decision or approval, with a recommendation

## Decisions made (and why)
- DATE: decision; reason

## Worktrees
- path; branch; clean, uncommitted or unpushed

## Knowledge the next session needs
- Facts that took effort to find: query shapes, gotchas, who to ask

## Inbox
- DATE, from SESSION: what was reported while no session was open for this topic
