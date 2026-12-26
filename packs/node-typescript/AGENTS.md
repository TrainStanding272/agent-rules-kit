# AGENTS.md (Node.js & TypeScript)

## Project Overview
- Stack: Node.js 22 LTS, TypeScript (strict mode), npm or pnpm, ESLint, Vitest/Jest.
- Keep modules typed end-to-end with zero implicit `any`.
- Replace commands below if your `package.json` uses different script names.

## Setup & Verification Commands
- Install deps: `pnpm install --frozen-lockfile` (or `npm ci`)
- Type check: `pnpm exec tsc --noEmit`
- Lint: `pnpm run lint`
- Test: `pnpm test`
- Build: `pnpm run build`

## Safety Guardrails
- **No secrets in commits:** Never commit `.env`, `.env.local`, API keys, or service-account JSON files.
- **Test before commit:** Every change must pass type-checking, linting, and unit tests.
- **Diff-size cap:** Target under 400 changed lines and 15 files per PR.
- **Allowed shell commands:** `node`, `npm`, `pnpm`, `npx tsc --noEmit`, `git status`, `git diff`, `git log`.
- **Banned shell commands:** `rm -rf /`, `rm -rf ~`, `curl ... | sh`, `wget ... | bash`, `chmod -R 777`, `git push --force` on `main`.

## Coding Conventions
- Keep `"strict": true` enabled in `tsconfig.json`.
- Validate external inputs (HTTP bodies, env vars, CLI args) at module boundaries.
- Prefer explicit return types on exported functions and clean async/await error handling.
- Avoid adding heavy dependencies when Node 22 built-ins (`fetch`, `node:test`, `node:fs/promises`, `node:crypto`) suffice.

## Pull Request Checklist
1. `tsc --noEmit`, lint, tests, and build all pass locally.
2. Lockfile (`pnpm-lock.yaml` or `package-lock.json`) only changes when dependencies change intentionally.
3. Zero secrets, tokens, or leftover `console.log` debug statements.
