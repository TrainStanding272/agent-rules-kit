# AGENTS.md (Go)

## Project Overview
- Stack: Go 1.22+, Go modules, standard `testing`, `go vet`, `gofmt`.
- Keep packages focused, idiomatic, and explicit about errors and context cancellation.

## Setup & Verification Commands
- Format check: `gofmt -l .` (must return empty output)
- Static checks: `go vet ./...`
- Tests with race detector: `go test -race ./...`
- Build: `go build ./...`

## Safety Guardrails
- **No secrets in commits:** Never hardcode credentials, tokens, or private keys in `.go` files or commit `.env`.
- **Test before commit:** Always run `gofmt -l .`, `go vet ./...`, and `go test -race ./...` before committing.
- **Diff-size cap:** Target under 400 changed lines and 15 files per PR.
- **Allowed shell commands:** `go test`, `go vet`, `go build`, `gofmt`, `git status`, `git diff`, `git log`.
- **Banned shell commands:** `rm -rf /`, `rm -rf ~`, `curl ... | sh`, `wget ... | bash`, `chmod -R 777`, `git push --force` on `main`.

## Coding Conventions
- Return wrapped errors using `fmt.Errorf("context: %w", err)`; never discard errors with `_` unless explicitly safe and commented.
- Pass `context.Context` as the first parameter on I/O, network, and database functions.
- Prefer the Go standard library before adding third-party modules to `go.mod`.
- Always set HTTP client and server timeouts (`ReadHeaderTimeout`, `Timeout`).

## Pull Request Checklist
1. `gofmt -l .` produces zero unformatted files.
2. `go vet ./...`, `go test -race ./...`, and `go build ./...` pass.
3. `go.mod` / `go.sum` are tidy (`go mod tidy` only if dependencies changed).
