#!/usr/bin/env bash
# Dump every existing comment on a PR (issue comments, review bodies, inline
# review comments) so new findings can be deduped against bot and human
# reviewers before anything is proposed.
#
# Usage: bash dump_comments.sh owner/repo N > queues/bots-owner-repo-N.md
set -euo pipefail

REPO="$1"
N="$2"
BODY_CHARS=1500

gh api --paginate "repos/$REPO/issues/$N/comments" \
  --jq ".[] | \"### ISSUE \(.user.login)\n\(.body[0:$BODY_CHARS])\n\""
gh api --paginate "repos/$REPO/pulls/$N/reviews" \
  --jq ".[] | select(.body != \"\") | \"### REVIEW \(.user.login) \(.state) @\(.commit_id[0:8])\n\(.body[0:$BODY_CHARS])\n\""
gh api --paginate "repos/$REPO/pulls/$N/comments" \
  --jq ".[] | \"### INLINE \(.user.login) \(.path):\(.line // .original_line) @\(.commit_id[0:8])\n\(.body[0:$BODY_CHARS])\n\""
