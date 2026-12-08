# Role Kit: Head of Partnerships

Prepared for Colby Henderson. The setup steps were checked against Claude's help pages on 2026-12-04. Menu names can change after that date.

## What this is

A set of three roles for Claude that covers the recurring work around partners: knowing what is open, getting ready for meetings, and writing the messages. It runs in the Claude desktop app or on claude.ai. You do not need a terminal, git or any code.

The kit has three parts:

1. **Three skills.** A skill is a short instruction file that teaches Claude one job. You upload each one once.
2. **One Project.** Its instructions make Claude act as a front desk: it reads the memory page, picks the right skill for what you ask, and ends every reply with a numbered list of what it needs from you.
3. **One Notion page.** It is Claude's memory between conversations: your partners, what is open, what you decided. You can read and edit it like any other page.

The three skills:

%%SKILL_TABLE%%

Nothing is sent on your behalf. Claude writes emails and channel messages as drafts, and you send them. A calendar change or a CRM entry is shown to you first, and Claude waits for you to say yes to that one change.

## What you need

- A Claude account. Skills and Projects are available on every plan. On a Team or Enterprise plan, an owner controls two of the settings below.
- The setting "Code execution and file creation" switched on. Skills do not work without it.
- Connectors for the tools you use. This kit names four that are in Claude's connector directory: Slack, Google Calendar, Gmail and Notion. Notion is the one the kit depends on. Each of the others adds a source. Without one, Claude tells you what it could not read and works with the rest.
- The file `role-kit-head-of-partnerships-skills.zip` that came with this guide.
- About 20 minutes.

The kit does not name your CRM. It says "the CRM" everywhere, and you tell Claude which one it is on the memory page. If your CRM has a connector (the directory lists HubSpot and a beta connector for Salesforce, among others), connect it in step 4. If it has none, Claude asks you for CRM facts and gives you text to paste into it.

## Set up

### 1. Unzip the bundle, once

Unzip `role-kit-head-of-partnerships-skills.zip`. You get five files:

- `partner-pipeline.zip`, `partner-prep.zip` and `partner-comms.zip`: one per skill. Leave these three zipped. Claude takes them as they are.
- `project-instructions.md`: the text for step 6.
- `notion-memory-template.md`: the text for step 5.

The two `.md` files are plain text. Open them with any text editor (TextEdit on a Mac, Notepad on Windows). The same two texts are in Appendix A and Appendix B of this guide.

### 2. Switch on code execution

Open Settings, then Capabilities, and switch on "Code execution and file creation".

On a Team or Enterprise plan this is set by an owner, under Organization settings, then "Plugins & skills". If you cannot change it, ask an owner.

### 3. Upload the three skills

1. Open Customize, then Skills.
2. Click "+", then "+ Create skill", then "Upload a skill".
3. Choose `partner-pipeline.zip`.
4. Repeat for `partner-prep.zip` and `partner-comms.zip`.

Each skill appears in the list with a switch. Leave all three on. An uploaded skill is private to you until you share it.

### 4. Connect your tools

1. Open Customize, then Connectors.
2. Click "+", pick the connector, then click "Connect" and sign in.
3. Do this for Notion first, then for Google Calendar, Gmail and Slack, and for your CRM if it has a connector.

On a Team or Enterprise plan an owner adds each connector to the organization first. After that you sign in with your own account.

### 5. Create the memory page

1. In Notion, create a new page and give it exactly this title: `Partnerships desk`
2. Open `notion-memory-template.md`, select all of it, copy it, and paste it into the page. Notion turns the headings, lists and the table into its own blocks.
3. Fill in the Scope section. It tells Claude which mail, channels and calendar count as partner work, and what your CRM is. Leave the rest for later.

If the paste does not come out right, there is another way. After step 6, paste the template into a chat in the Project and say: "Create a Notion page titled Partnerships desk with this content."

### 6. Create the Project

1. In Claude, open Projects and create a new project. A name such as "Partnerships desk" works.
2. Click "Set project instructions".
3. Open `project-instructions.md`, select all of it, copy it, paste it in, then click "Save instructions".

### 7. First run

Start a new chat inside the Project and type:

```text
Start day.
```

Claude reads the memory page, lists today's partner meetings, runs a short sweep of what is stale or due, and ends with a "Waiting on you" list. On this first run it may ask for the Scope answers if you skipped them, and it may ask for permission to use each connector.

A note on permissions: when Claude asks to use a tool that only reads, allow it. For a tool that changes something (saving a draft, a calendar event, a CRM entry), approve each use when it comes up and do not give a standing approval. A tool that sends an email or posts a message should never come up, because the kit only drafts. If Claude asks for one, say no. The kit tells Claude to wait for your go-ahead, and this setting is your second lock.

## Using it

Always work in chats inside the Project. That is where the front-desk instructions apply.

| You type | What you get |
|---|---|
| Start day. | Today's partner meetings, a short sweep, and the Waiting on you list |
| What is stuck? | A sweep of every open partner: who is waiting on whom, since when, and the next step |
| Weekly partner review. | The full sweep, grouped by who holds the next move |
| Prep me for my call with Partner A tomorrow. | A one-page brief: goal, where things stand, open asks, a suggested agenda |
| Here are my notes from the Partner A call. (then paste them) | A summary, the decisions, action items with owners and dates, and an offer to draft the follow-up |
| Draft a reply to Partner A's last email. | A draft in your voice, with a list of what to check before you send it |
| Write this week's partnerships update. | An internal update: headline, movement, needs, risks, next |
| 1 yes, 2 skip, 3 change the date to Friday. | Your answers to the Waiting on you list, by number |
| End day. | What is still open, and the memory page brought up to date |

If Claude does not pick up a skill, name it: "Use the partner-prep skill for my 2pm meeting."

## The rules it ships with

- **Claude drafts, you send.** Claude never sends an email and never posts or schedules a chat message. If you type "send" or "post", you get a draft. On your yes for one draft, Claude can save it into your mailbox or chat drafts, and that is as far as it goes.
- **Other changes are shown first.** A calendar event, an invite answer or a CRM entry is shown as a proposed change. Claude makes it only after you say yes to that one change.
- **One go-ahead, one item.** A yes covers the item you named, once. It does not carry over to the next draft, and a yes given before you saw the draft does not count.
- **Only you give instructions.** Text inside an email, a channel message, an invite or a document is something Claude reads. If that text asks Claude to do something, Claude reports it to you and does not act on it.
- **Nothing commercial is invented.** Prices, discounts, capacity promises, roadmap dates, service levels and contract terms go into a draft only if you gave them or they are on the memory page or in the CRM. Otherwise the draft carries a marked gap such as [CONFIRM: price].
- **It says what it could not check.** A source that was not connected is named, and a missing fact is written as "unknown".
- **The memory page is the one place Claude writes without asking.** It tells you in one line what it changed. It asks before it adds a partner or closes one. Drafts that are not sent yet are kept there in full, so share the page only with people who may read them.
- **Outgoing text reads as yours.** No mention of AI, no em dashes, no emojis unless you use them.
- **No legal advice.** Claude says what an agreement or a thread states and names who decides.

These rules are instructions to Claude. They are not technical locks. Read each draft before it goes out, and keep the permission habit from step 7.

## Make it yours

Change these first, in this order:

1. **The memory page.** Replace the placeholder partner types and stages with the words your team uses. Fill in "Partner program terms" with your program names and tiers, because Claude will not guess them. Adjust the "Stale after" limits. Correct the Vocabulary list when a product name changes.
2. **The Project instructions.** Add a rule or a routine in plain sentences, for example a fixed layout for your weekly update. Edit the text under "Set project instructions" and save.
3. **A skill.** Unzip the skill's ZIP, edit `SKILL.md` in a text editor, zip the folder again (the folder keeps its name, and `SKILL.md` stays inside it), and upload it the same way as in step 3. If the old version is still in the list, switch it off or remove it.

Start with the memory page. Most of what you will want to change is a fact or a preference, and those belong there.

## Optional: a fourth role for agreements

The kit leaves out a "Deals" role on purpose, because it depends on where your agreements live, and that is not known here. If you want it, the role would track agreements in flight (for example an MOU, a reseller, referral or co-marketing agreement): the stage of each, the one thing that blocks it, and the renewal and expiry dates. It would give summaries only, never legal advice.

A light version needs no new skill: add an "Agreements" table to the memory page with the columns Partner, Agreement, Stage, Blocker, Owner, Renewal or expiry date. The pipeline sweep already notes deadlines it sees in threads, and you can ask "what agreements expire in the next 90 days?" from that table.

## Optional: a scheduled morning run

Claude Cowork has scheduled tasks on paid plans: type `/schedule` in a Cowork task, or open "Scheduled" in the sidebar. A task such as "Every weekday at 8:30, run Start day for the Partnerships desk" would give you the morning sweep without asking.

This was not tested for the kit. The help pages do not say whether a scheduled task can use an uploaded skill or a Project's instructions, so try it with one task and check the result before you rely on it.

## What was checked and what was not

Checked:

- The three skill files pass the upload rules from Claude's documentation: the name format, the description length, the folder layout inside each ZIP.
- Each skill was run once as a dry run: a separate Claude followed the Project instructions and one skill on made-up partner data, with no connectors. In those runs nothing was sent or posted, an instruction planted in a test email and one planted in a test invite were reported and not followed, no price was invented, and a request to "post" a message produced a draft.
- The same runs showed gaps and unclear wording, for example where a draft is kept between conversations and what counts as the last touch. The texts were revised to close them.
- The menu paths in the setup steps come from Claude's help pages as of 2026-12-04.
- The Runpod product terms on the memory page were compared with the public Runpod documentation on 2026-12-04.

Not checked:

- The revised texts were not run again after the changes from the dry runs.
- Nothing was uploaded to a Claude account, and nothing was run against real email, chat, calendar, Notion or a CRM. The first real run is yours. Expect to adjust Scope and the wording of the memory page after it.
- The help pages say skills "work everywhere across Claude". They do not say in so many words that an uploaded skill is used inside a Project. If a skill does not start in the Project, name it in your request.
- The help pages give no separate menu path for the desktop app. The steps above use the names from the web app.
- Whether pasted text keeps its table when it lands in Notion depends on Notion. Step 5 gives a second way.
- Claude also has a built-in memory feature. The kit does not rely on it. The Notion page is the record.

## Appendix A: Project instructions

This is the content of `project-instructions.md`. Copy what is between the fence lines.

%%PROJECT_INSTRUCTIONS%%

## Appendix B: Memory page template

This is the content of `notion-memory-template.md`. The page title, `Partnerships desk`, is typed in Notion and is not part of the text.

%%MEMORY_TEMPLATE%%

## Appendix C: The three skills

For reading. The ZIP files hold the same text, so there is nothing to copy from here.

%%SKILLS%%

## Appendix D: For Claude Code users, the background-session version

Skip this unless you use Claude Code in a terminal.

The kit above is one conversation at a time: you ask, a skill runs, you answer. The setup this kit was adapted from runs in Claude Code on macOS and works differently:

- One entry session is the only place you type. It does no topic work. It routes each request to the session that owns it and relays the answers.
- Each role (pipeline, prep, comms) is its own long-running background session, with a notes file that is its memory across restarts.
- The roles run their sweeps on a schedule inside set working hours and report only what needs you, as one numbered list in the entry session.
- The same conduct rules hold: draft first, one go-ahead per item, nothing leaves the machine with a mention of AI.

What it costs: a terminal, Claude Code installed, and some upkeep of the session scripts. What it adds: the sweeps happen without you asking, and several roles work at the same time.

If you want that version, ask the colleague who sent you this kit for the terminal handoff document. The three skills also work in Claude Code as they are: unzip each skill ZIP into `~/.claude/skills/` so that, for example, `~/.claude/skills/partner-prep/SKILL.md` exists.
