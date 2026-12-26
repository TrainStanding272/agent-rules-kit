# AGENTS.md (Docker & Compose)

## Project Overview
- Stack: Docker, Docker Compose v2, multi-stage builds, hardened non-root containers.
- Prioritise reproducible builds, least-privilege containers, and clean secret handling.

## Setup & Verification Commands
- Validate Compose config: `docker compose config --quiet`
- Build images: `docker compose build`
- Lint Dockerfile (if installed): `hadolint Dockerfile`
- Check running health: `docker compose ps`

## Safety Guardrails
- **No secrets in images or commits:** Never bake API keys, `.env`, or credentials into `ENV`, `ARG`, or `COPY`. Use Docker secrets or runtime env injection with `.env.example`.
- **Test before commit:** Run `docker compose config --quiet` and build verification before committing container changes.
- **Diff-size cap:** Target under 400 changed lines and 15 files per PR.
- **Allowed shell commands:** `docker compose config`, `docker compose build`, `docker compose ps`, `hadolint`, `git status`, `git diff`, `git log`.
- **Banned shell commands:** `rm -rf /`, `rm -rf ~`, `docker system prune -af --volumes`, `curl ... | sh`, `chmod -R 777`, `git push --force` on `main`.

## Hardening Conventions
- Pin base image tags (prefer versioned `-slim` or `-alpine` tags over `:latest`).
- Run application processes as a non-root `USER` inside containers.
- Add `HEALTHCHECK` instructions or Compose `healthcheck` blocks for long-running services.
- Never mount `/var/run/docker.sock` unless explicitly required and read-only (`:ro`).
- Bind internal-only ports to `127.0.0.1` instead of `0.0.0.0`.

## Pull Request Checklist
1. `docker compose config --quiet` exits 0 with zero syntax errors.
2. Images use pinned base tags and non-root runtime users.
3. No `.env` files, secrets, or unnecessary host volume mounts committed.
