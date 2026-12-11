#!/usr/bin/env python3
"""Scaffold today's radar + batch files from the templates.

Usage:
    python3 scripts/new_day.py            # today
    python3 scripts/new_day.py 2026-12-15

Creates (if not already present):
    job_radar/radar_YYYY-MM-DD.md
    batches/batch_YYYY-MM-DD_results.md
and prints today's status. It never overwrites an existing file and
never touches the registry — scaffolding is not a submission.
"""
import datetime
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    datetime.date.fromisoformat(date)  # raises on bad format
    weekday = datetime.date.fromisoformat(date).strftime("%A")

    radar = os.path.join(ROOT, "job_radar", f"radar_{date}.md")
    batch = os.path.join(ROOT, "batches", f"batch_{date}_results.md")
    for dst, src in ((radar, "job_radar/radar_template.md"), (batch, "batches/batch_template.md")):
        if os.path.exists(dst):
            print(f"exists: {dst} (not overwritten)")
        else:
            text = open(os.path.join(ROOT, src)).read()
            text = text.replace("YYYY-MM-DD", date).replace("Weekday", weekday)
            open(dst, "w").write(text)
            print(f"created: {dst}")
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "status.py")], check=False)


if __name__ == "__main__":
    main()
