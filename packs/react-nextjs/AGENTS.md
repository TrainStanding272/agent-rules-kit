# AGENTS.md (React & Next.js)

## Project Overview
- Stack: React 19, Next.js (App Router), TypeScript, Tailwind CSS or CSS Modules, Vitest/Playwright.
- Default to Server Components; add `'use client'` only where browser APIs, state, or event handlers are required.

## Setup & Verification Commands
- Install deps: `pnpm install --frozen-lockfile` (or `npm ci`)
- Lint: `pnpm run lint`
- Type check: `pnpm exec tsc --noEmit`
- Unit tests: `pnpm test`
- Production build: `pnpm run build`

## Safety Guardrails
- **No secrets in commits or client bundles:** Never expose private keys via `NEXT_PUBLIC_*` env vars and never commit `.env.local`.
- **Test before commit:** Lint, type-check, unit tests, and `build` must succeed before merging UI changes.
- **Diff-size cap:** Target under 400 changed lines and 15 files per PR.
- **Allowed shell commands:** `node`, `npm`, `pnpm`, `npx tsc --noEmit`, `git status`, `git diff`, `git log`.
- **Banned shell commands:** `rm -rf /`, `rm -rf ~`, `curl ... | sh`, `wget ... | bash`, `chmod -R 777`, `git push --force` on `main`.

## Coding Conventions
- Keep components accessible (semantic HTML, keyboard focus, labels, alt text, sufficient contrast).
- Check responsive layouts across mobile (375px) and desktop viewports.
- Avoid unescaped `dangerouslySetInnerHTML` with untrusted content.
- Keep data fetching inside Server Components or dedicated API helpers rather than duplicating fetch logic in leaf components.

## Pull Request Checklist
1. `lint`, `tsc --noEmit`, `test`, and `build` pass with zero errors.
2. No private secrets leaked into `NEXT_PUBLIC_*` variables.
3. Both mobile and desktop states verified for UI changes.
