#!/usr/bin/env python3
"""Build the company-neutral handoff doc from the files under generic-src/.

    python3 -B ~/.claude/roles/handoff/build_generic.py [<output.md>]

Why: the standard build (build.py) copies the live files and only swaps the
owner's name, paths and IDs. This variant ships rewritten files with company,
product, tool and people names removed, kept as a source tree next to this
script so the live files stay untouched.

How: generic-src/ mirrors the layout under ~/.claude. Each file there is final
text, placeholders included; nothing is transformed. Rendering format, checks,
manifest, placeholder table and payload come from build.py, so extract.py
reads both docs the same way.

What can go wrong: a file in generic-src/ that is missing, has a wrong mode,
or carries a string from GENERIC_LEAKS (the build stops and prints the line).
"""
import hashlib
import pathlib
import re
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build  # noqa: E402  (needs HERE on sys.path)

SOURCE = HERE / "generic-src"
TEMPLATE = HERE / "template-generic.md"
DEFAULT_OUTPUT = pathlib.Path.home() / "Downloads/orchestrator-handoff-generic.md"

WORK_HOURS_TESTS = "roles/bin/tests/test_work_hours.py"

GENERIC_GROUPS = {
    "core": build.GROUPS["core"] + [WORK_HOURS_TESTS],
    "pr": build.GROUPS["pr"],
    "reviews": build.GROUPS["reviews"],
    "obs": ["agents/role-obs.md", "agents/obs-query.md", "skills/role-obs/SKILL.md"],
    "rel": ["agents/role-rel.md", "skills/role-rel/SKILL.md"],
    "build": ["agents/role-build.md", "skills/role-build/SKILL.md"],
}

# Company, tool and connector names, and the role names this variant renamed.
GENERIC_LEAKS = re.compile(
    r"(?i:runpod|pr-manager|fnox|flash|sparkfire|quinanola|mcp__|role-dd|role-sdk|dd-query)"
    r"|\brole-r\b|\bDD\b|\bSDK\b|\b[CU]0[A-Z0-9]{8,}\b"
)


def check_generic(where, text):
    for number, line in enumerate(text.split("\n"), 1):
        leak = GENERIC_LEAKS.search(line)
        if leak:
            raise build.BuildError(f"{where}:{number}: company detail {leak.group(0)!r} survived: {line[:140]}")


def render_file(rel, group):
    source = SOURCE / rel
    if not source.is_file():
        raise build.BuildError(f"{rel}: missing under {SOURCE}")
    text = source.read_text(encoding="utf-8")
    build.check(rel, text)
    check_generic(rel, text)
    mode = format(source.stat().st_mode & 0o777, "03o")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    language = build.LANGUAGES.get(source.suffix, "bash")
    block = (
        f"### `{rel}`\n\n"
        f"<!-- handoff-file path={rel} group={group} mode={mode} sha256={sha} -->\n"
        f"{build.FENCE}{language}\n{text}{build.FENCE}\n"
    )
    return {"rel": rel, "group": group, "mode": mode, "text": text, "block": block}


def main(argv):
    output = pathlib.Path(argv[0]) if argv else DEFAULT_OUTPUT
    if build.OWNER is None:
        print(f"warning: {build.OWNER_PROBLEM}; owner names are not checked in this build", file=sys.stderr)
    # manifest_table, placeholder_table and payload iterate build.GROUPS.
    build.GROUPS = GENERIC_GROUPS
    try:
        files = [render_file(rel, group) for group, rels in GENERIC_GROUPS.items() for rel in rels]
        extractor = (HERE / "extract.py").read_text(encoding="utf-8")
        doc = TEMPLATE.read_text(encoding="utf-8")
        for directive, value in (
            ("%%EXTRACTOR%%", extractor.rstrip("\n")),
            ("%%MANIFEST%%", build.manifest_table(files)),
            ("%%PLACEHOLDERS%%", build.placeholder_table(files)),
            ("%%FILES%%", build.payload(files)),
        ):
            if doc.count(directive) != 1:
                raise build.BuildError(f"{TEMPLATE.name} must contain {directive} exactly once")
            doc = doc.replace(directive, value)
        # The last file block and the template each end with a newline.
        doc = doc.rstrip("\n") + "\n"
        leak = build.HARD_LEAKS.search(doc)
        if leak:
            line = doc[: leak.start()].count("\n") + 1
            raise build.BuildError(f"doc line {line}: personal detail {leak.group(0)!r} in the prose")
        check_generic("doc", doc)
    except build.BuildError as error:
        print(f"build failed: {error}", file=sys.stderr)
        return 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(doc, encoding="utf-8")
    build.print_review(files)
    lines = sum(f["text"].count("\n") for f in files)
    print(f"--- wrote {output}: {len(files)} files, {lines} embedded lines, {doc.count(chr(10))} doc lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
