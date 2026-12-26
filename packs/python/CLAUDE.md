# CLAUDE.md (Python)

Use this file alongside `AGENTS.md` when working in this Python repository.

## Workflow
1. Read the relevant module and existing tests before making edits.
2. Propose the smallest change that solves the task cleanly.
3. Run `ruff check .` and `pytest -q` after every meaningful edit.
4. Keep diffs tight (aim for under 400 lines and 15 files per PR).

## Commands
- Tests: `pytest -q`
- Single test file: `pytest tests/test_example.py -q`
- Lint: `ruff check .`
- Format: `ruff format .`

## Hard Rules
- Never read, echo, or commit `.env` files or real credentials.
- Never add new packages to `pyproject.toml` or `requirements.txt` without noting why.
- Never disable failing tests or weaken assertions just to make CI pass.
- Never run destructive commands (`rm -rf`, `git reset --hard`, force-push to `main`).

## Style
- Python 3.12+ syntax (`X | Y` unions, `from __future__ import annotations` where helpful).
- Clear docstrings on public classes and non-obvious helper functions.
- Write concise, plain-English commit messages and PR descriptions.
