#!/usr/bin/env bash
set -euo pipefail

MAX_LINES="${AGENT_RULES_MAX_DIFF_LINES:-400}"
MAX_FILES="${AGENT_RULES_MAX_DIFF_FILES:-15}"

STAGED_FILES="$(git diff --cached --name-only)"
if [[ -z "$STAGED_FILES" ]]; then
  exit 0
fi

# 1. Block real .env files
BAD_ENV="$(echo "$STAGED_FILES" | grep -E '(^|/)\.env($|\.)' | grep -vE '\.env\.(example|sample|template)$' || true)"
if [[ -n "$BAD_ENV" ]]; then
  echo "BLOCKED: Refusing to commit env file(s):" >&2
  echo "$BAD_ENV" >&2
  exit 1
fi

# 2. Block common secret tokens in added lines
ADDED_CONTENT="$(git diff --cached -U0 | grep -E '^\+[^+]' || true)"
if echo "$ADDED_CONTENT" | grep -qE '(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|sk-[A-Za-z0-9]{32,}|-----BEGIN (RSA|EC|OPENSSH) PRIVATE KEY-----)'; then
  echo "BLOCKED: Possible secret or private key found in staged changes." >&2
  exit 1
fi

# 3. Warn on large diffs
FILE_COUNT="$(echo "$STAGED_FILES" | wc -l | tr -d ' ')"
LINE_COUNT="$(git diff --cached --numstat | awk '{if ($1 != "-") add+=$1; if ($2 != "-") del+=$2} END {print add+del+0}')"
if [[ "$FILE_COUNT" -gt "$MAX_FILES" || "$LINE_COUNT" -gt "$MAX_LINES" ]]; then
  echo "WARNING: Large staged diff (${FILE_COUNT} files, ${LINE_COUNT} lines; caps ${MAX_FILES}/${MAX_LINES})." >&2
fi

exit 0
