# AGENTS.md — AgentRules Kit

Repo-level rules for AI coding agents working in `TrainStanding272/agent-rules-kit`.

## 1. Strict Industry & Brand Isolation
- Keep this repository completely standalone: zero links, emails, slugs, or references to other brands or unrelated repos.
- Use GitHub Issues (`https://github.com/TrainStanding272/agent-rules-kit/issues`) for buyer support and bug reports.

## 2. Zero-PII & Security Guardrails
- Never commit API tokens, OAuth secrets, personal emails, private URLs, external Drive/Docs/Sheets links, or spreadsheet IDs.
- Static site (`site/`) runs 100% client-side with zero backend, zero cookies, and privacy-first cookieless page counts only.

## 3. Verified Truth Tables & Spreadsheet Checks
- Keep all generated rules, templates, and pack versions aligned with verified JSON specs and statutory/official references where applicable (including HMRC 2026/27 JSON truth table conventions when demonstrating tax-safe agent templates).
- If any bundled spreadsheet artefact is generated, recalculate formulas via LibreOffice headless and assert zero `#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`, `#N/A`, or `#ERROR!` cells.

## 4. Plain British English Humanisation Gate
- Write buyer-facing docs, site copy, and Gumroad metadata in plain British English.
- Enforce zero em-dashes (`—`) in Gumroad titles/summaries, Discover tags `<= 19` chars, and concise non-hype wording passing `check_copy_humanisation`-style checks.

## 5. Token-Burn & Context Hygiene
- Pipe verbose test, build, and linter outputs through `tail -n 30` or failure `grep`.
- Use targeted `rg` searches and narrow line-range file reads rather than loading full directories or generated artefacts.
- Route routine edits, pack tweaks, and doc updates to Gemini Flash.
- Exclude build outputs and binaries listed in `.antigravityignore`.

## 6. Dual-Agent Handoffs & Verification
- Use git-ignored `HANDOFF.md` (copied from `HANDOFF.md.example`) to pass concise state between agent sessions.
- Verify changes before pushing: `python3 -m unittest discover -s tests -q | tail -n 20`.
