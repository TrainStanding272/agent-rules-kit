# CLAUDE.md (Docker & Compose)

Use this file alongside `AGENTS.md` for Dockerfile and Docker Compose tasks.

## Workflow
1. Read `Dockerfile`, `compose.yml`/`docker-compose.yml`, and `.dockerignore` before editing.
2. Prefer small multi-stage builds with pinned base tags and non-root users.
3. Validate with `docker compose config --quiet` before finishing.
4. Keep PRs focused (under 400 lines and 15 files).

## Commands
- Validate YAML: `docker compose config --quiet`
- Build: `docker compose build`
- Status: `docker compose ps`

## Hard Rules
- Never run `docker system prune -af --volumes` or delete persistent named volumes without explicit user confirmation.
- Never copy `.env` or secrets into image layers.
- Never mount `/var/run/docker.sock` writeable into untrusted containers.
- Never expose admin databases or internal APIs on `0.0.0.0` by default.

## Style
- Keep `.dockerignore` strict so `.git`, `.env`, and local caches stay out of build contexts.
- Document every required environment variable in `.env.example`.
