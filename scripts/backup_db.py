"""
backup_db.py — ORCHID database backup utility

Creates a timestamped copy of orchid.db in a backups/ folder next to the
database file, then deletes the oldest copies so only KEEP_COPIES remain.

Usage (run from any directory):
    python scripts/backup_db.py
    python scripts/backup_db.py --monthly

Safe to run while the server and logger are running — SQLite's backup API
does a consistent online copy without locking out other writers.
"""

import os
import re
import sqlite3
import sys
import tempfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

# ── Configuration ─────────────────────────────────────────────────────────────

# Root of the ORCHID project (one level above this script's directory)
ROOT_DIR = Path(__file__).resolve().parent.parent

def _load_local_environment():
    """Load project .env values without overriding the process environment."""
    env_file = ROOT_DIR / ".env"
    if not env_file.is_file():
        return
    with env_file.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            entry = line.strip()
            if not entry or entry.startswith("#") or "=" not in entry:
                continue
            name, value = entry.split("=", 1)
            name, value = name.strip(), value.strip()
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
                raise ValueError(f"Invalid .env variable name on line {line_number}.")
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            os.environ.setdefault(name, value)


_load_local_environment()


def _configured_path(name, default):
    configured = os.environ.get(name)
    path = Path(configured) if configured else Path(default)
    return path if path.is_absolute() else ROOT_DIR / path


# Source database — respects the same env override as serve.py
DB_FILE = _configured_path("ORCHID_DB_FILE", ROOT_DIR / "DB" / "orchid.db")

# Where rolling recovery backups are stored
BACKUP_DIR = _configured_path("ORCHID_BACKUP_DIR", ROOT_DIR / "DB" / "backups")

# Monthly snapshots are kept separately from the rolling recovery backups.
MONTHLY_BACKUP_DIR = _configured_path(
    "ORCHID_MONTHLY_BACKUP_DIR", ROOT_DIR / "DB" / "monthly_backups"
)

# How many backup copies to keep (oldest are deleted first)
KEEP_COPIES = int(os.environ.get("ORCHID_BACKUP_KEEP", "12"))

# ── Helpers ───────────────────────────────────────────────────────────────────

def _timestamp():
    """UTC timestamp safe for use in a filename."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")


def _existing_backups(backup_dir=BACKUP_DIR):
    """Return backup files sorted oldest-first."""
    backup_dir = Path(backup_dir)
    if not backup_dir.exists():
        return []
    files = sorted(backup_dir.glob("orchid_backup_*.db"))
    return files


def _prune(keep, backup_dir=BACKUP_DIR):
    """Delete the oldest backups, keeping at most `keep` copies."""
    existing = _existing_backups(backup_dir)
    to_delete = existing[: max(0, len(existing) - keep)]
    for path in to_delete:
        try:
            path.unlink()
            print(f"  Removed old backup: {path.name}")
        except OSError as err:
            print(f"  Warning: could not remove {path.name}: {err}", file=sys.stderr)


def _copy_database(source_file, dest):
    """Write a consistent database copy and replace the destination atomically."""
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{dest.name}.", suffix=".tmp", dir=dest.parent
    )
    os.close(descriptor)
    temporary_path = Path(temporary_name)
    try:
        with closing(sqlite3.connect(str(source_file), timeout=30)) as source:
            with closing(sqlite3.connect(str(temporary_path))) as destination:
                source.backup(destination)
        os.replace(temporary_path, dest)
    except (OSError, sqlite3.Error):
        try:
            temporary_path.unlink()
        except FileNotFoundError:
            pass
        raise


def create_backup(source_file=DB_FILE, backup_dir=BACKUP_DIR, keep_copies=KEEP_COPIES):
    source_file = Path(source_file)
    backup_dir = Path(backup_dir)
    if not source_file.exists():
        raise FileNotFoundError(f"Database not found: {source_file}")

    backup_dir.mkdir(parents=True, exist_ok=True)
    dest = backup_dir / f"orchid_backup_{_timestamp()}.db"
    _copy_database(source_file, dest)
    _prune(keep_copies, backup_dir)
    return dest


def create_monthly_backup(source_file=DB_FILE, backup_dir=MONTHLY_BACKUP_DIR, now=None):
    """Create or refresh this month's archive without pruning older months."""
    source_file = Path(source_file)
    backup_dir = Path(backup_dir)
    if not source_file.exists():
        raise FileNotFoundError(f"Database not found: {source_file}")

    backup_dir.mkdir(parents=True, exist_ok=True)
    month = (now or datetime.now().astimezone()).strftime("%Y-%m")
    dest = backup_dir / f"orchid_monthly_backup_{month}.db"
    _copy_database(source_file, dest)
    return dest


# ── Main ──────────────────────────────────────────────────────────────────────

def backup(monthly=False):
    if not DB_FILE.exists():
        print(f"Nothing to back up — database not found at: {DB_FILE}", file=sys.stderr)
        # Exit 0 so the startup scripts don't abort on a fresh install
        return

    try:
        dest = create_monthly_backup() if monthly else create_backup()
    except sqlite3.Error as err:
        print(f"Backup failed: {err}", file=sys.stderr)
        sys.exit(1)
    except OSError as err:
        print(f"Backup failed: {err}", file=sys.stderr)
        sys.exit(1)

    size_kb = dest.stat().st_size // 1024
    print(f"  Backup saved: {dest.name} ({size_kb} KB)")

    if monthly:
        print(f"  Monthly archive: {MONTHLY_BACKUP_DIR}")
        print("  Older monthly archives are not automatically deleted.")
    else:
        remaining = _existing_backups(BACKUP_DIR)
        print(f"  Backups kept: {len(remaining)} / {KEEP_COPIES}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Create an ORCHID database backup.")
    parser.add_argument(
        "--monthly",
        action="store_true",
        help="Create this month's archive without pruning older monthly archives.",
    )
    args = parser.parse_args()

    print("ORCHID — database backup")
    print(f"  Source:  {DB_FILE}")
    print(f"  Dest:    {MONTHLY_BACKUP_DIR if args.monthly else BACKUP_DIR}")
    backup(monthly=args.monthly)
    print("Done.")
