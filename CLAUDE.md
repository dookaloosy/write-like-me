# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

write-like-me — a Python CLI tool that analyzes writing samples, extracts a style profile, and installs a Claude Code skill (`/write-like-me`) so Claude can write in the user's voice.

## Build & Install

```bash
pip install -e ".[api,dev]"    # dev install with all extras
```

## Test

```bash
pytest                         # run all tests
pytest tests/test_parsers.py   # run a single test file
pytest -k "test_text"          # run tests matching a pattern
```

## Architecture

**Primary flow (Claude Code skills)**: Writing samples → `parse` CLI → text extraction → Claude Code analyzes style → `save-profile` CLI → Profile JSON → `/write-like-me` skill

**Alternative flow (direct API)**: Writing samples → Parsers → Claude API analysis → Profile JSON

### Key modules

- `src/write_like_me/cli.py` — click-based CLI: `parse`, `analyze`, `show`, `save-profile`, `install-skill`, `profiles`
- `src/write_like_me/analyzer.py` — orchestrator for the direct CLI analysis path
- `src/write_like_me/parsers/` — file format parsers (text, docx, pdf), dispatched by extension
- `src/write_like_me/analysis/claude_analyzer.py` — two-phase Claude API analysis (Haiku extraction → Sonnet synthesis), used only by the `analyze` CLI command
- `src/write_like_me/analysis/nlp_analyzer.py` — pure NLP fallback using regex heuristics
- `src/write_like_me/analysis/prompts.py` — Claude API prompts for extraction, synthesis, and merge
- `src/write_like_me/analysis/profile_schema.py` — Pydantic models defining the style profile structure
- `src/write_like_me/profile.py` — profile and manifest I/O, file hashing for incremental updates
- `src/write_like_me/installer.py` — installs both skills, detects install method (PATH vs venv)

### Skills

- `skill_template/analyze-my-writing.SKILL.md.template` — `/analyze-my-writing` skill: parses samples via CLI, then Claude Code analyzes style and saves the profile. No API key needed.
- `skill_template/SKILL.md.template` — `/write-like-me` skill: injects the profile and writes in the user's style.

### Profile storage

- Default profile: `~/.local/share/write-like-me/style-profile.json`
- Default manifest: `~/.local/share/write-like-me/samples.manifest.json`
- Named profiles: `~/.local/share/write-like-me/profiles/<name>/style-profile.json`
- Named manifests: `~/.local/share/write-like-me/profiles/<name>/samples.manifest.json`
- Skill: `~/.claude/skills/write-like-me/SKILL.md` (installed by `install-skill` command)

All CLI commands that read or write profiles accept `--profile <name>` to target a named profile. Without it, the default profile is used. The two modes are independent — default for single-voice users, named profiles for multiple voices.

### Analysis modes

Claude API mode uses two phases: per-sample extraction (Haiku, cheap) then cross-sample synthesis (Sonnet, quality). The `--append` flag triggers a merge flow instead of full re-synthesis. NLP fallback produces the same schema but with metric-based descriptions instead of qualitative analysis.

### Skill template

`skill_template/SKILL.md.template` contains `{{CLI_PATH}}` placeholder. The installer replaces it with the detected binary path and copies to `~/.claude/skills/`.
