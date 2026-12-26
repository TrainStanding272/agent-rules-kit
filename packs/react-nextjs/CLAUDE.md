# CLAUDE.md (React & Next.js)

Use this file alongside `AGENTS.md` for React and Next.js tasks.

## Workflow
1. Inspect existing routes in `app/`, shared UI in `components/`, and tokens in global CSS before editing.
2. Reuse existing components and styles before creating new ones.
3. Run `lint`, `tsc --noEmit`, `test`, and `build` before finishing.
4. Keep PRs small (under 400 lines and 15 files).

## Commands
- Dev server: `npm run dev`
- Lint: `npm run lint`
- Type check: `npx tsc --noEmit`
- Build: `npm run build`

## Hard Rules
- Never place private API keys or secrets inside `NEXT_PUBLIC_*` variables or client components.
- Never commit `.env.local` or build artefacts (`.next/`, `out/`).
- Never bypass React hydration warnings or TypeScript strict checks silently.
- Never run destructive shell commands (`rm -rf`, force-push to `main`).

## UI Notes
- Prefer Server Components by default; keep `'use client'` boundaries small.
- Write clear accessible labels and preserve keyboard navigation.
