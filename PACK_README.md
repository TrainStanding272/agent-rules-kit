# AgentRules Kit: Multi-Stack Starter Pack (v1.0)

Production-ready `AGENTS.md`, `CLAUDE.md`, and `llms.txt` templates for 5 core stacks, plus automated CI safety guardrails and a 1-command installer.

## What Is Inside

- `packs/python/` - Python 3.12, pytest, ruff, virtual environments, typing rules.
- `packs/node-typescript/` - Node 22, TypeScript strict mode, pnpm/npm scripts, ESLint.
- `packs/react-nextjs/` - React and Next.js App Router, Server Components, Playwright/Vitest.
- `packs/go/` - Go 1.22+, `go test -race`, `go vet`, module hygiene.
- `packs/docker-compose/` - Dockerfile hardening, multi-stage builds, Compose healthchecks, secret mounts.
- `ci-guardrails/agent-guardrails.yml` - GitHub Actions check for diff-size caps, secret leaks, and banned destructive commands.
- `ci-guardrails/pre-commit-guard.sh` - Local Git pre-commit hook to block `.env` files, keys, and oversized diffs before commit.
- `install.sh` - 1-command installer that copies stack templates (and optional CI guardrails) into any repo.

## Quick Install

```bash
chmod +x install.sh
./install.sh --stack python --target /path/to/your/repo --with-ci
```

Supported `--stack` values:

- `python`
- `node-typescript`
- `react-nextjs`
- `go`
- `docker-compose`

Helpful flags:

- `--dry-run` - Print planned changes without writing files.
- `--with-ci` - Also install `.github/workflows/agent-guardrails.yml` and `scripts/pre-commit-guard.sh`.
- `--force` - Overwrite existing `AGENTS.md`, `CLAUDE.md`, or `llms.txt` files.

## Recommended Local Pre-Commit Hook

After running with `--with-ci`:

```bash
ln -sf ../../scripts/pre-commit-guard.sh /path/to/your/repo/.git/hooks/pre-commit
```

## Editing Tips

1. Replace placeholder repo names, URLs, and test commands with your real project values.
2. Keep `AGENTS.md` and `CLAUDE.md` short and specific so coding agents follow every rule.
3. Update `llms.txt` whenever you add a major doc page, CLI flag, or API route.

## Support

Open an issue at https://github.com/TrainStanding272/agent-rules-kit/issues.

All templates are provided as-is for use in personal and commercial software repositories.
