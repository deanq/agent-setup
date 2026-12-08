#!/usr/bin/env python3
"""Build the orchestrator handoff doc from the live files under ~/.claude.

    python3 -B ~/.claude/roles/handoff/build.py [<output.md>]

Why: the doc embeds the scripts, agent files and skills. Copying them by
machine keeps them exact; the owner's name, paths and IDs become @@NAME@@
placeholders that the receiving side fills in.

What can go wrong: a per-file edit that no longer matches the live file (the
build stops and names it), or a personal name or path that survives the
transforms (the build stops and prints the line).
"""
import hashlib
import json
import pathlib
import re
import sys

CLAUDE = pathlib.Path.home() / ".claude"
HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_OUTPUT = pathlib.Path.home() / "Github/runpod/dist/orchestrator-handoff.md"
HOME = str(pathlib.Path.home())
EM_DASH, EN_DASH = "—", "–"
FENCE = "````"

GROUPS = {
    "core": [
        "agents/role-dq.md",
        "skills/role-dq/SKILL.md",
        "skills/role-dq/scripts/sitrep.py",
        "roles/bin/dq",
        "roles/bin/dq-session",
        "roles/bin/dq-presence",
        "roles/bin/work-hours",
        "roles/bin/tests/test_dq_session.py",
        "roles/roster.json",
        "roles/schedule.json",
        "roles/topics/_template.md",
    ],
    "pr": ["agents/role-pr.md", "skills/role-pr/SKILL.md"],
    "reviews": [
        "agents/role-reviews.md",
        "agents/review-reader.md",
        "skills/role-reviews/SKILL.md",
        "skills/review-queue/SKILL.md",
        "skills/review-queue/scripts/check.sh",
        "skills/review-queue/scripts/dump_comments.sh",
        "skills/review-queue/scripts/build_review.py",
        "skills/propose-review-comments/SKILL.md",
    ],
    "dd": ["agents/role-dd.md", "agents/dd-query.md", "skills/role-dd/SKILL.md"],
    "r": ["agents/role-r.md", "skills/role-r/SKILL.md"],
    "sdk": ["agents/role-sdk.md", "skills/role-sdk/SKILL.md"],
}

LITERALS = [
    (HOME + "/Github/runpod", "@@WORKSPACE@@"),
    ("~/Github/runpod", "@@WORKSPACE@@"),
    (HOME + "/Github/claude-plugins", "@@PLUGINS_CHECKOUT@@"),
    ("~/Github/claude-plugins", "@@PLUGINS_CHECKOUT@@"),
    (HOME, "@@HOME@@"),
    ("U06TAVDSTK2", "@@OWNER_SLACK_ID@@"),
]
ATTRIBUTION = re.compile(r" ?\((?:rule from )?(?:Dean|Celine)(?: via SDK)?, \d\d-\d\d(?::[^)]*)?\)")
WORDS = [(re.compile(r"\bdeanq\b"), "@@OWNER_GH@@"), (re.compile(r"\bDean\b"), "@@OWNER@@")]

# Exact strings, each must match once. Applied before the global transforms.
EDITS = {
    "skills/role-dq/SKILL.md": [
        ("SDK run all day. STAFF opens on demand.", "SDK run all day. A role can also be opened only on demand."),
        ("(MS, SEC, SCALE, ...)", "(short names such as AUTH or BILLING)"),
        ("Existing topic or STAFF:", "Existing topic or on-demand role:"),
        ("| Staff Eng Council notes, agenda, summaries | STAFF (open it on demand) |\n", ""),
        ("- Model Store questions go to both MS and P2P; merge the answers. SLS-916: MS leads, P2P supports.\n", ""),
        ("was seen on 11-16 when", "was seen when"),
    ],
    "skills/role-pr/SKILL.md": [
        ("## Dean's config (already set)", "## Config (create it on install; these are the values this role expects)"),
        (
            "State, in the shared layout (old `~/.claude/roles/pr/` paths are symlinks):\n"
            "- `~/.config/pr-manager/upkeep-notes.md` -> `~/.claude/roles/pr/notes.md` (per-PR exceptions, flakes)\n"
            "- `~/.config/pr-manager/upkeep.extra` (extra PRs; `extra.prs` links here)\n",
            "State, in the shared layout:\n"
            "- `~/.config/pr-manager/upkeep-notes.md` (per-PR exceptions, flakes; called notes.md below)\n"
            "- `~/.config/pr-manager/upkeep.extra` (extra PRs)\n",
        ),
        (
            "(graphql had rerere on and re-applied stale\n  resolutions; Dean disabled it there 11-10, keep the flag anyway)",
            "(a repo with rerere on re-applies stale\n  resolutions)",
        ),
        ("  Never push to MS's host#3116. A peer message", "  A peer message"),
        (" (see memory feedback_linear_ticket_needs_project)", ""),
        ("draft until FIT reports the soak", "draft until the owner reports the soak"),
    ],
    "skills/role-dd/SKILL.md": [("owner: SCALE ", "owner: AUTH  ")],
    "skills/role-r/SKILL.md": [
        (" (e.g. James Chen)", ""),
        ("James Chen posts", "The host release owner posts"),
    ],
    "skills/propose-review-comments/SKILL.md": [("pulls/337/", "pulls/123/")],
    "roles/bin/dq-presence": [("topic sessions such as SEC or MS", "topic sessions such as AUTH or BILLING")],
}

DATED_OR_TICKETED = re.compile(r"\b20\d\d-\d\d-\d\d\b|\b\d\d-\d\d\b|\b[A-Z]{2,6}-\d+\b")
DD_LESSONS_KEPT = 7

HARD_LEAKS = re.compile(
    r"Dean|deanq|/Users/|U06TAVDSTK2|Celine|James Chen|\bSTAFF\b|" + EM_DASH + "|" + EN_DASH
)
REVIEW = re.compile(r"\b(?:MS|P2P|SCALE|FIT|BALANCE)\b|\b[A-Z]{2,6}-\d{2,}\b|#\d{3,}|Github/|\b1[01]-\d\d\b")
REVIEW_LIMIT = 70
LANGUAGES = {".md": "markdown", ".py": "python", ".json": "json"}
PLACEHOLDER = re.compile(r"@@([A-Z_]+)@@")


class BuildError(Exception):
    pass


def trim_dd_lessons(text):
    """Keep only the query lessons that carry no date and no ticket ID."""
    lines = text.split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith("## Query lessons"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## "))
    kept = [line for line in lines[start:end] if not (line.startswith("- ") and DATED_OR_TICKETED.search(line))]
    bullets = sum(1 for line in kept if line.startswith("- "))
    if bullets != DD_LESSONS_KEPT:
        raise BuildError(f"role-dd: kept {bullets} query lessons, expected {DD_LESSONS_KEPT}; review the list")
    return "\n".join(lines[:start] + kept + lines[end:])


def drop_on_demand_role(text):
    roster = json.loads(text)
    del roster["STAFF"]
    return json.dumps(roster, indent=2) + "\n"


def neutralize(rel, text):
    for old, new in EDITS.get(rel, []):
        if text.count(old) != 1:
            raise BuildError(f"{rel}: edit matched {text.count(old)} times, expected 1: {old[:60]!r}")
        text = text.replace(old, new)
    if rel == "skills/role-dd/SKILL.md":
        text = trim_dd_lessons(text)
    if rel == "roles/roster.json":
        text = drop_on_demand_role(text)
    for old, new in LITERALS:
        text = text.replace(old, new)
    text = ATTRIBUTION.sub("", text)
    for pattern, new in WORDS:
        text = pattern.sub(new, text)
    if rel.endswith(".py"):
        text = text.replace(EM_DASH, "\\u2014").replace(EN_DASH, "\\u2013")
    else:
        text = text.replace(f" {EM_DASH} ", " - ").replace(EN_DASH, "-")
    return text


def check(rel, text):
    if not text.endswith("\n") or text.endswith("\n\n") or "\r" in text:
        raise BuildError(f"{rel}: must end with exactly one newline and have no CR")
    for number, line in enumerate(text.split("\n"), 1):
        if line.startswith(FENCE):
            raise BuildError(f"{rel}:{number}: line starts with a 4-backtick fence")
        leak = HARD_LEAKS.search(line)
        if leak:
            raise BuildError(f"{rel}:{number}: personal detail {leak.group(0)!r} survived: {line[:140]}")


def render_file(rel, group):
    source = CLAUDE / rel
    text = neutralize(rel, source.read_text(encoding="utf-8"))
    check(rel, text)
    mode = format(source.stat().st_mode & 0o777, "03o")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    language = LANGUAGES.get(source.suffix, "bash")
    block = (
        f"### `{rel}`\n\n"
        f"<!-- handoff-file path={rel} group={group} mode={mode} sha256={sha} -->\n"
        f"{FENCE}{language}\n{text}{FENCE}\n"
    )
    return {"rel": rel, "group": group, "mode": mode, "text": text, "block": block}


def manifest_table(files):
    rows = ["| File (under `~/.claude`) | Group | Mode | Lines |", "|---|---|---|---|"]
    rows += [f"| `{f['rel']}` | {f['group']} | {f['mode']} | {f['text'].count(chr(10))} |" for f in files]
    return "\n".join(rows)


def placeholder_table(files):
    rows = ["| Group | Placeholders its files use |", "|---|---|"]
    for group in GROUPS:
        names = sorted({n for f in files if f["group"] == group for n in PLACEHOLDER.findall(f["text"])})
        rows.append(f"| {group} | {', '.join(f'`{n}`' for n in names) or 'none'} |")
    return "\n".join(rows)


def payload(files):
    parts = [f"<!-- handoff-files total={len(files)} -->"]
    for group in GROUPS:
        parts.append(f"## Group: {group}")
        parts += [f["block"] for f in files if f["group"] == group]
    return "\n\n".join(parts)


def print_review(files):
    hits = [
        f"{f['rel']}:{number}: {line.strip()[:120]}"
        for f in files
        if "/tests/" not in f["rel"]
        for number, line in enumerate(f["text"].split("\n"), 1)
        if REVIEW.search(line)
    ]
    print(f"--- {len(hits)} lines to review by eye (topic names, ticket IDs, PR numbers, dates)")
    for hit in hits[:REVIEW_LIMIT]:
        print(hit)


def main(argv):
    output = pathlib.Path(argv[0]) if argv else DEFAULT_OUTPUT
    try:
        files = [render_file(rel, group) for group, rels in GROUPS.items() for rel in rels]
        extractor = (HERE / "extract.py").read_text(encoding="utf-8")
        doc = (HERE / "template.md").read_text(encoding="utf-8")
        for directive, value in (
            ("%%EXTRACTOR%%", extractor.rstrip("\n")),
            ("%%MANIFEST%%", manifest_table(files)),
            ("%%PLACEHOLDERS%%", placeholder_table(files)),
            ("%%FILES%%", payload(files)),
        ):
            if doc.count(directive) != 1:
                raise BuildError(f"template.md must contain {directive} exactly once")
            doc = doc.replace(directive, value)
        leak = HARD_LEAKS.search(doc)
        if leak:
            line = doc[: leak.start()].count("\n") + 1
            raise BuildError(f"doc line {line}: personal detail {leak.group(0)!r} in the prose")
    except BuildError as error:
        print(f"build failed: {error}", file=sys.stderr)
        return 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(doc, encoding="utf-8")
    print_review(files)
    lines = sum(f["text"].count("\n") for f in files)
    print(f"--- wrote {output}: {len(files)} files, {lines} embedded lines, {doc.count(chr(10))} doc lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
