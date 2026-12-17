---
name: localmind-cli
description: >-
  LocalMind gives any AI coding agent a persistent conversation-memory log: appends user and assistant messages to an append-only CSV at a chosen location (per-project temporary, user-global XDG/AppData/LOCALAPPDATA, repo-local, or custom via LOCALMIND_LOG_PATH) and searches history by keyword. Use when the user asks to remember, recall, or review past conversations or wants cross-session context. Keywords: localmind, memory log, conversation history, CSV log, persistent memory, offline-first.
license: MIT (see bundled LICENSE file)
compatibility: Requires Python 3 on PATH; standard library only; no network access.
metadata:
  author: Ven-Ray
  version: "0.1.0"
---

# LocalMind — Agent Skills package

## When to use this skill

- The user asks you to remember, recall, or review past conversations.
- The user wants cross-session context for ongoing work.
- The user asks where logs are stored.

## Prerequisites

Verify the interpreter first: run `python3 --version`; if no Python 3 exists, stop and tell the user how to install it — do not attempt logging.

## Configuration: choosing log storage

The destination is one environment variable, `LOCALMIND_LOG_PATH`. Unset → `.localmind/LocalMind.csv` relative to the CWD; parent dirs are auto-created. Because the default follows the working directory, set `LOCALMIND_LOG_PATH` to an absolute path for any history that must be searchable across sessions and projects; otherwise each directory starts a fresh log.

Set `LOCALMIND_LOG_PATH=<absolute path>` in the harness's environment configuration or shell profile so it is present for every session, then confirm with `python3 scripts/localmind_log.py path` — it prints the resolved absolute path actually in use.

Options to present at install/configure time:

| Option | Destination |
|---|---|
| A. Per-project temporary | `<working-project>/.localmind/LocalMind.csv` (gitignore it) |
| B. User-global persistent | Linux `~/.local/share/localmind-cli/`, macOS `~/Library/Application Support/localmind-cli/`, Windows `%LOCALAPPDATA%\localmind-cli\` |
| C. Skill-repo-local | `<skill-install-dir>/.localmind/LocalMind.csv` |
| D. Custom path | Any path set in `LOCALMIND_LOG_PATH` |

The log is append-only; columns are `timestamp, session_id, role, message`; header written on first use.

## Privacy & clearing

The log stores full conversation text (user and assistant messages) in plaintext CSV. Warn users never to paste secrets, tokens, or credentials into logged conversations — especially with option B (one long-lived global file). The supported reset is deleting the CSV file; the log is append-only by design and the script has no delete subcommand (do not attempt one). Keep every log location gitignored.

## Log commands

Run these from the skill's install directory, or invoke the script by absolute path (`python3 <skill-dir>/scripts/localmind_log.py …`). All examples below use `python3`.

- Append a message: `python3 scripts/localmind_log.py log <user|assistant> "<message text>" [--session ID]`
- Keyword search of history: `python3 scripts/localmind_log.py query "<keywords>" [--limit N]`
- Confirm the resolved destination: `python3 scripts/localmind_log.py path`

The `log` session defaults to `$LOCALMIND_SESSION_ID` or `default`.

## If something fails

- No Python 3 (`python3 --version` fails): stop; tell the user to install Python 3, then retry. Do not attempt logging without it.
- Write error naming a path: the destination is unwritable — set `LOCALMIND_LOG_PATH` elsewhere (or pick option B/D) and re-run.
- Query returns nothing unexpected: check `path` output — the default log follows the working directory, so a different CWD means a different file.
- Any other traceback: report it verbatim to the user; do not retry blindly.

## Core instructions (harness-neutral)

1. Verify Python 3 first (`python3 --version`); if absent, stop and tell the user how to install it.
2. Set `LOCALMIND_LOG_PATH` per the configuration table or accept the default; confirm with `python3 scripts/localmind_log.py path`.
3. To append a record, run `log` with role and message text (see "Log commands").
4. To retrieve context, run `query` and return matching rows on request.
5. Never commit the log file; keep it ignored in any repository you operate within.

## Installation & harness notes

OpenCode conventionally installs user-level skills at `~/.config/opencode/skills/<skill-name>/SKILL.md`; verify against your installed harness version. The Claude Code path below follows the commonly cited convention — confirm it at execution time. On Windows use `Copy-Item -Recurse` / `mklink /D` in place of `cp -r` / `ln -s`.

- **OpenCode (user-level):** copy or symlink this directory to `~/.config/opencode/skills/localmind-cli/`: `cp -r . ~/.config/opencode/skills/localmind-cli/` or `ln -s "$(pwd)" ~/.config/opencode/skills/localmind-cli`.
- **Claude Code (user-level):** copy or symlink to `~/.claude/skills/localmind-cli/`: `mkdir -p ~/.claude/skills && cp -r . ~/.claude/skills/localmind-cli` or `ln -s "$(pwd)" ~/.claude/skills/localmind-cli`.
- **Project-level:** where a harness supports per-project skill directories, place this directory (or a symlink) there; the name varies by harness.
- **Generic — path-based usage:** point any agent at this directory by path (e.g. `~/.agents/skills/`) and run the commands under "Log commands".
