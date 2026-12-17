# LocalMind — Agent Skills package

LocalMind is a portable [Agent Skills](https://agentskills.io/specification) package that gives any AI coding agent a persistent, configurable conversation-memory log stored as CSV on your own machine. Everything runs locally: no network service and no third-party Python dependencies for the core logging script.

## What it does

- Appends every recorded message (user or assistant) to an append-only CSV log with columns `timestamp, session_id, role, message`.
- Retrieves historical context across sessions via keyword search of that log.
- Lets you choose exactly where the log lives — per-project temporary, user-global persistent, skill-repo-local, or any custom path (table below).

## When to use it

- You want your coding agent to remember, recall, or review past conversations.
- You want cross-session context for ongoing work across projects.
- You want conversation logs in a specific location you control, with clear privacy trade-offs.

## Requirements

- Python 3 on PATH (`python3`) — the bundled log script `scripts/localmind_log.py` uses only the standard library.
- Any AI coding harness that supports the Agent Skills format — or none at all: the skill is plain markdown plus an optional script, so any agent can be pointed at this directory by path.

## Log storage options

The destination is controlled by one environment variable, `LOCALMIND_LOG_PATH` (absolute or relative path to the CSV file; `~` is expanded). When unset, the default is `.localmind/LocalMind.csv` relative to the current working directory; parent directories are created automatically. Because the default follows the working directory, set `LOCALMIND_LOG_PATH` to an absolute path for any history you want searchable across sessions and projects; otherwise each directory starts a fresh log.

| Option | Destination |
|---|---|
| A. Per-project temporary | `<working-project>/.localmind/LocalMind.csv` (gitignore it) |
| B. User-global persistent | Linux `~/.local/share/localmind-cli/`, macOS `~/Library/Application Support/localmind-cli/`, Windows `%LOCALAPPDATA%\localmind-cli\` |
| C. Skill-repo-local | `<skill-install-dir>/.localmind/LocalMind.csv` |
| D. Custom path | Any path set in `LOCALMIND_LOG_PATH` |

The log contains full conversation text — see Privacy & clearing in `SKILL.md`. Resolved-path examples and query semantics are in `references/log-storage.md`.

## Installation & harness notes

Install into a directory named `localmind-cli` (the commands below do this): the Agent Skills spec requires the frontmatter `name` to match the skill's installed parent-directory name; the source checkout may keep any folder name.

OpenCode conventionally installs user-level skills at `~/.config/opencode/skills/<skill-name>/SKILL.md`; verify against your installed harness version. The Claude Code path below follows the commonly cited convention — confirm it at execution time. On Windows use `Copy-Item -Recurse` / `mklink /D` in place of `cp -r` / `ln -s`.

### OpenCode (user-level)

```bash
# copy
cp -r . ~/.config/opencode/skills/localmind-cli/
# — or — symlink (stays in sync with the repo)
ln -s "$(pwd)" ~/.config/opencode/skills/localmind-cli
```

### Claude Code (user-level)

```bash
mkdir -p ~/.claude/skills
cp -r . ~/.claude/skills/localmind-cli/
# — or — symlink
ln -s "$(pwd)" ~/.claude/skills/localmind-cli
```

### Project-level skill directories

Where a harness supports per-project skills, place this directory in the project's skill location (the exact directory name varies by harness; e.g. an `skills/` tree kept inside the repo) for project-scoped use only. Symlinking works here too:

```bash
ln -s /path/to/LocalMind-CLI <project>/skills/localmind-cli
```

### Generic — any directory, path-based usage

The skill is plain markdown plus an optional Python script with no harness-specific dependencies in its core instructions. Any agent can be pointed at this directory by path: hand it `SKILL.md` and follow the commands listed there (`python3 scripts/localmind_log.py log|query|path`). This works on setups that have no skills-directory convention at all — for example a generic agent-skills folder such as `~/.agents/skills/`.

## Usage

Run these from the skill's install directory, or invoke the script by absolute path (`python3 <skill-dir>/scripts/localmind_log.py …`). All examples below use `python3`. Set `LOCALMIND_LOG_PATH` first if you chose option B, C, or D:

- Append a message: `python3 scripts/localmind_log.py log <user|assistant> "<message text>" [--session ID]`
- Keyword search of history: `python3 scripts/localmind_log.py query "<keywords>" [--limit N]`
- Confirm the resolved destination: `python3 scripts/localmind_log.py path`

Detailed log-storage behavior is documented in `references/log-storage.md`.

## Uninstall

Remove the install symlink(s) you created (`rm ~/.config/opencode/skills/localmind-cli`, `rm ~/.agents/skills/localmind-cli`), and delete the log file if you want the history erased (see Privacy in `SKILL.md`).

## License

MIT — see `LICENSE`.
