#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STACK=""
TARGET="."
WITH_CI=0
DRY_RUN=0
FORCE=0

usage() {
  cat <<'EOF'
Usage: ./install.sh --stack <stack> [--target <dir>] [--with-ci] [--dry-run] [--force]

Stacks:
  python
  node-typescript
  react-nextjs
  go
  docker-compose

Flags:
  --target <dir>  Destination repository directory (default: .)
  --with-ci       Also copy CI guardrail workflow and pre-commit hook script
  --dry-run       Show actions without modifying files
  --force         Overwrite existing destination files
  -h, --help      Show this help text
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --stack)
      STACK="${2:-}"
      shift 2
      ;;
    --target)
      TARGET="${2:-}"
      shift 2
      ;;
    --with-ci)
      WITH_CI=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: Unknown argument '$1'" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "$STACK" in
  python|node-typescript|react-nextjs|go|docker-compose) ;;
  *)
    echo "Error: --stack must be one of: python, node-typescript, react-nextjs, go, docker-compose" >&2
    exit 1
    ;;
esac

PACK_DIR="${SCRIPT_DIR}/packs/${STACK}"
if [[ ! -d "$PACK_DIR" ]]; then
  echo "Error: Pack directory not found: ${PACK_DIR}" >&2
  exit 1
fi

copy_file() {
  local src="$1"
  local dst="$2"
  local mode="${3:-0644}"
  if [[ -f "$dst" && "$FORCE" -ne 1 ]]; then
    echo "SKIP (exists, use --force to overwrite): ${dst}"
    return 0
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "DRY-RUN: copy ${src} -> ${dst}"
    return 0
  fi
  mkdir -p "$(dirname "$dst")"
  cp "$src" "$dst"
  chmod "$mode" "$dst"
  echo "INSTALLED: ${dst}"
}

copy_file "${PACK_DIR}/AGENTS.md" "${TARGET}/AGENTS.md" 0644
copy_file "${PACK_DIR}/CLAUDE.md" "${TARGET}/CLAUDE.md" 0644
copy_file "${PACK_DIR}/llms.txt" "${TARGET}/llms.txt" 0644

if [[ "$WITH_CI" -eq 1 ]]; then
  copy_file "${SCRIPT_DIR}/ci-guardrails/agent-guardrails.yml" "${TARGET}/.github/workflows/agent-guardrails.yml" 0644
  copy_file "${SCRIPT_DIR}/ci-guardrails/pre-commit-guard.sh" "${TARGET}/scripts/pre-commit-guard.sh" 0755
fi

echo "Done. Stack=${STACK} Target=${TARGET} WithCI=${WITH_CI} DryRun=${DRY_RUN}"
