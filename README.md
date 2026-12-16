# Agent setup

A short guide your AI agent reads to set up a desk for you: one place you bring your work, with a memory it keeps between conversations. It asks a few questions about your job, offers a role pack if one fits, shows you a plan, and creates nothing until you say yes.

## Start

**Claude app, Chat tab, or Claude on the web**

1. Create a Project for your desk.
2. Add the files of this repository to the Project's files.
3. Start a chat in the Project and say: "Read setup.md and set me up."

**Claude app, Cowork tab**

1. Download this repository as a zip and unzip it into a folder named `desk`, so it sits at `desk/agent-setup`. If the unzipped folder is named `agent-setup-main`, rename it to `agent-setup`.
2. Select the `desk` folder and say: "Read agent-setup/AGENTS.md and set me up."

**Claude Code or another agent**

```
git clone https://github.com/runpod/agent-setup ~/desk/agent-setup
cd ~/desk
```

Start your agent there and say: "Read agent-setup/AGENTS.md and set me up."

## What is in it

- `skills/setup.md`: the setup itself.
- `skills/desk.md`: how the desk works every day: start day, end day, and the list of what is waiting on you.
- `skills/make-role.md`: turns a task you keep doing by hand into a skill of your own.
- `skills/shape.md`: changes the desk as your job shows what it needs: a skill that does not fit, a routing row, a memory section, and a short review once a month.
- `skills/team.md`: how to grow one desk into a few sessions that run on a schedule, and when not to.
- `roles/`: role packs. Each pack file says who it fits, adds rules and memory sections, and its folder holds its skills.
- `templates/`: the instructions and the memory the setup fills in.

## When one desk is not enough

Start with one desk. If a duty has to run while you are away, or one conversation can no longer hold the job, say to your desk: "Read skills/team.md and plan a team with me." It needs an agent that can run several sessions on your machine, such as Claude Code. In the Cowork tab you can still have a check run on a schedule: say "Read skills/team.md and set up a scheduled check." The desk designs the sessions with you, starts every duty in shadow (it reports what it would have done and writes nothing), and creates nothing before you say yes.

The full repository also holds a worked example of the session you would talk to: an orchestrator for Claude Code with its scripts and five example roles. A copy shared as a zip usually leaves it out. If your copy has `build_generic.py`, `python3 -B build_generic.py <output.md>` writes the example as one document that you give to your Claude Code session.

## Also worth installing

If you use Claude Code, Codex CLI or Gemini CLI, install the career agent as well. It keeps a private log of your work on your own machine, drafts your standup from your activity, and turns the log into weekly summaries and review material. The desk remembers what is open. The career agent remembers what you did.

In Claude Code:

```
/plugin marketplace add runpod/career-agent
/plugin install career-agent
```

It needs `uv` on your machine and access to the `runpod/career-agent` repository. The README of that repository has the steps for Codex CLI and Gemini CLI.

## What is yours

After setup, your desk's instructions, its memory and any skill you make are yours. Change any line. This repository stays as it is.

A role pack is a first guess at your job. When a skill does not fit, say to your desk: "Read skills/shape.md and change this with me." It makes your own copy of the skill and changes the copy, so an update of this repository never undoes your change.

## Updating

Pull the repository again (`git pull` in `agent-setup/`), or download it and replace the `agent-setup` folder, or replace the files in your Project. Your own files are not touched. A rule that changed here is not copied into your instructions: compare them yourself if you want it.

## Removing

Delete the desk folder, or the Project.
