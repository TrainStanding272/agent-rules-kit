# AgentRules Kit

Free, browser-based generator for `AGENTS.md`, `CLAUDE.md`, and `llms.txt` repository files with built-in AI coding agent safety guardrails.

- **Live generator:** https://trainstanding272.github.io/agent-rules-kit/
- **Starter Pack (£12.99 one-off):** https://gumroad.com/l/agents-md-claude-md-llms-txt-starter-pack
- **Support & issues:** https://github.com/TrainStanding272/agent-rules-kit/issues

## What Runs Here

- `site/` - Static HTML/CSS/JS generator (zero backend, zero cookies, privacy-first cookieless counts only).
- `packs/` - 5 ready-to-copy stack packs (`python`, `node-typescript`, `react-nextjs`, `go`, `docker-compose`).
- `ci-guardrails/` - Reusable GitHub Actions guardrail workflow and local pre-commit hook.
- `install.sh` - 1-command Bash installer for any repository.
- `scripts/build_pack.py` - Builds the downloadable ZIP and listing images into `dist/`.
- `scripts/publish_gumroad.py` - Publishes or updates the Gumroad listing using `GUMROAD_ACCESS_TOKEN`.
- `tests/test_smoke.py` - Deterministic smoke tests for files, copy hygiene, ZIP pack, installer, and JS generator.

## Run Tests Locally

```bash
python3 -m unittest discover -s tests -v
```
