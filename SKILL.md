---
name: localmind-cli
description: >-
  LocalMind is a portable Agent Skills package that gives any AI coding agent a
  persistent, configurable conversation-memory log. Use it when you want to record
  assistant conversations to an append-only CSV file with a user-chosen storage
  location (per-project temporary and gitignored, user-global XDG/AppData/
  LOCALAPPDATA, skill-repo-local, or a custom path via the LOCALMIND_LOG_PATH
  environment variable), retrieve historical context across sessions by keyword,
  and generate follow-up questions. Keywords: localmind, memory log, conversation
  history, CSV log, persistent memory, cross-session context, offline-first,
  portable skill, agent skills package.
license: MIT (see bundled LICENSE file)
metadata:
  author: Ven-Ray
  version: "0.1.0"
---

# LocalMind — Agent Skills package

LocalMind gives an AI coding agent a durable conversation-memory log stored as CSV
on the user's own machine. Everything is local; no network service is required.

## When to use this skill

- The user asks you to remember, recall, or review past conversations.
- The user wants cross-session context for ongoing work.
- The user asks where conversation logs are stored and wants a specific location.

## Prerequisites

- Python 3 available on PATH (for the bundled log script).
- No third-party dependencies: `scripts/localmind_log.py` uses only the standard
  library (`pathlib`, `csv`, `argparse`). See `references/log-storage.md` for
  storage options and exact commands.

## Configuration: choosing log storage

The log destination is controlled by one environment variable,
`LOCALMIND_LOG_PATH` (absolute or relative path to the CSV file). When it is
unset, the default is `.localmind/LocalMind.csv` relative to the current working
directory (temporary; keep it gitignored). Parent directories are created
automatically before the first write.

Present these options to the user at install/configure time:

| Option | Where logs are written | Trade-off |
|---|---|---|
| A. Per-project temporary | `<working-project>/.localmind/LocalMind.csv` (gitignore it) | Tied to one project; disappears with it; no cross-project leakage |
| B. User-global persistent | Linux `~/.local/share/localmind-cli/`, macOS `~/Library/Application Support/localmind-cli/`, Windows `%LOCALAPPDATA%\localmind-cli\` | Persists across projects, sessions, reinstalls |
| C. Skill-repo-local | `<skill-install-dir>/.localmind/LocalMind.csv` | Travels with the repo clone; removed if install dir is deleted |
| D. Custom path | Any path set in `LOCALMIND_LOG_PATH` | Maximum flexibility; user-managed |

Explain the privacy implication: the log contains full conversation text (user and
assistant messages). Temporary storage means less persistence on disk; global
storage means a long-lived record. Record the chosen value in the `.env` file at
the install location, then confirm by printing the resolved absolute path actually
in use (`python scripts/localmind_log.py path`). For option A, also add
`.localmind/` and `LocalMind.csv` to the working project's `.gitignore`.

The log is append-only; columns are `timestamp, session_id, role, message` — one
row per message. The header row is written automatically on first use.

## Log commands

All commands run with Python 3 from any directory; no third-party dependencies.
Set `LOCALMIND_LOG_PATH` first if you chose option B, C, or D:

- Append a message: `python scripts/localmind_log.py log <user|assistant> "<message text>" [--session ID]`
- Keyword search of history: `python scripts/localmind_log.py query "<keywords>" [--limit N]`
- Confirm the resolved destination: `python scripts/localmind_log.py path`

## Core instructions (harness-neutral)

1. Read this file top to bottom before first use.
2. Determine the log destination per the configuration table above; set
   `LOCALMIND_LOG_PATH` accordingly or accept the default, then confirm with
   `python scripts/localmind_log.py path`.
3. To append a conversation record, run `python scripts/localmind_log.py log`
   with the role and message text (see "Log commands" above).
4. To retrieve historical context, run `python scripts/localmind_log.py query`
   and return matching rows to the user on request.
5. Never commit the log file; keep it ignored in any repository you operate within.

## Installation & harness notes

This section is the only harness-aware part of this file; everything above it is
harness-neutral. Installation is manual by design — there are no installer scripts.
All targets below are first-class; pick whichever matches your setup.

- **OpenCode (user-level):** convention verified on the reference machine:
  `~/.config/opencode/skills/<skill-name>/SKILL.md` (one directory per skill).
  Copy or symlink this directory to `~/.config/opencode/skills/localmind-cli/`:
  `cp -r . ~/.config/opencode/skills/localmind-cli/` or
  `ln -s "$(pwd)" ~/.config/opencode/skills/localmind-cli`.
- **Claude Code (user-level):** no `~/.claude` directory existed on the reference
  machine, so this path is documented per the commonly cited convention and should
  be confirmed against your installed version at execution time. Copy or symlink to
  `~/.claude/skills/localmind-cli/`: `mkdir -p ~/.claude/skills &&
  cp -r . ~/.claude/skills/localmind-cli` or
  `ln -s "$(pwd)" ~/.claude/skills/localmind-cli`.
- **Project-level:** where a harness supports per-project skill directories, place
  this directory (or a symlink to it) in the project's skill location for
  project-scoped use; the exact directory name varies by harness.
- **Generic — any directory, path-based usage:** the core instructions above are
  self-contained and contain no harness-specific tool names. Any agent can be
  pointed at this directory by path (e.g. a generic agent-skills folder such as
  `~/.agents/skills/`); hand it this file and run the commands listed under
  "Log commands".

Detailed log-storage behavior is documented in `references/log-storage.md`.