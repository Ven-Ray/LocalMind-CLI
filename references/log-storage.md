# Log storage reference

Overview, options table, and commands live in `SKILL.md`; this page covers on-demand detail only.
For the secrets warning and log-clearing procedure, see SKILL.md's "Privacy & clearing" section.

## Environment variable

`LOCALMIND_LOG_PATH` — absolute or relative path to the CSV log; `~` is expanded via `expanduser()` and resolved to an absolute location. Unset **or blank** → default `.localmind/LocalMind.csv` relative to the CWD (temporary by design). Parent directories are created automatically before the first write.

## Storage option details

Resolved destinations per option:

- **A. Per-project temporary:** `<working-project>/.localmind/LocalMind.csv` — gitignore it; erased when the project is deleted.
- **B. User-global persistent:** Linux `~/.local/share/localmind-cli/LocalMind.csv`; macOS `~/Library/Application Support/localmind-cli/LocalMind.csv`; Windows `%LOCALAPPDATA%\localmind-cli\LocalMind.csv`.
- **C. Skill-repo-local:** `<skill-install-dir>/.localmind/LocalMind.csv` — travels with the clone; removed if the install dir is deleted.
- **D. Custom path:** any location set in `LOCALMIND_LOG_PATH`.

## CSV format & query semantics

Columns: `timestamp, session_id, role, message`; one row per message, append-only; header written on first use; timestamps are UTC ISO-8601 (`datetime.now(timezone.utc).isoformat()`).

`query "<keywords>" [--limit N]`: input is lowercased and tokenized; stop words (see `STOP_WORDS` in the script) are dropped from both query and log rows; each row scores by count of matching tokens; results sort by score descending, then timestamp ascending; at most `--limit` rows return (default 10).

The `log` session defaults to `$LOCALMIND_SESSION_ID` or `default`.
