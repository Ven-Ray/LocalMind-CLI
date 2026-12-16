# Log storage reference

This document details how LocalMind stores conversation logs.

## Environment variable

- `LOCALMIND_LOG_PATH` — absolute or relative path to the CSV log file; `~` is
  expanded and the path resolved to an absolute location.
  - Unset default: `.localmind/LocalMind.csv` relative to the current working
    directory (temporary by design).
  - Parent directories are created automatically before the first write.

## Storage options (presented at install/configure time)

| Option | Destination | Persistence / privacy trade-off |
|---|---|---|
| A. Per-project temporary | `<working-project>/.localmind/LocalMind.csv`, gitignored by default | Tied to that project; disappears with it; no cross-project leakage. Best for scratch/experimental work. The filename `LocalMind.csv` is temporary by design — not tracked, erased when the project is deleted. |
| B. User-global persistent | Linux: `~/.local/share/localmind-cli/LocalMind.csv` (XDG); macOS: `~/Library/Application Support/localmind-cli/`; Windows: `%LOCALAPPDATA%\localmind-cli\` | Memory persists across projects, sessions, and reinstalls; one shared history everywhere. |
| C. Skill-repo-local | `<skill-install-dir>/.localmind/LocalMind.csv` | Travels with the repo clone; shared by all sessions using that install; removed if the install dir is deleted. |
| D. Custom path | Any user-specified location via `LOCALMIND_LOG_PATH` | User-managed; maximum flexibility. |

## Privacy note

The log contains full conversation text (user and assistant messages). Temporary
storage means less persistence on disk; global storage means a long-lived record.
Present this trade-off to the user whenever the destination is chosen or changed.

## Recording the choice

1. Write the selected `LOCALMIND_LOG_PATH` into the `.env` file at the install location.
2. Confirm by printing the resolved absolute path the skill will actually use:
   `python scripts/localmind_log.py path`.
3. For option A, add `.localmind/` and `LocalMind.csv` to the working project's
   `.gitignore` (or ensure they are ignored via a global gitignore rule).

## CSV format

Columns: `timestamp, session_id, role, message` — one row per message,
append-only. The header row is written automatically when the file is first
created; subsequent writes only append. Timestamps are UTC ISO-8601.

## Script commands

The bundled script `scripts/localmind_log.py` (Python 3 standard library only)
implements all of the above:

- `python scripts/localmind_log.py log <user|assistant> "<message>" [--session ID]`
  — appends one row; session defaults to `$LOCALMIND_SESSION_ID` or `default`.
- `python scripts/localmind_log.py query "<keywords>" [--limit N]` — keyword
  relevance search across all logged messages (stop words ignored).
- `python scripts/localmind_log.py path` — prints the resolved absolute log path.