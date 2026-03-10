#!/usr/bin/env python3
"""Setup for the daily reflection app.

Usage:
  python3 setup.py          — initialise config and install cron job
  python3 setup.py --init   — initialise config only
  python3 setup.py --cron   — install cron job only
"""

import json
import subprocess
import sys
from pathlib import Path

APP_DIR = Path(__file__).parent.resolve()
CONFIG_FILE = APP_DIR / "config.json"
REFLECTION_SCRIPT = APP_DIR / "reflection.py"

DEFAULT_CONFIG = {
    "reflections_dir": "reflections",
    "freeform_questions": [
        "What went well today?",
        "What was challenging or frustrating?",
        "Free Space — Notes and learnings",
    ],
}

CRON_MARKER = "# daily-reflection-app"
CRON_SCHEDULE = "30 17 * * 1-5"


def init_config():
    if CONFIG_FILE.exists():
        print(f"Config already exists: {CONFIG_FILE}")
        return
    CONFIG_FILE.write_text(json.dumps(DEFAULT_CONFIG, indent=2) + "\n", encoding="utf-8")
    print(f"Created config: {CONFIG_FILE}")
    print("Edit it to set your reflections_dir and questions.")


def install_cron():
    REFLECTION_SCRIPT.chmod(0o755)

    cron_job = f"{CRON_SCHEDULE} python3 {REFLECTION_SCRIPT} >> {APP_DIR}/cron.log 2>&1"

    result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    existing = result.stdout if result.returncode == 0 else ""

    # Remove any previous entry for this app
    lines = [l for l in existing.splitlines() if CRON_MARKER not in l and str(REFLECTION_SCRIPT) not in l]
    lines += [CRON_MARKER, cron_job]

    new_crontab = "\n".join(lines) + "\n"
    subprocess.run(["crontab", "-"], input=new_crontab, text=True, check=True)
    print(f"Cron job installed: {CRON_SCHEDULE} (weekdays at 17:30)")


def main():
    args = set(sys.argv[1:])
    run_init = "--init" in args or not args
    run_cron = "--cron" in args or not args

    if run_init:
        init_config()
    if run_cron:
        install_cron()


if __name__ == "__main__":
    main()
