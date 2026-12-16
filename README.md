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

- Python 3 on PATH (for the bundled log script `scripts/localmind_log.py`, standard library only).
- Any AI coding harness that supports the Agent Skills format — or none at all: the skill is plain markdown plus an optional script, so any agent can be pointed at this directory by path.

## Log storage options

The destination is controlled by one environment variable, `LOCALMIND_LOG_PATH` (absolute or relative path to the CSV file; `~` is expanded). When unset, the default is `.localmind/LocalMind.csv` relative to the current working directory. Parent directories are created automatically before the first write. Choose at install/configure time:

| Option | Where logs are written | Persistence / privacy trade-off |
|---|---|---|
| A. Per-project temporary (inside the repository the skill is working in) | `<working-project>/.localmind/LocalMind.csv` — **gitignored by default** (`.localmind/` and `LocalMind.csv` added to the project's `.gitignore`; no version history, no tracking) | Tied to that project; disappears with it; no cross-project leakage. Best for scratch/experimental work. The filename `LocalMind.csv` is temporary by design — not tracked, erased when the project is deleted. |
| B. User-global persistent | Linux: `~/.local/share/localmind-cli/LocalMind.csv` (XDG); macOS: `~/Library/Application Support/localmind-cli/`; Windows: `%LOCALAPPDATA%\localmind-cli\` | Memory persists across projects, sessions, and reinstalls. One shared history everywhere. |
| C. Skill-repo-local | `<skill-install-dir>/.localmind/LocalMind.csv` | Travels with the repo clone; shared by all sessions using that install; removed if the install dir is deleted. |
| D. Custom path | Any user-specified location via `LOCALMIND_LOG_PATH` | User-managed; maximum flexibility. |

Privacy note: the log contains full conversation text (user and assistant messages). Temporary storage means less persistence on disk; global storage means a long-lived record. Record your chosen value in the `.env` file at the install location, then confirm with `python scripts/localmind_log.py path`, which prints the resolved absolute path actually in use. For option A, also add `.localmind/` and `LocalMind.csv` to the working project's `.gitignore` (or a global gitignore rule).

## Installation & harness notes

Installation is manual by design — there are no installer scripts. All targets below are first-class; pick whichever matches your setup.

### OpenCode (user-level)

Convention verified on this machine: `~/.config/opencode/skills/<skill-name>/SKILL.md` (one directory per skill). Copy or symlink:

```bash
# copy
cp -r . ~/.config/opencode/skills/localmind-cli/
# — or — symlink (stays in sync with the repo)
ln -s "$(pwd)" ~/.config/opencode/skills/localmind-cli
```

### Claude Code (user-level)

No `~/.claude` directory exists on this machine, so this path could not be verified locally. It is documented per the commonly cited convention and should be confirmed at execution time against your installed version:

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

The skill is plain markdown plus an optional Python script with no harness-specific dependencies in its core instructions. Any agent can be pointed at this directory by path: hand it `SKILL.md` and follow the commands listed there (`python scripts/localmind_log.py log|query|path`). This works on setups that have no skills-directory convention at all — for example a generic agent-skills folder such as `~/.agents/skills/`.

## Usage

All commands run with Python 3 from any directory. Set `LOCALMIND_LOG_PATH` first if you chose option B, C, or D:

- Append a message: `python scripts/localmind_log.py log <user|assistant> "<message text>" [--session ID]`
- Keyword search of history: `python scripts/localmind_log.py query "<keywords>" [--limit N]`
- Confirm the resolved destination: `python scripts/localmind_log.py path`

Detailed log-storage behavior is documented in `references/log-storage.md`.

## Rollback contract

The pre-skill-conversion state of this repository is recoverable from git history at any time. The rollback anchor is the tag `pre-skill-conversion` (at commit `931caef`, with a matching local branch `backup/pre-skill-conversion`). Recovery commands, as you would type them:

**Full revert to the tagged snapshot:**

```bash
# inspect the tagged state without changing your branch
git checkout pre-skill-conversion

# or move main back onto it (discards later commits from main's tip)
git reset --hard pre-skill-conversion
```

**Undo a single commit while keeping history append-only:**

```bash
git revert <sha>
```

**Uninstall the skill from your harnesses** — remove the symlink(s) created during manual installation:

```bash
rm ~/.config/opencode/skills/localmind-cli   # OpenCode install (if present)
rm ~/.agents/skills/localmind-cli            # generic agent-skills install (if present)
```

## License

MIT — see `LICENSE`.