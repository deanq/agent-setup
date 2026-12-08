"""Build a GitHub review payload from a review-queue file.

Usage: python3 -I scripts/build_review.py <queue.md> <files.json> <sha> <out.json>
Only entries marked "Decision: approve" are included. Each line must fall
inside a right-side diff hunk or the script exits non-zero.
"""
import json
import re
import sys

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.M)


def parse_queue(text):
    entries = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        meta = dict(re.findall(r"^- (File|Line|Decision): (.*)$", block, re.M))
        body = block.split("- Body:\n", 1)[1].strip() if "- Body:\n" in block else ""
        if meta.get("Decision", "").strip() == "approve":
            entries.append((meta["File"].strip(), int(meta["Line"]), body))
    return entries


def ranges(patch):
    return [(int(a), int(a) + int(b or 1) - 1) for a, b in HUNK.findall(patch or "")]


def main(queue_path, files_path, sha, out_path):
    entries = parse_queue(open(queue_path).read())
    if not entries:
        sys.exit("no approved entries")
    patches = {f["filename"]: f.get("patch") for f in json.load(open(files_path))}
    comments = []
    for path, line, body in entries:
        if path not in patches:
            sys.exit(f"{path} not in PR files")
        if not any(lo <= line <= hi for lo, hi in ranges(patches[path])):
            sys.exit(f"{path}:{line} outside hunks {ranges(patches[path])}")
        if "\u2014" in body or "\u2013" in body:
            sys.exit(f"{path}:{line} body has an em/en dash")
        comments.append({"path": path, "line": line, "side": "RIGHT", "body": body})
    payload = {"commit_id": sha, "event": "COMMENT", "body": "", "comments": comments}
    json.dump(payload, open(out_path, "w"))
    print(f"{len(comments)} comment(s) -> {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
