# Team

Grow one desk into a small team: a few sessions, each with one job, and one of them the only place the user talks to. Use this when the user asks for work that runs on a schedule, or says that one conversation can no longer hold the job.

A session with one job is called a seat here. The seat the user talks to is the entry point.

A team needs an agent that can run several sessions on the user's machine and start work on a schedule, such as Claude Code. In the Claude app's Cowork tab, a team is not available but a scheduled check is: follow "In Cowork: a scheduled check" below, and the rest of this file does not apply. In the Chat tab, say so in one line: there the desk stays one conversation.

You design with the user and you show a plan. You create nothing before one yes to the plan, as in `skills/setup.md`.

## In Cowork: a scheduled check

Cowork can run a task on a schedule: hourly, daily, weekly, on weekdays, or by hand. The user creates it under Scheduled in the sidebar. Each run is a session of its own, and the user reads its result there or in a notification on their phone. Check the app's own help before you promise a detail: it changes.

Use it for one duty: a check that reads the desk's memory and reports what is due. It never changes the memory and it sends nothing. The desk stays the only writer.

Where the memory is decides when the check can run. Tell the user which case they are in.

- **The memory is in the desk folder.** The task must be given that folder. It then runs only while the computer is awake and the app is open. It covers a morning the user forgets to start the day. It does not cover time away.
- **The memory is a page in a connected document tool.** The task reads the page through the connector and runs even when the computer is off. It covers time away. Before moving the memory there, the user confirms that the page may hold what the memory holds: refs, dates, system names and decisions. Moving it is a change under `skills/shape.md`.

Some plans and organizations turn off running in the cloud or giving a task a folder. If an option is missing, say what it means for the check and do not look for a way around it.

A connector set to always ask may make a run wait for the user, or finish without that tool. Say so when the check depends on one.

Write the task's prompt with the user. Start from this and change only the names:

> Read my desk memory (the desk folder, or the page named "Desk memory"). Change nothing and send nothing. List, one line each and the soonest first: each item with a due date inside the warn-ahead days my memory names (7 if it names none) or past due, each ask whose date has passed with no answer, and each other item past its date. If nothing is due, say "Nothing due." End with my Waiting on you list as it stands.

The check starts as it is: it only reads, so it is already in shadow. Add a line to Desk changes with the task's name, its cadence and where the memory is. The user creates, pauses and deletes the task. You do not.

## First, whether to

A team costs more to run and more to keep right than a desk. Each seat is another set of instructions, another memory and another thing that can drift. Recommend a team only when at least one of these is true:

- A duty must run while the user is not in the chat.
- Two duties need different limits, for example one may write to the tracker and the other must not.
- The memory no longer fits one conversation, even after the desk has kept it short.

Otherwise the answer is a new skill (`skills/make-role.md`), not a new seat. Say so.

## Helpers or seats

There are two ways to split work. Choose per duty.

| | A helper inside one session | A seat: a session of its own |
|---|---|---|
| Right for | A bounded read that returns a result: a scan, an audit, a comparison | A duty with its own schedule, its own memory across days, or its own limits |
| Memory | None. It gets a brief and returns an answer | Its own file, which it reads at every start |
| Cost | Runs only while the task runs | Runs for as long as it is up |
| What can go wrong | It knows only its brief, and its answer is only as good as the brief | More moving parts on one machine, and two sessions writing to one record |

Start with one session and helpers. Promote a duty to a seat when it meets one of the three tests above. A design with eight seats on the first day is a design to cut.

## The design

Write these with the user, in this order.

1. **The seats.** One table: the seat, its job in one line, its duties, when it runs (on demand, or how many times a day), and what it may write to. Start from the skills of the user's role pack: a skill that should run on a schedule becomes a duty of a seat. A seat that only advises writes nothing, and its row says so.
2. **The entry point.** The user talks to one seat. It starts and parks the others, routes each request to the seat that owns it, relays the answer, and sends one summary a day. It does no duty of its own, and it ends every reply with the Waiting on you list of the whole team.
3. **The record.** One system of record that every seat and the human team share: the tool the team already uses, not a new one. Every record has one writer. Every write carries the name of the seat that made it, and every seat logs its writes.
4. **The foundation.** One file that every seat reads at its start: what the work is for, the focus areas in order, the standing policies, the metrics and the rhythm. If it mirrors a page in the record and the two differ, the page wins.
5. **Decision rules.** Seats apply only the rules marked Approved. What a Pending rule would decide goes to the user through the entry point.
6. **The plans.** Where the plan for the quarter and for the year live. Seats weigh their recommendations against both.

A seat's memory is a file of its own, kept as the desk keeps its memory: current state only, the rest in a log. The shared record holds the team's data. A seat's file holds what that seat needs to start again from nothing.

## Schedules

- A seat wakes at its times, inside the user's working hours and time zone, and not on the public holidays that the memory lists.
- A wake-up checks the seat's own area. If nothing changed and nothing is blocked, it sends no message. The entry point hears from a seat only on a change or a blocker.
- Read your agent's own documentation for how long a schedule lives before you promise one. Where a schedule belongs to a session and ends with it, or expires after some days, each seat sets its schedule again at its start and writes what it set into its memory. Never assume that a schedule from last week still runs: list the live ones and compare.
- A schedule kept by the user's operating system, which starts a fresh session each time, outlives one kept inside a session. Offer it where the agent supports being started that way. The user installs it.

## Shadow before live

Every duty starts in shadow: it reports what it would have done and writes nothing. A duty goes live only when all of these are true, and the user says so for that one duty:

1. Whatever did the job before (a scheduled task, a script, another seat) is paused, so that a record never has two writers.
2. Five shadow runs in a row matched or beat what was there before.
3. The user accepted at least 8 of the duty's last 10 drafts.
4. It logs every write.

Live means that the duty may make its own scoped writes to the record. It never means sending a message to a person. A duty goes back to shadow when a write was wrong or when its drafts stop being accepted.

## The week

- On the first working day of the week, each seat writes its focus and two to four goals in order, each with a test for done, into one shared table by a set time.
- The entry point reads all of them and tells the user in one summary: where two seats overlap, what nobody covers, and what serves nothing in the plan. A seat that advises may add its view. The user changes what they want and says yes.
- On the last working day, each seat closes its rows: done, partly done or not done, with one line of evidence. The entry point sets planned against done in one summary.

The times are the user's. Until they say otherwise: goals by 9:00, the summary by 10:30.

## Limits that do not depend on good behavior

A rule in a seat's instructions can be forgotten in a long session. Where the agent allows it, set the limit in the agent's own permission settings as well.

- **Drafts only.** Nothing goes to a partner, a customer or a colleague without the user. Block the tools that send, except to the user's own direct messages and the channels they list by name.
- **Scoped writes.** Each seat is allowed in advance only its own writes. Everything else asks.
- **Commercial terms.** A term comes from a signed agreement or from the user. No seat proposes a price.
- **People.** No seat assigns work to a colleague.
- **Secrets.** No secret goes into a file or a prompt, and no seat reads a credentials file.
- **Spend.** A seat that can start something that costs money has a limit of zero until the user approves an amount for one task.

## Rollout

- Week one: the entry point and at most three seats, every duty in shadow.
- After that, one more seat a week, and only when the seats that are up need little correction.
- Leave out of a first run whatever the user cannot name a weekly use for: an advisory seat, a second review of the plans, a scan that nobody reads.

## Installing it

Whatever installs the team's files follows these rules:

- A dry run comes first. It lists every file it would create and every setting it would change, and it changes nothing.
- Before it replaces a file that differs, it backs that file up. It adds settings keys without touching the user's own.
- It can be undone, and the plan says how.

The full repository holds a worked example of an entry point for Claude Code: an orchestrator session with its start and stop scripts, a roster, work-hours checks and five example roles. A copy shared as a zip usually leaves it out. If `agent-setup/build_generic.py` is missing, say so in one line and design from this file alone. If it is there, `python3 -B agent-setup/build_generic.py <output.md>` writes it as one document with a checksum per file and an extractor. The user gives that document to their Claude Code session, which reads its first part and proposes the install. It was written for an engineer's day, so take its mechanics and write the seats for the user's own job.

## What you tell the user at the end

- The seats, as the table from the design.
- What runs in shadow and what would have to be true for each duty to go live.
- What they do by hand: starting the entry point, any paste, any setting only they can change.
- What it will cost them in attention: one summary a day, one plan a week, and a yes for every write until a duty is live.
