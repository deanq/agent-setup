# --- extractor start ---
"""Stage and install the files embedded in the orchestrator handoff doc.

    python3 extract.py stage   <handoff.md> <values.json> <staging-dir> [<group> ...]
    python3 extract.py install <staging-dir> [<claude-dir>]

stage    Checks each embedded file against the sha256 in its marker line, fills
         the @@NAME@@ placeholders from values.json, and writes the result under
         <staging-dir>. It writes nowhere else. <staging-dir> must be empty.
         The "core" group is always staged; name more groups (one per example
         role) to add them. values.json needs only the placeholders that the
         staged groups use.
install  Copies the staged tree into <claude-dir> (default ~/.claude). It copies
         nothing if any target file already exists with different content.

Why it exists: the doc carries about 1,800 lines of scripts, agent files and
skills. Retyping them by hand would change them; this copies them exactly.
"""
import hashlib
import json
import pathlib
import re
import shutil
import sys

MARKER = re.compile(
    r"^<!-- handoff-file path=(?P<path>\S+) group=(?P<group>[a-z]+) mode=(?P<mode>[0-7]{3}) sha256=(?P<sha>[0-9a-f]{64}) -->\n"
    r"````[a-z]*\n(?P<body>.*?\n)````$",
    re.MULTILINE | re.DOTALL,
)
TOTAL = re.compile(r"^<!-- handoff-files total=(\d+) -->$", re.MULTILINE)
PLACEHOLDER = re.compile(r"@@([A-Z_]+)@@")
CORE_GROUP = "core"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def stage(doc, values_path, staging_dir, extra_groups=()):
    text = pathlib.Path(doc).read_text(encoding="utf-8")
    values = json.loads(pathlib.Path(values_path).read_text(encoding="utf-8"))
    staging = pathlib.Path(staging_dir)
    if staging.exists() and any(staging.iterdir()):
        return fail(f"{staging} is not empty; stage into a new directory")

    total = TOTAL.search(text)
    files = list(MARKER.finditer(text))
    if not total or int(total.group(1)) != len(files):
        return fail(f"found {len(files)} embedded files, doc declares {total.group(1) if total else 'none'}; the doc is damaged")

    known = {match["group"] for match in files}
    unknown = sorted(set(extra_groups) - known)
    if unknown:
        return fail(f"unknown group {', '.join(unknown)}; the doc has: {', '.join(sorted(known))}")
    wanted = {CORE_GROUP, *extra_groups}

    outputs = []
    for match in files:
        if match["group"] not in wanted:
            continue
        rel = pathlib.PurePosixPath(match["path"])
        if rel.is_absolute() or ".." in rel.parts:
            return fail(f"unsafe path in marker: {rel}")
        body = match["body"]
        if hashlib.sha256(body.encode("utf-8")).hexdigest() != match["sha"]:
            return fail(f"sha256 mismatch for {rel}; the doc was altered after it was built")
        missing = sorted({name for name in PLACEHOLDER.findall(body) if not values.get(name)})
        if missing:
            return fail(f"values.json has no value for {', '.join(missing)} (needed by {rel})")
        outputs.append((rel, int(match["mode"], 8), PLACEHOLDER.sub(lambda m: values[m.group(1)], body)))

    for rel, mode, content in outputs:
        target = staging / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        target.chmod(mode)
    print(f"staged {len(outputs)} files (groups: {', '.join(sorted(wanted))}) under {staging}; nothing is installed yet")
    return 0


def install(staging_dir, claude_dir=None):
    staging = pathlib.Path(staging_dir)
    target_root = pathlib.Path(claude_dir) if claude_dir else pathlib.Path.home() / ".claude"
    sources = sorted(path for path in staging.rglob("*") if path.is_file())
    if not sources:
        return fail(f"no files under {staging}")

    conflicts = []
    for source in sources:
        target = target_root / source.relative_to(staging)
        if target.exists() and target.read_bytes() != source.read_bytes():
            conflicts.append(target)
    if conflicts:
        print("these files already exist with different content; nothing was copied:", file=sys.stderr)
        for target in conflicts:
            print(f"  {target}", file=sys.stderr)
        return 1

    for source in sources:
        target = target_root / source.relative_to(staging)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    print(f"installed {len(sources)} files under {target_root}")
    return 0


def main(argv):
    if len(argv) >= 4 and argv[0] == "stage":
        return stage(argv[1], argv[2], argv[3], argv[4:])
    if len(argv) in (2, 3) and argv[0] == "install":
        return install(*argv[1:])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
# --- extractor end ---
