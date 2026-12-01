"""
backup_db.py — ORCHID database backup utility

Creates a timestamped copy of orchid.db in a backups/ folder next to the
database file, then deletes the oldest copies so only KEEP_COPIES remain.

Usage (run from any directory):
    python scripts/backup_db.py

Safe to run while the server and logger are running — SQLite's backup API
does a consistent online copy without locking out other writers.
"""

import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

# ── Configuration ─────────────────────────────────────────────────────────────

# Root of the ORCHID project (one level above this script's directory)
ROOT_DIR = Path(__file__).resolve().parent.parent

# Source database — respects the same env override as serve.py
DB_FILE = Path(os.environ.get("ORCHID_DB_FILE", ROOT_DIR / "DB" / "orchid.db"))

# Where backups are stored
BACKUP_DIR = Path(os.environ.get("ORCHID_BACKUP_DIR", ROOT_DIR / "DB" / "backups"))

# How many backup copies to keep (oldest are deleted first)
KEEP_COPIES = int(os.environ.get("ORCHID_BACKUP_KEEP", "7"))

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


def create_backup(source_file=DB_FILE, backup_dir=BACKUP_DIR, keep_copies=KEEP_COPIES):
    source_file = Path(source_file)
    backup_dir = Path(backup_dir)
    if not source_file.exists():
        raise FileNotFoundError(f"Database not found: {source_file}")

    backup_dir.mkdir(parents=True, exist_ok=True)
    dest = backup_dir / f"orchid_backup_{_timestamp()}.db"
    try:
        with closing(sqlite3.connect(str(source_file), timeout=30)) as src:
            with closing(sqlite3.connect(str(dest))) as dst:
                src.backup(dst)
    except (OSError, sqlite3.Error):
        if dest.exists():
            try:
                dest.unlink()
            except FileNotFoundError:
                pass
        raise

    _prune(keep_copies, backup_dir)
    return dest


# ── Main ──────────────────────────────────────────────────────────────────────

def backup():
    if not DB_FILE.exists():
        print(f"Nothing to back up — database not found at: {DB_FILE}", file=sys.stderr)
        # Exit 0 so the startup scripts don't abort on a fresh install
        return

    try:
        dest = create_backup()
    except sqlite3.Error as err:
        print(f"Backup failed: {err}", file=sys.stderr)
        sys.exit(1)
    except OSError as err:
        print(f"Backup failed: {err}", file=sys.stderr)
        sys.exit(1)

    size_kb = dest.stat().st_size // 1024
    print(f"  Backup saved: {dest.name} ({size_kb} KB)")

    remaining = _existing_backups(BACKUP_DIR)
    print(f"  Backups kept: {len(remaining)} / {KEEP_COPIES}")


if __name__ == "__main__":
    print("ORCHID — database backup")
    print(f"  Source:  {DB_FILE}")
    print(f"  Dest:    {BACKUP_DIR}")
    backup()
    print("Done.")
