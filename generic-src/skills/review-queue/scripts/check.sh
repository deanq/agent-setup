#!/usr/bin/env bash
# Report what changed on each tracked PR since the head it was last reviewed at.
#
# Reads owner/repo/N/sha8 lines from $REVIEW_QUEUE_HOME/tracked.txt (default
# ~/.claude/review-queue). For each PR prints state, current head, review
# decision, mergeability, commits since the reviewed head, and every review
# thread started by @@OWNER_GH@@ with its resolution state and latest reply.
#
# Usage: bash check.sh            # all tracked PRs
#        bash check.sh myrepo/42   # only specs containing the filter
set -uo pipefail

STATE_DIR="${REVIEW_QUEUE_HOME:-$HOME/.claude/review-queue}"
TRACKED="$STATE_DIR/tracked.txt"
REVIEWER="@@OWNER_GH@@"
MAX_COMMIT_LINES=12

[ -s "$TRACKED" ] || { echo "no tracked PRs in $TRACKED"; exit 0; }

THREADS_QUERY='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:100){nodes{isResolved isOutdated comments(first:20){nodes{author{login} body path line}}}}}}}'
THREADS_JQ='.data.repository.pullRequest.reviewThreads.nodes[]
  | select(.comments.nodes[0].author.login=="REVIEWER")
  | "  [\(if .isResolved then "RESOLVED" else "open" end)\(if .isOutdated then ",outdated" else "" end)] \(.comments.nodes[0].path):\(.comments.nodes[0].line // "-") replies=\(.comments.nodes|length-1)\(if (.comments.nodes|length)>1 then " last=\(.comments.nodes[-1].author.login): \(.comments.nodes[-1].body|gsub("\n";" ")|.[0:160])" else "" end)"'

grep -v '^\s*$' "$TRACKED" | grep -- "${1:-}" | while IFS=/ read -r owner repo n base; do
  echo "=== $owner/$repo#$n (reviewed $base)"
  head=$(gh pr view "$n" --repo "$owner/$repo" --json headRefOid -q .headRefOid) || { echo "  gh pr view failed"; continue; }
  gh pr view "$n" --repo "$owner/$repo" --json state,isDraft,reviewDecision,mergeable \
    --jq "\"state=\(.state) draft=\(.isDraft) head=${head:0:8} decision=\(.reviewDecision) mergeable=\(.mergeable)\""
  gh api "repos/$owner/$repo/compare/$base...$head" \
    --jq '"commits since: \(.ahead_by)", (.commits[] | "  \(.sha[0:8]) \(.commit.message | split("\n")[0])")' 2>&1 | head -"$MAX_COMMIT_LINES"
  gh api graphql -f query="$THREADS_QUERY" -F o="$owner" -F r="$repo" -F n="$n" \
    --jq "${THREADS_JQ//REVIEWER/$REVIEWER}"
done
