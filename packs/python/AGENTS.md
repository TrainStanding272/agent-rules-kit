# AGENTS.md (Python)

## Project Overview
- Stack: Python 3.12+, pytest, ruff, virtual environments.
- Keep functions small, typed, and well-tested.
- Replace `<package_name>` and commands below with your actual repository layout.

## Setup & Verification Commands
- Install deps: `python3 -m pip install -e ".[dev]"` (or `pip install -r requirements.txt`)
- Lint & format check: `ruff check . && ruff format --check .`
- Type check: `mypy src` (if configured)
- Run tests: `pytest -q` (always run before committing)

## Safety Guardrails
- **No secrets in commits:** Never commit `.env`, API keys, tokens, or private certificates. Use `.env.example` for placeholder variable names.
- **Test before commit:** Every code change must pass `pytest -q` and `ruff check .`.
- **Diff-size cap:** Keep PRs focused (target under 400 changed lines and 15 files). Split unrelated refactors into separate PRs.
- **Allowed shell commands:** `python3`, `pytest`, `ruff`, `mypy`, `pip list`, `git status`, `git diff`, `git log`.
- **Banned shell commands:** `rm -rf /`, `rm -rf ~`, `curl ... | sh`, `wget ... | bash`, `chmod -R 777`, `git push --force` on `main`.

## Coding Conventions
- Use type hints on all public functions and return types.
- Prefer standard library modules (`pathlib`, `json`, `dataclasses`, `urllib`) before adding new third-party dependencies.
- Never catch bare `except:` silently; handle specific exceptions and keep error messages clear.
- Keep configuration in environment variables or dedicated config files, not hardcoded in source modules.

## Pull Request Checklist
1. Changes match the requested scope with no stray files.
2. Unit tests added or updated for new behaviour and bug fixes.
3. `pytest -q` and `ruff check .` pass with zero errors.
4. No secrets, personal data, or debug `print()` calls left behind.
