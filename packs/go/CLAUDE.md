# CLAUDE.md (Go)

Use this file alongside `AGENTS.md` for Go repositories.

## Workflow
1. Read the target package and `*_test.go` files before editing.
2. Keep interfaces small and define them where consumed, not where implemented.
3. Run `gofmt -l .`, `go vet ./...`, and `go test -race ./...` after changes.
4. Keep diffs tight (under 400 lines and 15 files).

## Commands
- Format: `gofmt -w .`
- Vet: `go vet ./...`
- Test: `go test -race -v ./...`
- Build: `go build ./...`

## Hard Rules
- Never ignore returned errors silently.
- Never commit secrets, tokens, or compiled binaries.
- Never run destructive shell commands (`rm -rf`, force-push to `main`).
- Avoid adding new external dependencies when the standard library solves the task.

## Style
- Idiomatic Go naming, table-driven tests, clear error wrapping with `%w`.
- Concise comments explaining *why*, not restating *what*.
