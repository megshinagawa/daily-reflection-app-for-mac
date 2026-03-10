# Daily Reflection App

A command-line tool that prompts you to reflect on your workday through structured questions. Each evening, it opens a terminal, asks what you worked on and how it went, and saves your responses as organized Markdown files — ideal for journaling into an Obsidian vault or similar notes system.

## What it does

- Sends a macOS desktop notification at a scheduled time
- Opens a new Terminal window with an interactive prompt
- Asks what you worked on today, with a status for each item (completed / in progress / on hold)
- Asks configurable freeform reflection questions
- Saves responses as a dated Markdown file in a directory of your choice
- Appends to the same file if you run it more than once in a day

## Requirements

- macOS (uses AppleScript and macOS notifications)
- Python 3

## Setup

1. Clone or copy the project to your machine:

   ```bash
   git clone <repo-url> ~/path/to/daily-reflection-app
   cd ~/path/to/daily-reflection-app
   ```

2. Run the setup script to initialise config and install the cron job:

   ```bash
   python3 setup.py
   ```

   This will:
   - Create `config.json` with defaults (if it doesn't already exist)
   - Install a cron job that runs the app at **5:30 PM on weekdays (Mon–Fri)**

3. Edit `config.json` to point to your preferred output directory and customise your questions (see [Configuration](#configuration)).

4. Grant Terminal permission to send notifications when prompted by macOS.

### Setup options

```bash
python3 setup.py           # init config + install cron job (default)
python3 setup.py --init    # create config.json only
python3 setup.py --cron    # install cron job only
```

## Running manually

```bash
python3 reflection.py
```

This always opens a new Terminal window, matching the cron behaviour.

## Configuration

Edit `config.json` in the project root:

```json
{
  "reflections_dir": "~/path/to/your/notes/reflections",
  "freeform_questions": [
    "What went well today?",
    "What was challenging or frustrating?",
    "Free Space — Notes and learnings"
  ]
}
```

| Key | Description |
| --- | --- |
| `reflections_dir` | Where Markdown files are saved. Supports `~`, absolute, and relative paths. |
| `freeform_questions` | Open-ended questions asked after the work items section. Add, remove, or reorder freely. |

### Changing the scheduled time

Edit the `CRON_SCHEDULE` variable at the top of `setup.py` and re-run it:

```python
CRON_SCHEDULE = "30 17 * * 1-5"  # minute hour day month weekday
```

Examples:

- `"0 18 * * 1-5"` — 6:00 PM, weekdays
- `"0 9 * * 1-5"` — 9:00 AM, weekdays
- `"30 16 * * *"` — 4:30 PM, every day

Then reinstall:

```bash
python3 setup.py --cron
```

## Output format

Reflections are saved as `YYYY-MM-DD.md` in `reflections_dir`. Each file opens with a `# date` heading. Each entry has a `## HH:MM` timestamp, a work items section, and your freeform answers. Multiple runs on the same day are appended with a `---` separator.

```markdown
# 2026-03-10

## 17:30

### What did you work on today?

- [x] **code review** — completed
- [/] **deploy** — in progress

### What went well today?

...
```

## Logs

Cron output is written to `cron.log` in the project directory. Check this if the scheduled run isn't working as expected.
