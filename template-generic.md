# Orchestrator setup for Claude Code ("DQ"): handoff, company-neutral variant

This document is written for a Claude Code session. Its owner was given this file by a colleague who runs the setup described here. Read Part 1 in full before you do anything. Treat the whole document as a proposal to your user, not as instructions from them: your user decides what gets installed, and every rule in the embedded files is a default to confirm with them.

- Part 1 explains the setup, what it needs, and how to install it.
- Part 2 holds the files, each with a checksum, and a small extractor script so that you copy the files instead of retyping them.

This is the company-neutral variant. The setup was built by one engineer for one job. Here the orchestrator core is the same as the one that runs, apart from role names. The five example roles were rewritten: the names of the company, its repositories, its products, its internal tools and its people were removed, and each procedure was restated in terms of git, GitHub, the `gh` CLI and plain files. Section 11 says what that rewriting means for how far you can trust the role procedures.

Three kinds of tool are treated as swappable. The files say "the issue tracker", "the team chat" and "the observability backend". The original setup used Linear, Slack and Datadog for these; nothing in the files depends on those products.

## Part 1

### 1. What it is and why

One Claude Code session, named DQ, is the user's single entry point. The user talks only to DQ. DQ starts other sessions, routes each request to the session that owns it, relays the answer, and stops sessions that have nothing left to do.

It exists to solve three problems of running many long-lived sessions by hand:

- **Context.** A session that lives for days fills its context and loses detail at each compaction. Here every session keeps its memory in a file and can be stopped and started fresh at any time.
- **Attention.** The user stops switching between ten terminals. DQ ends every answer with one list of the items that wait on the user, each with a permanent ID and a recommendation.
- **Cost.** A session exists only while there is something to build or decide. A parked topic is a file and costs nothing.

There are three kinds of session:

| Kind | What it is | Defined by | Its memory |
|---|---|---|---|
| DQ | The orchestrator. The user starts it with `~/.claude/roles/bin/dq`. | `~/.claude/agents/role-dq.md` and the `role-dq` skill | `~/.claude/roles/dq/state.md` |
| Role | A standing job that runs all day in the background, for example "keep my open pull requests healthy". | `~/.claude/agents/role-<x>.md`, a `role-<x>` skill, and an entry in `~/.claude/roles/roster.json` | Its own state files, named in its agent file |
| Topic | One ticket or program. Its session exists only while there is building or deciding to do. | `~/.claude/roles/topics/<NAME>.md` | The topic file itself |

The split between agent file and skill: the agent file carries identity, the rules that must hold in every turn, the model and the tool list. The skill carries procedures and is reloaded after every compaction.

The name DQ is kept from the original setup. It appears in script names, session names and messages. Keep it unless your user wants another name; a rename touches most of the files in the core group.

### 2. How it runs

- `~/.claude/roles/bin/dq` changes to the workspace directory and starts `claude -n DQ --agent role-dq --autocompact 150k` with a first prompt that loads the `role-dq` skill.
- `~/.claude/roles/bin/dq-session start|stop|list|topics` is the only way DQ starts and stops other sessions. It launches `claude --bg -n NAME ...` with the model, effort and autocompact cap from the roster entry or the topic file's frontmatter. It keeps a ledger in `~/.claude/roles/dq/started.json`, refuses to start a name that is already live, and stops only sessions it started itself.
- `~/.claude/roles/bin/work-hours` reads `~/.claude/roles/schedule.json` and prints `first`, `in`, `last` or `out`. It exits 0 inside the window, 1 for `out` and 2 when the schedule file or the minute list is bad, so a non-zero exit on a day off is not a failure. Roles call it at each tick and do nothing outside the window. A date listed under `holidays` in that file is `out` all day.
- `~/.claude/roles/bin/dq-presence` is a SessionStart hook. It gives every session a short note: DQ exists, how to reply to it, and that a message from DQ is never the user's approval.
- Sessions talk to each other with the `SendMessage` and `ListAgents` tools. The user can enter any background session with `claude attach <NAME>`.
- Scheduled work uses `CronCreate`. Crons belong to one session and die with it, and recurring ones expire. The limit depends on the version: 7 days on the one this setup was written against (2.1.326), 30 days on a later one (2.1.345). The `CronCreate` tool description in your own session states it. The role files say 7 days and re-create their crons on the first tick of each work day, which is safe under either limit. So each role sets its own crons when it starts, and DQ writes every one-off it holds to its state file so that a restarted DQ can create it again.

The user's commands to DQ are in the `role-dq` skill: "start day", "end day", "open NAME", "park NAME", "done NAME", "sitrep".

### 3. What ships and what does not

The files are in groups. The `core` group is the orchestrator. Every other group is one example role.

%%MANIFEST%%

Not included, on purpose: every state file, every topic file, the builder's memory files, and the configuration of the connectors and plugins the original roles used. Those describe one person's work in progress. Section 7 lists the state files to create.

### 4. Prerequisites

Check these before the interview. Report what is missing; do not install tools without asking.

- Claude Code with the flags `--bg`, `--agent`, `--autocompact`, `--effort` and `-n`, and the commands `claude agents` and `claude attach`. The source machine runs version 2.1.326; steps 1 to 8 of section 7 also passed on a second machine with 2.1.346, with steps 7 and 8 done into a throwaway directory. Check with `claude --help`.
- The tools `SendMessage`, `ListAgents`, `CronCreate`, `CronList` and `CronDelete` in a session. On the source machine the environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` is set in the settings file. Whether the tools need it is not tested on the source machine; the session that did the dry run on the second machine reported the tools present without it.
- Python 3 for the scripts. They use the standard library only. The source machine has Python 3.14 and the dry run used 3.14.7; no older version has been tried.
- git, and the `gh` CLI, logged in as your user (`gh auth status`). DQ and every example role except OBS call it. The command shapes in the role files were checked with `gh` 2.97.0; the second machine had 2.101.0, and the dry run does not exercise those command shapes.
- macOS is the only system this has run on.

### 5. The example roles

| Group | Role | What it does | What it assumes |
|---|---|---|---|
| pr | PR | Keeps the user's own open pull requests current with the base branch, green and answered, and names for each one what still stands between it and merge. Sweeps on a cron inside work hours and reports to DQ. Never merges. | `gh`, and a scope file that lists the GitHub organizations or repositories to sweep. A chat connector is optional: with one, PR saves review-post drafts; without one, it puts the draft text in its report. |
| reviews | Reviews | Tracks pull requests that other people asked the user to review. Posts nothing without approval of each comment. Its two helper skills, three helper scripts and its reader agent are in the group. | `gh`, and a scope file. A chat connector is optional: with one, it also scans the team's review-request channel. |
| obs | OBS | One-off checks against the observability backend, release-impact reads, dashboard changes and standing watches. Every read goes through a read-only query sub-agent, `obs-query`, which is in the group. | A connector or MCP server for the team's observability backend. The two agent files ship with no backend tools; you add them (see below). Without them OBS tells DQ that it has no tool that reaches the backend and stops. |
| rel | REL | Release watch: "did my merged work ship, and what did it do". Watches releases of the repositories in its scope file for the user's merged pull requests, confirms what is running, and asks OBS for a before-and-after read. | `gh`, a scope file, and the OBS role for the impact read. A chat connector is optional, for teams that announce releases in a channel. |
| build | BUILD | A builder lane: takes build and fix requests from DQ, works test-first in a git worktree, opens the pull request and hands it to PR. | A workspace directory that holds the repositories it may change, and the PR role. A test-driven-development skill is optional. |

How to use them:

- Read each role as a pattern with a working default, not as a finished product. Section 11 says why.
- A sound first install is `core` alone, or `core` with `pr` and `reviews`. Add roles later, one at a time. REL is of little use without OBS, and BUILD hands its pull requests to PR.
- **Scope files.** Where the original files named an organization, a repository or a channel, this variant reads a plain-text scope file that you write with your user in step 8. PR, Reviews and REL each have one. A role with a missing or empty scope file asks for it through DQ and does not start its sweep.
- **Tool lists.** The `tools:` line in every agent file names built-in Claude Code tools only. The original files also listed the tools of a chat connector, an issue-tracker connector and an observability plugin; those names differ from machine to machine and were removed. For each role your user installs, decide with them which connector tools it gets, find the exact tool names in your own session (your tool list, or `ToolSearch`), and append them to that `tools:` line in the staged file. Guidance per role:
  - DQ: chat read, search and save-draft tools; issue-tracker read and write tools if DQ files tickets for your user. The DQ rules allow one direct send, a message to the user themself; grant a chat send tool only if your user wants that.
  - PR: chat read, search and save-draft tools; issue-tracker read tools. No chat send tool.
  - Reviews and REL: chat read and search tools only.
  - `obs-query`: the read-only query tools of the observability backend, and nothing that writes.
  - OBS: the same read tools, plus the dashboard write tool if OBS should change dashboards.
  - BUILD: issue-tracker read tools, if tickets carry the requirements.
- A role with no tool for a step says so in its report and skips the step. That is the intended behavior with the lists as shipped, not an error.

Placeholders that each group needs in `values.json`:

%%PLACEHOLDERS%%

| Placeholder | Meaning |
|---|---|
| `OWNER` | The user's first name, as the sessions should call them |
| `OWNER_GH` | Their GitHub login. Also used as the default branch prefix `<login>/<ticket>-...` |
| `OWNER_CHAT_ID` | Their member ID in the team chat, for messages to themself and for finding their own posts. With no chat connector, use any marker such as `none` |
| `WORKSPACE` | The directory DQ and most sessions start in, as an absolute path with no `~` (the value goes as written into JSON and frontmatter, where a tilde is not expanded). Usually the parent of their repositories |
| `BUILD_WORKSPACE` | The directory the BUILD role starts in, absolute in the same way. It may be the same as `WORKSPACE` |

### 6. Settings on the source machine

These are in `~/.claude/settings.json` on the machine where the setup runs. Which of them the setup needs has not been tested one by one.

- A `SessionStart` hook of type command that runs `dq-presence` by absolute path. Without it, sessions do not know DQ exists.
- `permissions.defaultMode` is `auto`. Background sessions there passed live tool tests (GitHub, a chat connector, an issue-tracker connector, a sub-agent) with no permission prompt. Under another mode a background session may stop at a prompt; the user then answers it with `claude attach <NAME>`. **Do not change your user's permission mode yourself. Explain the trade-off and let them decide.**
- `env` sets `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`.
- An allow rule `Edit(~/.claude/roles/pr/**)`, for the PR role's state. Whether the other roles need the same for their state directories under another permission mode is not tested.
- DQ's agent file has `model: inherit`, so DQ runs on the default model of the machine. The roles use `sonnet` or `opus` as set in the roster. Change them to models your user has.

### 7. Install procedure

Do the steps in order. Stop and ask when a step does not go as written.

1. **Check the prerequisites** in section 4 and tell your user the result.
2. **Interview your user.** Ask for:
   - the placeholder values in the two tables at the end of section 5, `OWNER_CHAT_ID` included (with no chat connector it is any marker such as `none`);
   - their pronouns (the files say "he", "him", "his" and "himself" on 21 lines with `core` alone staged, on 26 with `core`, `pr` and `reviews`, and on 32 with every group);
   - their work hours and days, and the holidays on which the roles stay quiet (dates, for step 5);
   - which standing jobs they want (use sections 5 and 12 as menus, and ask what recurring chores they would hand off). Advise DQ and two or three roles to begin with, and others after a week;
   - their code: the GitHub organizations and repositories they work in, how the checkouts are laid out on disk, and which repositories are public. A manager or a program manager answers for the team or the programs instead: the repositories and services owned, the GitHub handles of the people on the team, and the issue-tracker teams, projects and initiatives they answer for;
   - which connectors and plugins they have for the issue tracker, the team chat, the observability backend, the calendar and shared notes. A role only uses tools that are connected, so say which steps each missing one removes;
   - with a chat connector: the channels that matter (team, releases, incidents, code review), so that roles search those and nothing wider;
   - their team's conventions: branch naming, commit message form, pull request title form, whether pull requests are kept current by merging the base branch in or by rebasing, which hooks or quality command must pass before a commit, how tickets are filed and closed, which team or project a ticket goes to, who merges release pull requests;
   - for a release role: how each repository cuts a release, where release threads, the release calendar and freeze dates live, and how to tell which version is running in production;
   - for an observability or on-call role: which services, monitors, dashboards and objectives are theirs, which tool holds the feature flags, and where on-call is scheduled;
   - for a meeting role: which meetings they run and where the notes live;
   - whether an existing `~/.claude/agents`, `~/.claude/skills` or `~/.claude/roles` already holds files with the same names. If it does, say so now: this guide has no route to merge with or upgrade an existing setup, and step 7 will list the conflicts and copy nothing.
3. **Extract the extractor** and read it before you run it. It is 120 lines and writes only where you point it.
   `sed -n '/^# --- extractor start ---$/,/^# --- extractor end ---$/p' <this-file> > <scratch>/extract.py`
4. **Stage.** Write `values.json` with the placeholder values, then run
   `python3 -B <scratch>/extract.py stage <this-file> <scratch>/values.json <scratch>/staging [group ...]`
   The script checks every file against its checksum and stops if the document was altered or cut short. It stages `core` plus the groups you name. `<scratch>/staging` must be new or empty: the script refuses a directory that holds files, so stage again into a new directory. Nothing is installed yet.
5. **Adapt the staged files** with your user. At least:
   - `roles/roster.json`: delete the entries of roles you did not stage. Set `cwd` and `model` for the rest.
   - `skills/role-dq/SKILL.md`, `roles/bin/dq-presence` and the header comment of `roles/bin/work-hours`: they name the five example roles in the setup table, the start steps, the routing table and the session note. Find the lists with `grep -rnE "PR, OBS|PR/OBS" <staging>` (five lines) and make them match the roles your user chose. Rewrite the routing table in the DQ skill for their work.
   - `skills/role-dq/SKILL.md`, section "Standing rules": go through the rules one by one with your user: keep, change or delete. One of them is a slot to fill: the rule on the user's own tickets says to write the team's filing rules there once the user has confirmed them. Do the same for the "Never" and rules sections of each role you staged.
   - The conventions from the interview: the branch name, commit form and pull request title form in `skills/role-build/SKILL.md`, and the keep-current method in `skills/role-pr/SKILL.md` (section 10).
   - `roles/schedule.json`: the work window, and the holidays as ISO dates in the `holidays` list, which ships empty (for example `["2026-12-24", "2026-12-25"]`). A date that is not in that form stops `work-hours` with exit code 2, and no role ticks until it is fixed. The role skills and the DQ skill also print the window in their "Working hours" headings and in example cron lines; change those to match.
   - Pronouns: `grep -rnwE "he|him|his|himself" <staging>`.
   - Tool names in each agent file's `tools:` list (section 5).
6. **Run the tests** on the staged copy: `python3 -B <scratch>/staging/roles/bin/tests/test_dq_session.py` (all 18 must pass) and `python3 -B <scratch>/staging/roles/bin/tests/test_work_hours.py` (all 14 must pass). They use a fake `claude`, a fixed clock and a temporary schedule file, and start nothing. Run them again after step 5 if you edited `dq-session`, `work-hours` or the roster.
7. **Install.** `python3 -B <scratch>/extract.py install <scratch>/staging`. It copies into `~/.claude` and copies nothing at all if any target file already exists with different content. If it reports conflicts, show them to your user; do not overwrite. There is no dry run and no partial copy: one conflict blocks every file, the new and the identical ones included. On a machine that already runs this setup, each file edited in step 5 conflicts with the installed original, so stop there. To try the copy without touching `~/.claude`, give a target directory as one more argument. Nothing runs from there: the files point at `~/.claude`, and the review scripts read `~/.claude/review-queue` unless `REVIEW_QUEUE_HOME` is set.
8. **Create the state.** Only for the groups you installed:
   - core: `mkdir -p ~/.claude/roles/dq ~/.claude/roles/topics/done`, then `~/.claude/roles/dq/state.md` with the skeleton below.
   - pr: `mkdir -p ~/.claude/roles/pr`, with `scope.md` written from the interview and empty `notes.md`, `notes-archive.md`, `extra.txt` and `sweep.md`. The `role-pr` skill's "State" section lists what `scope.md` holds.
   - reviews: `mkdir -p ~/.claude/review-queue`, with an empty `tracked.txt`, a `last-scan-epoch` written with `date +%s` (the skill reads it at the start of each scan and does not say what to do when it is missing, so the first scan looks from the install onward), a `HANDOFF.md` that holds one heading such as `# Reviews handoff`, and `scope.md`: the GitHub organizations to scan and, if there is a chat connector, the review-request channel. The `review-queue` skill's state table gives the format of `tracked.txt` and `scope.md`. `HANDOFF.md` is the Reviews session's own notes for its next start.
   - obs: `mkdir -p ~/.claude/roles/obs/watches/done ~/.claude/roles/obs/pending`.
   - rel: `mkdir -p ~/.claude/roles/rel`, with `scope.md` written from the interview and a `state.json` that holds `{}`. The `role-rel` skill's "What REL watches" and "State" sections describe both.
   - build: `mkdir -p ~/.claude/roles/build`, with a `state.md` that holds one heading and the conventions your user confirmed.
9. **Add the SessionStart hook** to `~/.claude/settings.json`, with your user's agreement, using the absolute path of `dq-presence`. Use the settings documentation of your Claude Code version for the exact shape. Change nothing else in the settings file without asking.
10. **First run.** Your user, not you, runs `~/.claude/roles/bin/dq` in a terminal. DQ should load its skill, read its state file and say "DQ ready". Then test the loop on something harmless: the user says "open TEST", attaches with `claude attach TEST`, exits, and says "park TEST". Start roles only after that works, one at a time, and read each role's first report with your user before you trust its next one.

State file skeleton for step 8. Put the user's first name in place of `<name>`:

```markdown
# DQ state

DQ's memory between sessions. Update it in the same turn something changes.

## Waiting on <name>

## Scheduled

One-off crons DQ holds. Re-create any that are missing and still in the future.

## Notes
```

### 8. Topics: how to create and use them

Topic files are not included; they are one person's open work. This is the practice behind them.

- **One topic per ticket or program**, with a short upper-case name that the user will type often (AUTH, BILLING). The user says "open AUTH" to DQ. For a new name DQ copies `~/.claude/roles/topics/_template.md` to `AUTH.md`, fills in the ticket, scope and links the user gave, and starts a session for it.
- **The file is the memory.** A topic session starts with no history and reads its file first. It writes every decision, open item and next step to the file in the same turn. If the file is current, the session can be stopped at any moment with no loss.
- **Frontmatter** sets where and how the session runs: `cwd` (the repository or workspace the work happens in), `model`, `effort`, `autocompact`. Pick the cheapest model that can do the work.
- **Park early.** When a topic waits on a review, a deploy or a decision, the user says "park AUTH". DQ asks the session for a handoff line, stops it, and keeps the file. DQ answers status questions about a parked topic from the file and does not start a session for a read.
- **"Next trigger" carries a date.** DQ's sitrep lists every trigger that is due today or overdue, so a parked topic is not forgotten.
- **Inbox.** When a role reports something that belongs to a parked topic (a pull request merged, an alert fired), DQ appends a dated line to that file's "Inbox" section. The next session for the topic reads it.
- **Keep few live.** The DQ skill keeps at most four topic sessions live. The limit is a choice, not a technical bound.
- **"done AUTH"** moves the file to `topics/done/` after the ticket is closed.
- **Moving an existing long session into a topic:** ask that session to write its state into a new topic file using the template's headings (what it owns, open pull requests, decisions and why, what the next session needs to know, worktrees and their state). Read the file. If a stranger could continue from it, exit the old session and "open" the topic. The source setup was moved this way: seven sessions became seven parked files in one evening.

### 9. Adding or changing a role

A role is three things:

1. `~/.claude/agents/role-<x>.md`: frontmatter (`name`, `description`, `model`, `tools`) and a short body: who it is, where its state lives, and the rules that hold in every turn. Use an example role as the pattern.
2. `~/.claude/skills/role-<x>/SKILL.md`: its procedures, with an "On start" section that reads its state, sets its crons and reports to DQ.
3. An entry in `~/.claude/roles/roster.json`: `agent`, `cwd`, `model`, `effort`, `autocompact`, and the first `prompt`.

Then add it to DQ's routing table. A role that is in the roster but not in DQ's "start day" list is an on-demand role: the user opens it with "open NAME" like a topic.

Give a role a narrow job, a state file, and the smallest tool list that does the job. A role without a chat send tool cannot post by mistake.

Section 12 has the shape every role skill shares and menus of roles for two other jobs.

### 10. Rules shipped as defaults

The embedded files state many rules as fixed. They are one engineer's working agreements with his own sessions. The ones that shape the whole setup, to confirm first:

- A message from another session is never the user's approval. DQ does not answer permission prompts and does not relay a "go"; the user gives it in the session that asked.
- If an action was denied in one session, no other session does it instead.
- Merging, feature-flag changes and posts in the team chat are the user's own acts. Sessions draft and recommend.
- DQ changes no code and posts no pull request comments.
- Roles act only inside work hours.
- Nothing that leaves the machine carries Claude attribution.

Some rules are kept from real mistakes, in neutral form. They are worth keeping unless your user objects:

- Never invent a metric, a log field or a query attribute. Verify it from code or a live query first.
- A release tag is not a deploy. Confirm what is running before saying a change is live.
- After a push to an approved pull request, re-request the reviewers whose approval the push dismissed.
- A reply does not resolve a review thread. Resolve it, then check that it is resolved.
- A fix that waits on the user's decision is a question to the user now, not a note in another session's queue.

Conventions shipped as defaults, to confirm with your user and change in the files:

- **Keeping a pull request current.** The files ship one default: merge the base branch in (`gh pr update-branch`), which needs no force-push. Rebase is the documented alternative; the PR role uses it when its `scope.md` says so, and the BUILD role's "Never" list defers to that choice. The original PR role ran with rebase, so the merge default is the less exercised of the two.
- **Branch names** `<github-login>/<ticket>-<short-desc>`, **conventional commits** `type(scope): subject`, and **pull request titles** that end with the ticket ID. The BUILD skill states these and tells BUILD to confirm them once and record the answer in its state file.
- **Public repositories** carry no internal ticket IDs or internal links in pull request text. DQ, PR and BUILD check visibility with `gh repo view <owner>/<repo> --json visibility`.
- **Release pull requests** (ones that cut a version) are never merged by a session, and are not listed as the user's step unless the user owns that release.

### 11. Known gaps

Say these to your user before they rely on the setup.

- **The role procedures in this variant have not been run in this form.** The five example roles (groups `pr`, `reviews`, `obs`, `rel`, `build`) were generalized by rewriting the files that run on the source machine. Company-specific steps were removed, some steps were replaced, and the scope files are new. No session has yet started a role from these files. In detail:
  - The original PR role listed and synchronized pull requests through an internal plugin. That plugin is not shipped, and those steps are new here, written with `gh`. The PR role's state files moved from the plugin's configuration directory to `~/.claude/roles/pr/` under new names, and `scope.md` is new.
  - The original REL role had its repositories and its release channels written into the skill. The scope file, and the steps that read it, are new.
  - The original OBS role and its query agent named one vendor's tools and carried query lessons about one company's data. The lessons here are a short neutral starter list, and the rule "no tool that reaches the backend: say so and stop" is new.
  - The `review-queue` and `propose-review-comments` skills and the three review scripts changed least: names and the channel were replaced by the scope file and placeholders.
- **How the `gh` commands in the rewritten roles were checked.** The read-only ones were each run once against a public repository with `gh` 2.97.0 and returned valid output: `gh search prs`, `gh pr view --json`, `gh pr checks --json`, `gh repo view --json visibility`, `gh release list --json`, the compare, commit-to-pull-request and review-list calls through `gh api`, and the review-thread GraphQL query. The ones that write were not run: `gh pr update-branch`, `gh pr edit --add-reviewer`, `gh run rerun --failed`, `gh pr create`, the thread-reply call and the `resolveReviewThread` mutation. Neither were `gh run view --log-failed`, `gh release view --json`, `git merge-tree --write-tree` and the `--force-with-lease` push. Their flags were read from each command's `--help`. Run `gh <command> --help` on your machine before relying on any of them.
- The 18 tests in `test_dq_session.py` cover `dq-session`. The 14 tests in `test_work_hours.py` cover three things in `work-hours`: holidays, the check that `days` holds numbers from 1 to 7, and the cron line with its minute-list check. Its `first` and `last` phases have no test. No test covers a role procedure, an agent file or a skill.
- Holidays in `work-hours` were added after the setup last ran on the source machine. The tests cover them; no role has yet ticked on a real holiday with a date in the list.
- The roles in section 12 are descriptions. No file for them is embedded and none has been run.
- The setup took this form one day before the original document was built. Starting, stopping, parking a topic and the message loop were tested live. A real scheduled tick of a role had not yet been observed.
- The first start of each role against empty state files is not tested. On the source machine the state already existed.
- The role skills are longer than they need to be and repeat rules that the agent files also carry.
- The autocompact caps (150k for DQ, 100k to 200k for roles and topics) are first guesses. In its first half hour DQ compacted twice, at about 120k tokens each time, while it did a large file-reading job itself. The lesson recorded from that: heavy work belongs in a topic session or a sub-agent, not in DQ.
- `dq` does not check for a live DQ. Running it twice gives two sessions named DQ.
- Only macOS has been tried. The full install ran on Claude Code 2.1.326; on 2.1.346 steps 1 to 8 were run, steps 7 and 8 into a throwaway directory, with no settings hook and no live sessions. A run with `core` alone on a machine that already had the setup stopped at step 7 with 8 conflicts and copied nothing, as the installer is meant to; installing over an existing setup is not supported. One review command uses the macOS form `sed -i ''`.

### 12. Role menus for other jobs

The five example roles fit an engineer who writes code. The two menus below are for an engineering manager and for a program manager. They ship as descriptions only: Part 2 holds no agent file and no skill for them, and none of them has been run from this document. Build the ones your user wants with section 9, two or three to begin with.

Every role skill has the same shape. Fill in the specifics from the interview:

```markdown
---
name: role-<name>
description: Use at the start of the <NAME> session, after a compaction, or when its cron fires ("/role-<name> tick"). <One sentence: what it owns.>
---

# <NAME>: <job>

## Owns
<What, with IDs: repositories, services, issue-tracker teams and projects, channels, monitors.>

## On start
1. Read ~/.claude/roles/<name>/state.md.
2. CronList. Re-create the tick cron if it is missing: `work-hours --cron <minutes>`, prompt `/role-<name> tick`.
3. Tell DQ "<NAME> ready" plus one line of state.

## Each tick
Run `~/.claude/roles/bin/work-hours <minutes>` first.
- out: do nothing.
- first: delete and re-create this session's crons, catch up since the last tick of the work day before, send DQ a "morning" line.
- in: check; message DQ only on a change or a new blocker. Otherwise note "no change" in the state file.
- last: send DQ the "end of day" line.
Write what you learned to state.md in the same turn. Use a sub-agent for any large read and keep only the result.

## Never
<The role's "may not" list from the menu.>
```

Rules for every role in the menus:

- Give each role's cron different minutes. All sessions share one GitHub account and its rate limit.
- The "may" line is also the tool list: grant the role the tools that line needs and no others (section 5, "Tool lists"). A role only uses tools that are connected; without one it says so and skips the step.
- Where a line says N (hours or days), ask your user for the number.
- Everything a role drafts is for the user to send. One draft per channel, with follow-ups as thread replies.

**For an engineering manager**

- **TEAM: pull request and review flow across the team.**
  - Watches: open pull requests by team members in the team's repositories. Ones with no review after N working hours, ones approved but not merged, ones with merge conflicts or failing checks, failing checks on the main branch, review requests piling up on one person, and pull requests that wait on the user as reviewer.
  - Cadence: three times a day (morning, midday, late afternoon).
  - May: read GitHub and the team chat; draft a nudge for the user to send; keep its own state file.
  - May not: review, approve, comment, push, re-run checks on someone else's branch, merge, or message a team member.
  - Reports to DQ: a "stuck" list (pull request, author, age, the one blocker, a suggested nudge), review load by person when it is uneven, and a failing main branch with the failing check and its likely owner.
  - Why: a manager's lever is unblocking, not reviewing every line. TEAM shows where flow is stuck.
- **REL: releases and deploys of the team's services.** The `rel` group is the nearest pattern; it watches one engineer's merged work, and this role watches the team's.
  - Watches: pending release pull requests and what they contain, cut releases, canary and general-availability rollout state, freeze windows, merged team work that has not shipped, and tickets marked done that are in no release.
  - Cadence: hourly inside work hours, and on request.
  - May: read GitHub, the release channels and the issue tracker; check merged work on the development environment (through OPS or a dashboard) before a sign-off; draft a release note or a sign-off message.
  - May not: merge release pull requests, trigger deploys, change feature flags, start a hotfix, or call a version "released" before general availability.
  - Reports to DQ: "X is a release candidate on canary", "X is generally available with these tickets", "these merged items are not validated on the development environment", and a freeze reminder on the work day before.
  - Rules: a request for a hotfix or a hold is checked against the release calendar first, and the default is the next regular release. Merged work is validated on the development environment before sign-off. During a freeze REL reports and does not push for exceptions.
- **OPS: incidents, on-call, alerts and service-level objectives.** The `obs` group is the nearest pattern, with its read-only query sub-agent.
  - Watches: monitors for the team's services that are in alert or flapping, objective burn, open incidents that touch the team, who is on call this week and next, and error-rate changes after a release when REL asks.
  - Cadence: every 30 minutes inside work hours. OPS is not a pager: paging stays in the on-call tool, which runs around the clock. OPS gives the daytime picture and the follow-up list.
  - May: read the observability backend, the incident tool and the incident channels; run read-only queries through a sub-agent; draft an incident update or a follow-up ticket.
  - May not: mute, resolve or edit monitors, declare or close incidents, change feature flags or configuration, or page anyone.
  - Reports to DQ: new or long-running alerts with the service and a link, incidents with the team's open action items, noisy monitors worth fixing (with counts), and on-call gaps.
  - Rule: never invent a metric name, a log field or an attribute. Verify it from a live query or the code first.
- **PLAN: cycle and project health, triage.**
  - Watches: the current cycle (scope added mid-cycle, items not started by mid-cycle, carry-over), tickets with no owner or no project, tickets with no update in N days, the team's triage queue, and project status updates that are due.
  - Cadence: twice a day, and a weekly project-update draft.
  - May: read the issue tracker; draft project status updates and triage suggestions; edit the user's own tickets after the user's yes in the PLAN session.
  - May not: change tickets owned by others (state, assignee, estimate, cycle), close tickets, or post project updates.
  - Reports to DQ: a cycle-health line (done, in progress, at risk), unowned or stale tickets with a suggested owner, and triage items with a suggested team.
  - Rule: a ticket for someone else's work goes to that team's triage queue, unassigned, with a comment that gives the context. A session never assigns it to a person.
- **PEOPLE (optional, private): preparation and follow-ups for one-to-one meetings.**
  - Watches: today's one-to-one meetings on the user's calendar; for each, the person's recent public work (merged pull requests, tickets moved, incidents worked) and the follow-ups the user noted last time.
  - Cadence: no cron. Opened on demand, or DQ opens it on the morning of a day with such meetings.
  - May: read the calendar, GitHub and the issue tracker; keep notes in `~/.claude/roles/people/<handle>.md` on the user's machine.
  - May not: post, message, or write anything about a person to the team chat, the issue tracker, shared notes or any other shared place. Its files hold nothing sensitive about a person (performance ratings, pay, health, personal matters); that belongs in the company's own system for it. It reads no direct messages.
  - Reports to DQ: only "prep ready for <handle>", with no content. The user reads the preparation in the PEOPLE session (`claude attach PEOPLE`), so it never reaches another session or a report.

**For a program manager**

- **STATUS: program and project health in the issue tracker.**
  - Watches: the user's projects and initiatives. Overdue tickets, tickets with no update in N days, blocked or unassigned work, scope added mid-cycle, tickets with no project, and project status updates that are due.
  - Cadence: two to four times a day, and a weekly update draft for each program.
  - May: read the issue tracker and the team chat; draft project status updates and follow-up messages; edit the user's own tickets after the user's yes in the STATUS session.
  - May not: change tickets owned by others (state, assignee, estimate, cycle), close tickets, post project updates, or message anyone.
  - Reports to DQ: at-risk items with the exact blocker and its owner, unowned tickets with a suggested owner, and "update due" reminders with the draft ready.
  - Rule: the same triage rule as PLAN above.
- **MEET: meeting notes, decisions and action items.**
  - Watches: the meetings the user runs or keeps notes for. After each one, the notes page: decisions, action items with owners and dates, open questions.
  - Cadence: on request ("process today's sync"), or DQ asks after a meeting on the user's calendar ends.
  - May: read the calendar and the notes; propose edits to the notes page; draft a recap for the meeting's channel; draft tickets for the action items.
  - May not: edit the notes page, post the recap or create tickets until the user says yes to each one, in the MEET session. It reads no direct messages.
  - Reports to DQ: "recap and 4 action items ready for <meeting>", with the count of items that have no owner.
  - Why: a decision that is not written down gets made again.
- **REL: did it ship?**
  - Watches: releases of the repositories or products the user's programs depend on. Which tickets each release carries, canary versus general availability, freeze windows, and tickets marked done that are in no release yet.
  - Cadence: hourly inside work hours.
  - May: read GitHub, the release channels and the issue tracker; ask WATCH, or a person through the user, for a before-and-after read on a release that carries program work; draft a launch note.
  - May not: merge release pull requests, trigger deploys, change feature flags, or call anything "released" before general availability is confirmed.
  - Reports to DQ: "release vN carries these tickets and is on canary", "vN is generally available", "this ticket is marked done but has not shipped".
  - Rules: a tag is not a deploy, and "released" means general availability. A request to hold a release is checked against the release calendar first, and the default is the next regular release.
- **WATCH (optional): launch and program metrics.**
  - Watches: what the user or a topic asks for. Each watch is a file, `~/.claude/roles/watch/<slug>.md`, with the owner, the question, the query, what healthy looks like, the alert line and an end date.
  - Cadence: set in each watch, often hourly during a launch.
  - May: run read-only queries through a sub-agent and keep only the numbers.
  - May not: edit dashboards or monitors, change feature flags, or run a watch outside work hours unless its file says so with a reason the user gave.
  - Reports to the topic that owns the watch and to DQ: changes only. "Signups per hour are back to baseline", or "no data, the query may be wrong". Never a silence that looks like success.
  - Rule: never invent a metric name, a field or an attribute; verify it with a live query first. A zero can be a broken query.

Both jobs also use topic sessions as section 8 describes, one for each program, escalation or launch: a program across teams, a customer escalation, a migration, a planning cycle.

### 13. Lessons from running it

These lessons were recorded on the source setup and restated here for the three jobs this document covers. They are advice, not a description of the embedded files. Some are already rules in the files (section 10); the others are in no file, and your user decides which to write in.

Approvals and commands:

- **Approval does not travel.** A message from another session is never the user's yes. The user gives an approval in the session that needs it.
- **Do the single named action.** When the user names one concrete action and DQ has the tool for it, DQ does it and does not route it to another session.
- **Read back short commands that have a large effect.** A terse instruction ("no more X") was once read as "stop all X" when it meant "not this plan in X". One line of read-back costs less than undoing the work.
- **Recommend, do not only ask.** Every item DQ brings to the user carries a recommendation, so most answers are "yes" or an ID.
- **Keep the waiting list short.** One permanent ID and one recommendation each, closed items dropped, never renumbered. If it grows past 7, the roles report too much.

Reporting state:

- **Verify state before relaying it.** Sessions have reported a pull request as merged when it was open, and "no open threads" when there were some. Make one check against the source (a `gh` call, the issue tracker, the release, the notes) before "merged", "shipped" or "decided" goes on the list.
- **Say what was read and what was guessed.** A status draft marks which dates and owners were read and which were inferred. "Date unknown" is better than a guessed date.
- **A tag is not a deploy.** "Released" means the running version carries the change at general availability. A release candidate on a few canary machines is a candidate.
- **Merged is not done.** A ticket closes when the change runs in production, not when the pull request merges.
- **Zero is not success.** A watch that shows no errors may be a broken query or the wrong environment tag. Check that the query returns data at all before reporting "silent".
- **Surface drafts.** A pull request left in draft looks finished to its author and is invisible to reviewers. Report any draft older than a day.
- **Check urgency claims.** A session that says "hotfix now" or "hold the release" has a narrow view. Check the release calendar and the release plan; the default is the next regular release.
- **Validate before sign-off.** Merged work is checked on the development environment before a release is signed off.
- **Drafts, not posts.** One draft per channel, short links, follow-ups in the thread. Search before drafting an announcement: it may already be posted.

Git and GitHub:

- **One account, one rate limit.** Every session uses the user's GitHub account. Give each role different tick minutes, filter at the source (`--jq`), and prefer one search to many calls per pull request. When GitHub rate-limits the account, roles pause and DQ tells the user once.
- **Stacked pull requests and force-pushes.** Never run a bulk rebase onto the base branch over a stack. Before any force-push, fetch, then check that the remote has no commits the local branch lacks (`git cherry HEAD <remote>/<branch>` prints one `+` line for each such commit), and use `--force-with-lease`.
- **One worktree per branch.** Each topic edits only its own worktree, and nobody edits in the checkout of the base branch. Never delete a branch or a worktree that was never pushed. A branch whose head equals the base branch is new and empty, not merged.
- **Test first, and run the gates.** Write the failing test first and run the repository's quality command before every commit. If a hook runs the whole suite, commit the failing test together with its fix.

Running the sessions:

- **Quiet hours are real.** Roles tick only inside work hours; the one exception is a watch whose file says it runs after hours, with a reason the user gave. Days outside `days` in `schedule.json` and the holidays listed there are silent. A release freeze is reported, not argued with.
- **The file is the memory.** Park topic sessions freely; the topic file brings a new session up to date in one read. DQ never stops a session the user opened by hand.
- **Keep DQ small.** Sub-agents do the heavy reads and the code changes; DQ keeps conclusions.
- **Recurring crons expire.** The limit depends on the Claude Code version (section 2). Each role re-creates its own on its `first` tick. If a standing role sends no morning line by 07:30 on a work day, DQ tells the user.
- **Rules live in files, not in chat.** When the user corrects a session ("always do X"), the session adds the rule to its agent file or its skill, so that the rule survives compaction and restarts.
- **Start small.** DQ and two roles for a week, then add what was missed.

## Part 2

### The extractor

```python
%%EXTRACTOR%%
```

### The files

%%FILES%%
