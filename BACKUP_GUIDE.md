# ORCHID — Database Backup Guide

This guide is written for whoever operates the ORCHID workstation.
No technical background is needed to follow it.

---

## What gets backed up

ORCHID stores everything — all sensor readings, sensor placements, and the
administrator account — in a single file:

```
DB/orchid.db
```

The backup system can copy this file every time ORCHID starts and can also
create a separate scheduled monthly archive. Startup/recovery copies are saved
here:

```
DB/backups/orchid_backup_YYYY-MM-DDTHH-MM-SSZ.db
```

The twelve most recent startup/recovery copies are kept by default. Older ones
are deleted automatically. Monthly archives are saved separately in
`DB/monthly_backups/` and are not automatically deleted while the retention
period is being decided.

---

## Automatic backups (nothing to do)

Every time you double-click `start-dashboard.bat` (Windows) or run
`start-dashboard.sh` (Linux), ORCHID backs up the database before it starts.
You will see a line like this in the startup window:

```
Running database backup...
  Backup saved: orchid_backup_2026-11-18T10-30-00Z.db (1024 KB)
  Backups kept: 4 / 12
Done.
```

That means it worked. You do not need to do anything else.

## Monthly scheduled backup

Running the Windows or Linux auto-start installer also registers a monthly
database archive:

- **Day:** The 1st of every month
- **Time:** 02:00 local time
- **Storage:** `DB/monthly_backups/` unless `ORCHID_MONTHLY_BACKUP_DIR` is configured
- **Filename:** One file per month, such as `orchid_monthly_backup_2026-12.db`
- **Retention:** Older monthly archives are not automatically deleted

The monthly archive is a full database snapshot, not a monthly summary report.
It is kept separate so normal startup backups cannot remove it during their
12-copy cleanup.

**Linux:** The systemd timer runs missed schedules after the computer or user
session becomes available again.

**Windows:** Open Task Scheduler and check the task named
**"ORCHID Monthly Backup"**. The task requires the user to be able to run
scheduled tasks and should be left enabled. If the computer is off at 02:00,
the missed archive is not automatically created; run
`python-runtime\python.exe scripts\backup_db.py --monthly` after it is available.

To create a monthly archive manually, run `python3 scripts/backup_db.py --monthly`
on Linux, or the command above on Windows.

If a line says **"Warning: backup did not complete"**, the system still starts
normally, but the backup failed. Check the section below on what to do.

---

## Manual backup (run any time)

You can make an extra backup at any time — for example, before making major
changes or before handing the system over to someone else.

**Windows:**
1. Open Command Prompt inside the ORCHID folder
2. Run: `python-runtime\python.exe scripts\backup_db.py`

**Linux:**
1. Open a terminal inside the ORCHID folder
2. Run: `python3 scripts/backup_db.py`

A new timestamped copy will appear in `DB/backups/`.

---

## Copying backups to a USB drive (strongly recommended)

The automatic backups are stored on the **same computer** as the original.
If the PC dies or the drive fails, both the original and backups are lost.

**Once a week** (or after any important event), copy the entire `DB/backups/`
folder to a USB drive or a second computer:

1. Plug in the USB drive
2. Open the ORCHID folder → open `DB` → open `backups`
3. Select all files → Copy → Paste into a folder on the USB drive

Label the USB drive clearly: **"ORCHID DB Backups"**.

---

## Moving ORCHID data to another computer

ORCHID stays offline and keeps its database on the computer running it. To
move the current data to a different computer:

1. On the old computer, open **System Settings → Transfer data** and download
   a backup.
2. Copy the downloaded file to a USB drive or other storage you can access
   from the new computer.
3. On the new computer, open ORCHID and sign in. If this is a fresh setup,
   create an administrator password first.
4. Open **System Settings → Transfer data**, choose the backup file, and
   confirm the import.
5. ORCHID creates a safety backup before replacing the database. After the
   import, sign in again using the password from the transferred backup.

The database carries the administrator account, password hash, readings,
placements, and audit history. The password itself is not copied in
readable form; use the same password to sign in on the new computer.
Sessions do not transfer, so signing in again is expected.
Keep the backup file private because it contains operational records.

This is a one-time copy, not synchronization. Changes made afterward on one
computer will not appear on the other. Before transferring back, make a
fresh backup and choose which copy has the latest data; importing replaces
the destination computer's account and data. If `.env` uses a custom
`ORCHID_DB_FILE`, make sure the new computer points to the intended database.

---

## Restoring from a backup

If `orchid.db` is lost or corrupted, you can restore from the most recent
backup copy.

1. Stop ORCHID if it is running (close the terminal window)
2. Go to `DB/backups/`
3. Find the most recent file — it has the latest date in the filename
4. Copy that file into the `DB/` folder
5. Rename it to `orchid.db`
6. Start ORCHID normally

> If `DB/orchid.db` already exists but is corrupted, rename it first
> (e.g. `orchid.db.broken`) before copying the backup in, so you have
> a record of what was there.

---

## Changing how many copies are kept

The default is **12 copies** (enough for one year of monthly schedules,
while also retaining startup and manual copies until the 12-copy limit).

To keep more or fewer copies, open `.env` in a text editor and add:

```
ORCHID_BACKUP_KEEP=14
```

Replace `14` with however many copies you want. Changes take effect the next
time ORCHID starts.

---

## Storing backups in a different location

By default backups go into `DB/backups/` inside the ORCHID folder.
To point them somewhere else (e.g. directly onto a mapped network drive or
a second hard drive), open `.env` and add:

```
ORCHID_BACKUP_DIR=D:\ORCHID-Backups
```

Use the full path to the folder. It will be created automatically if it does
not exist. Changes take effect the next time ORCHID starts.

---

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| "Warning: backup did not complete" at startup | `DB/backups/` could not be written, or the database is locked | Check that the ORCHID folder is not on a read-only drive; restart and try again |
| `DB/backups/` folder is empty | ORCHID has never been started in real-data mode, or the backup folder was manually deleted | Start ORCHID normally once and the first backup will be created |
| All backup files have the same date | The PC clock is wrong | Correct the system clock; the content of the backup is still valid |
| Restored database shows old data | You restored from an older copy | Repeat the restore using the file with the most recent date in its name |
