# Scheduling the Weekly Ingestion Pipeline

## Option A — WSL / Linux cron (recommended if you have WSL)

Open WSL terminal and edit your crontab:

```bash
crontab -e
```

Add this line (runs every Sunday at 2:00 AM):

```
0 2 * * 0  /mnt/c/Users/Asus/OneDrive/Documents/Placements_CV_prep_2/new_intern_from\ claude/.venv/Scripts/python  /mnt/c/Users/Asus/OneDrive/Documents/Placements_CV_prep_2/new_intern_from\ claude/pipeline/weekly_ingest.py >> /tmp/weekly_ingest.log 2>&1
```

Verify it was added:
```bash
crontab -l
```

---

## Option B — Windows Task Scheduler (no WSL needed)

1. Open **Task Scheduler** (search in Start Menu).
2. Click **Create Basic Task** on the right panel.
3. **Name**: `Weekly KB Ingest`
4. **Trigger**: Weekly, Sunday, 2:00 AM
5. **Action**: Start a Program
   - Program: `C:\Users\Asus\OneDrive\Documents\Placements_CV_prep_2\new_intern_from claude\.venv\Scripts\python.exe`
   - Arguments: `pipeline\weekly_ingest.py`
   - Start in: `C:\Users\Asus\OneDrive\Documents\Placements_CV_prep_2\new_intern_from claude`
6. Finish and confirm.

To test without waiting for Sunday:
- Right-click the task in Task Scheduler > **Run**

---

## Manual run (anytime)

```bash
# From project root
.venv\Scripts\python pipeline\weekly_ingest.py

# Force a full rebuild even if no docs changed
.venv\Scripts\python pipeline\weekly_ingest.py --force
```

Logs are written to `pipeline/pipeline.log`.
