# CLAUDE.md (Node.js & TypeScript)

Use this file with `AGENTS.md` for Node.js and TypeScript work.

## Workflow
1. Check `package.json` scripts and `tsconfig.json` before adding commands or dependencies.
2. Make minimal, strictly typed changes that follow existing folder patterns.
3. Run `tsc --noEmit`, lint, and tests before reporting completion.
4. Keep PR diffs small (under 400 lines and 15 files).

## Commands
- Type check: `npm run typecheck` or `npx tsc --noEmit`
- Lint: `npm run lint`
- Test: `npm test`
- Build: `npm run build`

## Hard Rules
- Never use `any` or `@ts-ignore` to silence type errors without a clear comment explaining why.
- Never commit `.env` files, tokens, or private keys.
- Never run `npm install -g` or mutate global system packages unnecessarily.
- Never run destructive commands (`rm -rf`, `git push --force` to `main`).

## Style
- Use ES modules (`import`/`export`) and Node 22 built-ins where practical.
- Handle promise rejections and HTTP error statuses explicitly.
- Keep PR notes short, direct, and focused on what changed and how it was tested.
