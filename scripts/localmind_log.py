"""LocalMind conversation-log storage for the localmind-cli Agent Skill.

Append-only CSV conversation log with a configurable destination:

- Environment variable ``LOCALMIND_LOG_PATH`` (absolute or relative path to the
  CSV file) selects the destination; ``~`` is expanded and the path resolved.
- When unset, the default is ``.localmind/LocalMind.csv`` relative to the current
  working directory (temporary by design; keep it gitignored).
- Parent directories are created automatically before the first write.

Portable by design: pathlib for all path handling, no hardcoded separators, no
OS assumptions, standard library only (no third-party dependencies).

Usage:
    python3 localmind_log.py log <role> "<message>" [--session ID]
    python3 localmind_log.py query "<keywords>" [--limit N]
    python3 localmind_log.py path

CSV columns: timestamp, session_id, role, message — one row per message.
"""

import argparse
import csv
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

COLUMNS = ["timestamp", "session_id", "role", "message"]


def log_path() -> Path:
    """Resolve the CSV destination from LOCALMIND_LOG_PATH or the default."""
    configured = os.environ.get("LOCALMIND_LOG_PATH")
    if configured is not None and configured.strip():
        return Path(configured).expanduser().resolve()
    # Default: .localmind/LocalMind.csv relative to CWD (temporary by design).
    return Path.cwd() / ".localmind" / "LocalMind.csv"


def _write_error_exit(path: Path, exc: OSError) -> None:
    """Print a single-line write error to stderr and exit with code 1."""
    print(
        f"Error: cannot write to {path}: {exc}. "
        "Check LOCALMIND_LOG_PATH or choose another storage option.",
        file=sys.stderr,
    )
    raise SystemExit(1)


def ensure_log_file(path: Path) -> None:
    """Create parent directories and write the header row if the file is new."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)

        needs_header = not path.exists() or path.stat().st_size == 0
        if needs_header:
            with open(path, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(COLUMNS)
    except OSError as e:
        _write_error_exit(path, e)


def append_message(session_id: str, role: str, message: str) -> Path:
    """Append one conversation record to the CSV log."""
    path = log_path()
    ensure_log_file(path)

    timestamp = datetime.now(timezone.utc).isoformat()
    try:
        with open(path, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, session_id, role, message])
    except OSError as e:
        _write_error_exit(path, e)
    return path


def read_entries():
    """Read all well-formed rows from the CSV log."""
    path = log_path()
    ensure_log_file(path)

    entries = []
    try:
        with open(path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not all(k in row and row[k] is not None for k in COLUMNS):
                    continue
                entries.append(row)
    except OSError as e:
        print(f"Warning: Error reading CSV log: {e}", file=sys.stderr)

    return entries


def tokenize_text(text: str):
    """Lowercase word tokens used for keyword relevance matching."""
    return re.findall(r"[a-z0-9]+", text.lower())


STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "can", "shall", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "as", "into", "through", "during",
    "before", "after", "above", "below", "between", "under", "again",
    "further", "then", "once", "here", "there", "when", "where", "why",
    "how", "all", "each", "few", "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "just", "because", "but", "and", "or", "if", "while", "about", "up",
    "down", "out", "off", "over", "under", "i", "me", "my", "we", "our",
    "you", "your", "he", "him", "his", "she", "her", "it", "its", "they",
    "them", "their",
}


def retrieve_relevant_context(query: str, max_entries: int = 10):
    """Return log rows whose message shares non-stopword tokens with the query."""
    entries = read_entries()
    if not entries:
        return []

    query_tokens = set(tokenize_text(query)) - STOP_WORDS
    scored = []
    for entry in entries:
        entry_tokens = set(tokenize_text(entry["message"])) - STOP_WORDS
        score = len(query_tokens & entry_tokens)
        if score > 0:
            scored.append((score, entry))

    # Relevance descending; ties broken by timestamp (oldest first, as logged).
    scored.sort(key=lambda pair: (-pair[0], pair[1]["timestamp"]))
    return [entry for _, entry in scored[:max_entries]]


def cmd_log(args) -> int:
    path = append_message(args.session, args.role, args.message)
    print(f"Logged to {path}")
    return 0


def cmd_query(args) -> int:
    entries = retrieve_relevant_context(args.keyword, max_entries=args.limit)
    if not entries:
        print("No matching log entries.")
        return 0
    for entry in entries:
        print(
            f"[{entry['timestamp']}] {entry['session_id']} "
            f"{entry['role']}: {entry['message']}"
        )
    return 0


def cmd_path(_args) -> int:
    # Print the resolved absolute path actually in use (confirmation step).
    print(log_path())
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="localmind_log",
        description="Append-only CSV conversation log with configurable storage.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_log = subparsers.add_parser("log", help="append one message to the log")
    p_log.add_argument("role", choices=["user", "assistant"], help="message role")
    p_log.add_argument("message", help="message text")
    p_log.add_argument(
        "--session",
        default=os.environ.get("LOCALMIND_SESSION_ID", "default"),
        help="session identifier (default: $LOCALMIND_SESSION_ID or 'default')",
    )
    p_log.set_defaults(func=cmd_log)

    p_query = subparsers.add_parser("query", help="keyword search of the log")
    p_query.add_argument("keyword", help="search text")
    p_query.add_argument("--limit", type=int, default=10, help="max rows to return")
    p_query.set_defaults(func=cmd_query)

    p_path = subparsers.add_parser("path", help="print the resolved log path")
    p_path.set_defaults(func=cmd_path)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())