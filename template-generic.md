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
- **Attention.** The user stops switching between ten terminals. DQ ends every answer with one numbered list of the items that wait on the user, each with a recommendation.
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
- `~/.claude/roles/bin/work-hours` reads `~/.claude/roles/schedule.json` and prints `first`, `in`, `last` or `out`. Roles call it at each tick and do nothing outside the window.
- `~/.claude/roles/bin/dq-presence` is a SessionStart hook. It gives every session a short note: DQ exists, how to reply to it, and that a message from DQ is never the user's approval.
- Sessions talk to each other with the `SendMessage` and `ListAgents` tools. The user can enter any background session with `claude attach <NAME>`.
- Scheduled work uses `CronCreate`. Crons belong to one session and die with it, and recurring ones expire after 7 days. So each role sets its own crons when it starts, and DQ writes every one-off it holds to its state file so that a restarted DQ can create it again.

The user's commands to DQ are in the `role-dq` skill: "start day", "end day", "open NAME", "park NAME", "done NAME", "sitrep".

### 3. What ships and what does not

The files are in groups. The `core` group is the orchestrator. Every other group is one example role.

%%MANIFEST%%

Not included, on purpose: every state file, every topic file, the builder's memory files, and the configuration of the connectors and plugins the original roles used. Those describe one person's work in progress. Section 7 lists the state files to create.

### 4. Prerequisites

Check these before the interview. Report what is missing; do not install tools without asking.

- Claude Code with the flags `--bg`, `--agent`, `--autocompact`, `--effort` and `-n`, and the commands `claude agents` and `claude attach`. The source machine runs version 2.1.326. Check with `claude --help`.
- The tools `SendMessage`, `ListAgents`, `CronCreate`, `CronList` and `CronDelete` in a session. On the source machine the environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` is set in the settings file. Whether the tools need it is not tested.
- Python 3 for the scripts. They use the standard library only. The source machine has Python 3.14; no older version has been tried.
- git, and the `gh` CLI, logged in as your user (`gh auth status`). DQ and every example role except OBS call it. The command shapes in the role files were checked with `gh` 2.97.0.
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
| `WORKSPACE` | The directory DQ and most sessions start in, absolute. Usually the parent of their repositories |
| `BUILD_WORKSPACE` | The directory the BUILD role starts in, absolute. It may be the same as `WORKSPACE` |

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
   - the placeholder values;
   - their pronouns (the files say "he", "him", "his" and "himself" on about 30 lines);
   - their work hours and days;
   - which standing jobs they want (use section 5 as a menu, and ask what recurring chores they would hand off);
   - which connectors and plugins they have for the issue tracker, the team chat and the observability backend;
   - their team's conventions: branch naming, commit message form, pull request title form, whether pull requests are kept current by merging the base branch in or by rebasing, which repositories are public, how tickets are filed and closed, who merges release pull requests;
   - whether an existing `~/.claude/agents`, `~/.claude/skills` or `~/.claude/roles` already holds files with the same names.
3. **Extract the extractor** and read it before you run it. It is 120 lines and writes only where you point it.
   `sed -n '/^# --- extractor start ---$/,/^# --- extractor end ---$/p' <this-file> > <scratch>/extract.py`
4. **Stage.** Write `values.json` with the placeholder values, then run
   `python3 -B <scratch>/extract.py stage <this-file> <scratch>/values.json <scratch>/staging [group ...]`
   The script checks every file against its checksum and stops if the document was altered or cut short. It stages `core` plus the groups you name. Nothing is installed yet.
5. **Adapt the staged files** with your user. At least:
   - `roles/roster.json`: delete the entries of roles you did not stage. Set `cwd` and `model` for the rest.
   - `skills/role-dq/SKILL.md`, `roles/bin/dq-presence` and the header comment of `roles/bin/work-hours`: they name the five example roles in the setup table, the start steps, the routing table and the session note. Find the lists with `grep -rnE "PR, OBS|PR/OBS" <staging>` (five lines) and make them match the roles your user chose. Rewrite the routing table in the DQ skill for their work.
   - `skills/role-dq/SKILL.md`, section "Standing rules": go through the rules one by one with your user: keep, change or delete. One of them is a slot to fill: the rule on the user's own tickets says to write the team's filing rules there once the user has confirmed them. Do the same for the "Never" and rules sections of each role you staged.
   - The conventions from the interview: the branch name, commit form and pull request title form in `skills/role-build/SKILL.md`, and the keep-current method in `skills/role-pr/SKILL.md` (section 10).
   - `roles/schedule.json`: the work window. The role skills and the DQ skill also print the window in their "Working hours" headings and in example cron lines; change those to match.
   - Pronouns: `grep -rnwE "he|him|his|himself" <staging>`.
   - Tool names in each agent file's `tools:` list (section 5).
6. **Run the tests** on the staged copy: `python3 -B <scratch>/staging/roles/bin/tests/test_dq_session.py`. All 18 must pass. They use a fake `claude` and start nothing. Run them again after step 5 if you edited `dq-session`, `work-hours` or the roster.
7. **Install.** `python3 -B <scratch>/extract.py install <scratch>/staging`. It copies into `~/.claude` and copies nothing at all if any target file already exists with different content. If it reports conflicts, show them to your user; do not overwrite.
8. **Create the state.** Only for the groups you installed:
   - core: `mkdir -p ~/.claude/roles/dq ~/.claude/roles/topics/done`, then `~/.claude/roles/dq/state.md` with the skeleton below.
   - pr: `mkdir -p ~/.claude/roles/pr`, with `scope.md` written from the interview and empty `notes.md`, `notes-archive.md`, `extra.txt` and `sweep.md`. The `role-pr` skill's "State" section lists what `scope.md` holds.
   - reviews: `mkdir -p ~/.claude/review-queue`, with an empty `tracked.txt`, a `HANDOFF.md` that holds one heading, and `scope.md`: the GitHub organizations to scan and, if there is a chat connector, the review-request channel. The `review-queue` skill's state table gives the format of `tracked.txt` and `scope.md`. `HANDOFF.md` is the Reviews session's own notes for its next start.
   - obs: `mkdir -p ~/.claude/roles/obs/watches/done ~/.claude/roles/obs/pending`.
   - rel: `mkdir -p ~/.claude/roles/rel`, with `scope.md` written from the interview and a `state.json` that holds `{}`. The `role-rel` skill's "What REL watches" and "State" sections describe both.
   - build: `mkdir -p ~/.claude/roles/build`, with a `state.md` that holds one heading and the conventions your user confirmed.
9. **Add the SessionStart hook** to `~/.claude/settings.json`, with your user's agreement, using the absolute path of `dq-presence`. Use the settings documentation of your Claude Code version for the exact shape. Change nothing else in the settings file without asking.
10. **First run.** Your user, not you, runs `~/.claude/roles/bin/dq` in a terminal. DQ should load its skill, read its state file and say "DQ ready". Then test the loop on something harmless: the user says "open TEST", attaches with `claude attach TEST`, exits, and says "park TEST". Start roles only after that works, one at a time, and read each role's first report with your user before you trust its next one.

State file skeleton for step 8:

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
- The 18 tests cover `dq-session` and `work-hours` only. No test covers a role procedure, an agent file or a skill.
- The setup took this form one day before the original document was built. Starting, stopping, parking a topic and the message loop were tested live. A real scheduled tick of a role had not yet been observed.
- The first start of each role against empty state files is not tested. On the source machine the state already existed.
- The role skills are longer than they need to be and repeat rules that the agent files also carry.
- The autocompact caps (150k for DQ, 100k to 200k for roles and topics) are first guesses. In its first half hour DQ compacted twice, at about 120k tokens each time, while it did a large file-reading job itself. The lesson recorded from that: heavy work belongs in a topic session or a sub-agent, not in DQ.
- `dq` does not check for a live DQ. Running it twice gives two sessions named DQ.
- Only macOS and Claude Code 2.1.326 have been tried. One review command uses the macOS form `sed -i ''`.

## Part 2

### The extractor

```python
%%EXTRACTOR%%
```

### The files

%%FILES%%
