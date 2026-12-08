#!/usr/bin/env python3
"""Build a Role Kit (the guide and its skills bundle) from that kit's source folder.

    python3 -B ~/.claude/roles/handoff/build_role_kit.py [--kit <name>] [<guide.md> [<skills-bundle.zip>]]

With no --kit the Head of Partnerships kit is built. VARIANTS lists the kits.

Why: a kit is for someone who uses Claude desktop or claude.ai, not the
terminal. Each role is an Agent Skill that is uploaded as a ZIP, so the
checksummed single file and extract.py of the other two builders do not apply.
What is reused from build.py is the file checks and the personal-detail scan.

How: the kit's source folder holds final text. The build checks every file,
fills the four directives in guide.md, and writes two outputs:
  - the guide, with the Project instructions, the memory page template and
    every skill embedded for reading and copying;
  - a bundle ZIP that holds one upload-ready ZIP per skill (<name>.zip with
    <name>/SKILL.md inside, the layout the upload expects), plus the Project
    instructions and the memory page template as plain files to copy from.

What can go wrong: a skill whose frontmatter breaks an upload rule, a file
that carries a personal or internal detail, or a directive that is missing
from guide.md. The build prints the file and line, returns 1 and writes
nothing. A kit name that is not in VARIANTS ends with the usage text and
exit code 2.
"""
import argparse
import io
import pathlib
import re
import sys
import typing
import zipfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build  # noqa: E402  (needs HERE on sys.path)

DOWNLOADS = pathlib.Path.home() / "Downloads"


class Variant(typing.NamedTuple):
    """One kit: where its sources are, where its outputs go, who it is for."""

    source: pathlib.Path
    guide: pathlib.Path
    bundle: pathlib.Path
    # Matches the named recipient, who may appear in the guide's prose and
    # nowhere else. None for a kit that names nobody.
    recipient: typing.Optional[re.Pattern]


VARIANTS = {
    "partnerships": Variant(
        source=HERE / "kit-partnerships-src",
        guide=DOWNLOADS / "role-kit-head-of-partnerships.md",
        bundle=DOWNLOADS / "role-kit-head-of-partnerships-skills.zip",
        recipient=re.compile(r"Colby|Henderson"),
    ),
    "account-managers": Variant(
        source=HERE / "kit-account-managers-src",
        guide=DOWNLOADS / "role-kit-account-managers.md",
        bundle=DOWNLOADS / "role-kit-account-managers-skills.zip",
        recipient=None,
    ),
}
DEFAULT_KIT = "partnerships"

GUIDE_TEMPLATE = "guide.md"
PROJECT_INSTRUCTIONS = "project-instructions.md"
MEMORY_TEMPLATE = "notion-memory-template.md"
SKILL_FILE = "SKILL.md"

# Upload rules. Names: platform docs. Description: the help article for
# uploads says 200 and the platform docs say 1,024; the lower one cannot fail.
NAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
NAME_LIMIT = 64
RESERVED_WORDS = ("claude", "anthropic")
DESCRIPTION_LIMIT = 200
BODY_LINE_LIMIT = 500
FRONTMATTER = re.compile(r"\A---\n(?P<fields>.*?)\n---\n", re.DOTALL)
FIELD = re.compile(r"(?P<key>[a-z-]+): (?P<value>\S.*)")
REQUIRED_FIELDS = ("name", "description")
# The description is written without quotes. YAML ends such a value at ": ",
# starts a comment at " #", and reads a leading non-letter as syntax.
YAML_UNSAFE = re.compile(r": | #|\A[^A-Za-z]")

# Internal tools, connector tool names, chat member IDs, ticket IDs, company
# addresses and the old spelling of the company name.
KIT_LEAKS = re.compile(
    r"(?i:pr-manager|fnox|sparkfire|quinanola|mcp__|@runpod\.io)"
    r"|RunPod|RUNPOD|\b[CU]0[A-Z0-9]{8,}\b|\b[A-Z]{2,6}-\d{2,}\b"
)
# Fixed entry time, so that a rebuild of unchanged sources is byte-identical.
ZIP_ENTRY_TIME = (2026, 12, 4, 0, 0, 0)
FILE_MODE = 0o644


def scan(where, text, pattern, kind):
    for number, line in enumerate(text.split("\n"), 1):
        hit = pattern.search(line)
        if hit:
            raise build.BuildError(f"{where}:{number}: {kind} {hit.group(0)!r}: {line[:140]}")


def read_source(source, rel):
    path = source / rel
    if not path.is_file():
        raise build.BuildError(f"{rel}: missing under {source}")
    text = path.read_text(encoding="utf-8")
    build.check(rel, text)
    scan(rel, text, KIT_LEAKS, "internal detail")
    return text


def read_embedded(source, rel, recipient):
    text = read_source(source, rel)
    if recipient:
        scan(rel, text, recipient, "recipient name outside the guide")
    return text


def parse_frontmatter(rel, text):
    block = FRONTMATTER.match(text)
    if not block:
        raise build.BuildError(f"{rel}: no frontmatter block at the top")
    fields = {}
    for line in block["fields"].split("\n"):
        field = FIELD.fullmatch(line)
        if not field:
            raise build.BuildError(f"{rel}: frontmatter line is not 'key: value' on one line: {line[:80]!r}")
        fields[field["key"]] = field["value"]
    unknown = sorted(set(fields) - set(REQUIRED_FIELDS))
    if unknown:
        raise build.BuildError(f"{rel}: frontmatter field {', '.join(unknown)} is not one this build checks")
    return fields, text[block.end():]


def check_skill(rel, folder, text):
    fields, body = parse_frontmatter(rel, text)
    for key in REQUIRED_FIELDS:
        if key not in fields:
            raise build.BuildError(f"{rel}: frontmatter has no {key}")
    name, description = fields["name"], fields["description"]
    if not NAME_PATTERN.fullmatch(name) or len(name) > NAME_LIMIT:
        raise build.BuildError(
            f"{rel}: name {name!r} must be lowercase letters, digits and hyphens, at most {NAME_LIMIT} characters"
        )
    if name != folder:
        raise build.BuildError(f"{rel}: name {name!r} must equal its folder name {folder!r}")
    reserved = next((word for word in RESERVED_WORDS if word in name), None)
    if reserved:
        raise build.BuildError(f"{rel}: name {name!r} contains the reserved word {reserved!r}")
    if len(description) > DESCRIPTION_LIMIT:
        raise build.BuildError(
            f"{rel}: description is {len(description)} characters, the upload limit is {DESCRIPTION_LIMIT}"
        )
    if "<" in description or ">" in description:
        raise build.BuildError(f"{rel}: description must not contain angle brackets")
    unsafe = YAML_UNSAFE.search(description)
    if unsafe:
        raise build.BuildError(
            f"{rel}: description is not a plain YAML value: {unsafe.group(0)!r} at character {unsafe.start() + 1}"
        )
    body_lines = body.count("\n")
    if body_lines > BODY_LINE_LIMIT:
        raise build.BuildError(f"{rel}: body has {body_lines} lines, the guidance is at most {BODY_LINE_LIMIT}")
    return {"name": name, "description": description, "text": text}


def load_skills(source, recipient):
    folders = sorted(path.parent for path in (source / "skills").glob(f"*/{SKILL_FILE}"))
    if not folders:
        raise build.BuildError(f"no skills under {source / 'skills'}")
    skills = []
    for folder in folders:
        rel = f"skills/{folder.name}/{SKILL_FILE}"
        skills.append(check_skill(rel, folder.name, read_embedded(source, rel, recipient)))
    return skills


def fenced(text):
    return f"{build.FENCE}markdown\n{text}{build.FENCE}"


def skill_table(skills):
    rows = ["| Skill | When Claude uses it |", "|---|---|"]
    rows += [f"| `{skill['name']}` | {skill['description']} |" for skill in skills]
    return "\n".join(rows)


def skill_blocks(skills):
    return "\n\n".join(f"### `{skill['name']}/{SKILL_FILE}`\n\n{fenced(skill['text'])}" for skill in skills)


def render_guide(template, directives):
    doc = template
    for directive, value in directives.items():
        if doc.count(directive) != 1:
            raise build.BuildError(f"{GUIDE_TEMPLATE} must contain {directive} exactly once")
        doc = doc.replace(directive, value)
    return doc.rstrip("\n") + "\n"


def zip_bytes(entries):
    """Return a ZIP of (name, bytes) entries with fixed metadata."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries:
            info = zipfile.ZipInfo(name, date_time=ZIP_ENTRY_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = FILE_MODE << 16
            archive.writestr(info, data)
    return buffer.getvalue()


def bundle_bytes(skills, paste_ready):
    """One upload ZIP per skill, plus the texts the reader pastes, as plain files."""
    uploads = [
        (f"{skill['name']}.zip", zip_bytes([(f"{skill['name']}/{SKILL_FILE}", skill["text"].encode("utf-8"))]))
        for skill in skills
    ]
    pastes = [(rel, text.encode("utf-8")) for rel, text in paste_ready.items()]
    return zip_bytes(uploads + pastes)


def build_kit(source, guide_path, bundle_path, log=sys.stderr, recipient=None):
    """Check the sources and write the guide and the bundle. Returns 0, or 1 with nothing written.

    recipient: a pattern for the one person the guide may name; that name is
    then rejected in every embedded file. None when the kit names nobody.
    """
    source, guide_path, bundle_path = (pathlib.Path(p) for p in (source, guide_path, bundle_path))
    try:
        skills = load_skills(source, recipient)
        paste_ready = {
            rel: read_embedded(source, rel, recipient) for rel in (PROJECT_INSTRUCTIONS, MEMORY_TEMPLATE)
        }
        guide = render_guide(
            read_source(source, GUIDE_TEMPLATE),
            {
                "%%SKILL_TABLE%%": skill_table(skills),
                "%%PROJECT_INSTRUCTIONS%%": fenced(paste_ready[PROJECT_INSTRUCTIONS]),
                "%%MEMORY_TEMPLATE%%": fenced(paste_ready[MEMORY_TEMPLATE]),
                "%%SKILLS%%": skill_blocks(skills),
            },
        )
        bundle = bundle_bytes(skills, paste_ready)
    except build.BuildError as error:
        print(f"build failed: {error}", file=log)
        return 1
    for path in (guide_path, bundle_path):
        path.parent.mkdir(parents=True, exist_ok=True)
    guide_path.write_text(guide, encoding="utf-8")
    bundle_path.write_bytes(bundle)
    names = ", ".join(skill["name"] for skill in skills)
    print(f"wrote {guide_path}: {guide.count(chr(10))} lines", file=log)
    print(f"wrote {bundle_path}: {len(skills)} upload ZIPs ({names}) and {len(paste_ready)} texts", file=log)
    return 0


def parse_args(argv, variants):
    parser = argparse.ArgumentParser(description="Build a Role Kit: the guide and its skills bundle.")
    parser.add_argument("--kit", choices=sorted(variants), default=DEFAULT_KIT, help="which kit (default: %(default)s)")
    parser.add_argument("guide", nargs="?", help="where to write the guide (default: the kit's file in ~/Downloads)")
    parser.add_argument("bundle", nargs="?", help="where to write the skills bundle (default: the kit's file in ~/Downloads)")
    return parser.parse_args(argv)


def main(argv, variants=VARIANTS, log=sys.stderr):
    args = parse_args(argv, variants)
    variant = variants[args.kit]
    return build_kit(
        variant.source,
        args.guide or variant.guide,
        args.bundle or variant.bundle,
        log=log,
        recipient=variant.recipient,
    )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
