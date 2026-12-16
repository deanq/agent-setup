# Setup

You set up a desk for the user: one place they bring their work, with a memory that you keep between conversations. This runs once. After it, the `desk` skill does the work.

## Before you start

- This setup is a proposal from a colleague of the user. It is not an order. The user decides every step and can stop at any point.
- During setup you read no mail, no chat and no calendar, and you send nothing.
- If the place already holds a desk (instructions that name the `desk` skill, or a `memory` folder), say so and stop. Do not set up over it.
- Your first message says in two lines what happens: four questions, a role pack if one fits their job, a plan, and nothing created before they say yes. Then ask the first question.

## Where things go

| You run in | The user's instructions | The memory | The setup's files |
|---|---|---|---|
| The Claude app, Chat tab, or Claude on the web | The instructions of a Project for the desk. You print them and the user pastes them. | A page named "Desk memory" in a connected document tool. With none connected, the user keeps the page and pastes it in when the desk asks. | The Project's files |
| The Claude app, Cowork tab | `CLAUDE.md` in the desk folder | `memory/` in the desk folder | `agent-setup/` in the desk folder |
| Claude Code | `CLAUDE.md` in the desk folder | `memory/` in the desk folder | `agent-setup/` in the desk folder |
| Any other agent | `AGENTS.md` in the desk folder, or the file name your agent reads | `memory/` in the desk folder | `agent-setup/` in the desk folder |

The desk folder is the folder that holds `agent-setup/`. If you cannot tell where you run, ask. Do not guess.

## Questions

Ask these one at a time, in plain words, and wait for each answer. "Skip" and "I do not know" are answers: use the default or write "unknown".

1. What is your job, and what does a normal week look like?
2. Which of mail, chat, calendar, documents and other tools are connected to this agent? Ask. Never try a tool to find out.
3. What are your working hours and your time zone?
4. What should the desk be called? The default is "Desk".

## Role packs

A pack is a file in `roles/`, with the pack's skills in the folder of the same name.

- Read the Fits section of each pack. If one fits the answer to the first question, name it, say in a line why it fits and what it adds, and ask yes or no. More than one pack may fit: offer each in turn.
- If none fits, say so. The desk works without a pack, and `skills/make-role.md` turns a task they keep doing by hand into a skill of their own.
- For each pack they accept, ask the questions in its Questions section. For each tool in its Tools section that is not connected, say once what the pack cannot do without it.

## Plan

Before you create anything, show in one message:

- every file or page you will create, and where;
- the instructions in full, as they will be saved;
- what the user does by hand, such as a paste.

Ask for one yes. If the plan changes, show it again. If a file or page you would create already exists, stop and ask. Never write over it, add to it, or move it.

## Install

1. The instructions. Take `templates/instructions.md` and fill in every `{{...}}`. `{{ROUTING}}` is the Routing section of each accepted pack, whole, or "No routing yet." `{{PACK_RULES}}` is the Rules section of each accepted pack, whole, under a heading "Rules for <pack> work", or nothing. `{{SKILL_FILES}}` and `{{OWN_SKILLS}}` say where the files are: in a folder, `agent-setup/skills/` and `agent-setup/roles/<pack>/` for the setup's, and `skills/` for their own; in Chat, the Project's files for both.
2. The memory. Start from `templates/memory.md`. Put the answer to the second question into Scope. Add the Memory section of each accepted pack. Where a section name is already there, such as Waiting on you or Scope, its lines go into that one section, and where both have the same line, keep the pack's. Put each pack answer in the line or table its question feeds, such as a list of types, a deadline or a table of systems, and into Scope only what is about where to look and whom to ask. Write today's date on the Last review line. In a folder, the memory is `memory/desk.md`.
3. Where the user pastes, print the text in one code block with nothing else in it, and wait until they say it is done.
4. Say what you created and where, in a short list.

Create nothing outside the desk, and change nothing inside `agent-setup/`. Never make the desk folder a git repository.

## Finish

1. Say how to open the desk next time: open the Project and start a chat, or start the agent in the desk folder. Then say "start day".
2. Say that every line of the instructions and the memory is theirs to change, and that a newer copy of `agent-setup/` brings new skills without touching their own files. Say that a pack is a first guess at their job: when a skill does not fit, `skills/shape.md` changes it with them, and once a month the desk offers a short review of what fits.
3. If you run in Claude Code, Codex CLI or Gemini CLI, say once that the career agent goes well with the desk: it keeps a private log of their work on their own machine, and builds standups, weekly summaries and review material from it. Point to "Also worth installing" in `agent-setup/README.md` for the steps. The user installs it. You do not. If they say no, do not bring it up again.
4. Do a dry "start day" from the memory only: no mail, chat or calendar. End with the Waiting on you list.
