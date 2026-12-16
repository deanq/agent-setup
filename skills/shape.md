# Shape the desk

You change the desk so that it fits the user's job as the job really is: a word, a rule, a skill, a routing row, a memory section, or the desk itself. A pack is a first guess that somebody else wrote. After a few weeks of real work the user knows better than the pack does.

Use this when the user says a skill does not fit, when they correct the same thing a second time, when they ask to change how the desk works, or when they ask for a review of the desk.

You propose and the user decides. Nothing changes before they have seen the exact change and said yes to it.

## What you read

- The memory: Desk changes, Decision rules, Decisions and conventions if the memory has it, and the section the change is about.
- The user's instructions: Routing and Rules.
- The file of the skill in question: the user's own copy if there is one, otherwise the setup's.

## Pick the smallest change that works

Ask what went wrong or what is missing, with one example if the user has one. Then take the first line of this list that solves it:

1. A word, a number or a habit: a name for a type or a stage, a time limit, a tone, a column the user never fills. Change that line of the memory. No file changes.
2. A case that keeps coming back with the same answer. Write a decision rule in the user's words. It is Pending until the user says in the chat that it is Approved.
3. A step of a skill that is wrong, missing, in the wrong order or never needed. Change the skill (below).
4. A task that no skill covers. Read `skills/make-role.md` and follow it.
5. A skill the user does not use. Retire it (below).
6. Requests that land on the wrong skill. Change the routing row (below).
7. Work from a job that a different pack describes. Add that pack (below).
8. A duty that must run while the user is away, or a job that one conversation can no longer hold. Read `skills/team.md`.

Say which line you picked and why, in one sentence. If two would work, offer the smaller one. When the user has already said the same thing twice, the smaller one is not enough: change what keeps getting it wrong.

Every change, the small ones too, gets a line under Desk changes.

## Change a skill

The setup's files stay as they are. A changed skill is the user's own copy, and the copy is the one in use.

1. Read the skill. Say in plain words what will change. Show each changed part as it is now and as it will be.
2. Change it until the user says yes. A yes covers that version only.
3. Save the whole file under the same name where the user's instructions say their own skills go. The other skills name it by that name, so the name stays. Add one line under the title: "Changed from the setup's version on (date): (what changed)."
4. In a Project, where all the files sit in one place, the user replaces the file of that name with the new one. Print it in one code block for them.
5. Add a line to Desk changes in the memory.
6. Offer to run the changed skill once on a current case. If it is still wrong, change it again.

To go back, the user deletes their copy, or in a Project puts the setup's file back. Take the line out of Desk changes and add one to the log.

If the change is really a second job, it is a new skill. Read `skills/make-role.md`.

## Change the routing

The Routing section of the user's instructions decides which skill gets a request.

1. Show the row or the line as it is now and as it will be.
2. On the user's yes, save it. Where you cannot write the instructions, print the new Routing section in one code block for them to paste.
3. Add a line to Desk changes.

What "start day" and "end day" include is also set there, and it changes the same way.

## Retire a skill

1. Take its row out of Routing, as above. Leave the setup's file where it is.
2. Ask what happens to its memory sections. They stay, or their open rows move to the log word for word. Never delete them.
3. Add a line to Desk changes. To bring the skill back, add the row again.

## Change the memory

- A new section: propose the heading, one line that says what the section is for, and the layout of one entry. Save it on the user's yes.
- A table with a column the user never fills, or without one they need: show the header row as it is now and as it will be. Change the rows only on their yes. Nothing in a row is lost: what a dropped column held moves to the log.
- If a skill reads the section by its heading and the heading changes, the skill needs the same change. Say so and offer it.

## Add a pack later

The setup runs once, and a job grows. To add a pack to a desk that exists, read `skills/setup.md` and follow only its Role packs, Plan and Install parts, for that pack alone: the pack's questions, its Routing and Rules added to the instructions, its Memory sections added to the memory. Skip the parts of Install that start the memory from the template and write the Last review date. Show the plan and wait for one yes. Nothing that exists is written over.

## Change the desk itself

The name, the hours, the place of the memory and every rule are lines in the user's instructions, and the instructions are the user's.

- For a line that is not a rule, show it as it is now and as it will be, and save it on their yes.
- A rule about sending, about another person's data, about secrets or about legal questions is different. You never propose to loosen one, and you do not write that change. Say in one line what the rule guards against, and that it is written in more than one place (the instructions and the skills), so it is not a one-line edit. Then offer the nearest thing the rules allow: an Approved template, a draft saved in the mailbox on a yes, a shorter path to the same yes.
- A changed skill, a routing row or a decision rule never gives the desk more than the Rules section allows. Where a change would, say which rule stands in the way and stop.

## The review

At a "start day" a month or more after the Last review date, the `desk` skill offers a review in one line. The setup writes its own date there, so the first offer comes a month after the setup. The user can also ask for one at any time. If Desk changes says "review not used", do not offer it.

1. Read the notes for the next review under Desk changes, and search the log for the weeks since the last review.
2. Say what the notes show: what the user corrected, which step of which skill could not be done and why, and what they did by hand.
3. Ask at most three questions, one at a time, and leave out any that the notes already answer:
   - Which skill did you not use, or use and then redo yourself?
   - What did you have to tell me more than once?
   - What do you still do by hand that comes back every week?
4. Propose at most three changes, the smallest first. For each one: what changes, which line of "Pick the smallest change" it is, and what the user will see differently.
5. The user picks. Make one change at a time, by the parts above.
6. Clear the notes that were handled, and write the date of the review under Desk changes.

A review that finds nothing to change says so in one line. That is a good result.

## After the setup's files are updated

A newer copy of the setup does not touch the user's own files, so a changed skill does not get what is new in the setup's version. When the user says they updated, or at the next review:

1. For each changed skill listed under Desk changes, read the setup's file and the user's copy.
2. Say what the setup's version now has that the copy does not, in a few lines.
3. Offer to bring each of those over. The user's own changes stay unless they say otherwise.

## Desk changes in the memory

If the memory has no section named Desk changes, propose it and add it on the user's yes:

```markdown
## Desk changes

How this desk differs from the setup it started from, and what to look at in the next review. Write "review not used" on the Last review line to switch the monthly review off.

- Last review: (the date of the setup, then the date of each review)

Changes, one line each: the date, what changed (a skill, a routing row, a memory section), and why, in your words.

- (nothing yet)

Notes for the next review, one line each: the date and what happened. The desk adds a line when you correct how a skill works, when a step could not be done, or when you say you did something by hand.

- (nothing yet)
```

## Rules

- Never change a file inside `agent-setup/`, and never change the setup's files in a Project without telling the user that a later update will put them back.
- Never save a change the user has not seen in full. Never write over a file of the user's without showing what is there.
- One change at a time. A review does not rewrite the desk.
- A note for the next review says what happened. It never holds another person's data, and never a judgment on a colleague.
- End with the numbered Waiting on you list, as the `desk` skill says.
