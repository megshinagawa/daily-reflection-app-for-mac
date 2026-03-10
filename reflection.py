#!/usr/bin/env python3
"""Daily reflection app — prompts questions and saves responses as Markdown."""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

APP_DIR = Path(__file__).parent.resolve()
CONFIG_FILE = APP_DIR / "config.json"

STATUSES = ["completed", "in progress", "on hold"]
SEPARATOR = "─" * 60


def load_config() -> dict:
    if not CONFIG_FILE.exists():
        print(f"Config not found. Run: python3 {APP_DIR}/setup.py", file=sys.stderr)
        sys.exit(1)
    with CONFIG_FILE.open(encoding="utf-8") as f:
        return json.load(f)


CONFIG = load_config()

_reflections_dir = CONFIG.get("reflections_dir", "reflections")
REFLECTIONS_DIR = (
    Path(_reflections_dir).expanduser()
    if Path(_reflections_dir).is_absolute() or _reflections_dir.startswith("~")
    else APP_DIR / _reflections_dir
)

FREEFORM_QUESTIONS: list[str] = CONFIG.get("freeform_questions", [])


def send_notification():
    os.system(
        'osascript -e \'display notification "Time for your daily reflection 🌿" '
        'with title "Daily Reflection" sound name "Glass"\''
    )


def ask_freeform(question: str, number: str) -> str:
    """Prompt a freeform question; double-Enter to finish."""
    print(f"{number} {question}")
    print("  (Press Enter twice when done)")
    lines = []
    while True:
        line = input()
        if line == "" and lines and lines[-1] == "":
            break
        lines.append(line)
    while lines and lines[-1] == "":
        lines.pop()
    print()
    return "\n".join(lines).strip()


def ask_work_items() -> list[dict]:
    """Ask what was worked on, then prompt status for each item."""
    print(f"[1/{1 + len(FREEFORM_QUESTIONS)}] What did you work on today?")
    print("  (Comma-separated list, e.g. code review, 1:1 with Alice, deploy)")
    raw = input().strip()
    print()

    if not raw:
        return []

    items = [item.strip() for item in raw.split(",") if item.strip()]

    print(f"  Status for each item  [{' / '.join(STATUSES)}]")
    print(f"  Enter 1, 2, or 3:\n")

    results = []
    for item in items:
        while True:
            choice = input(f"    {item}: ").strip()
            if choice in ("1", "2", "3"):
                results.append({"item": item, "status": STATUSES[int(choice) - 1]})
                break
            print("    Please enter 1, 2, or 3.")
    print()
    return results


def prompt_all() -> dict:
    """Run the full prompt flow and return structured data."""
    print(f"\n{SEPARATOR}")
    print(f"  Daily Reflection — {datetime.now().strftime('%A, %B %d %Y')}")
    print(SEPARATOR)
    print("  Take a moment to pause. Answer each question thoughtfully.\n")

    total = 1 + len(FREEFORM_QUESTIONS)
    work_items = ask_work_items()

    freeform = {}
    for i, question in enumerate(FREEFORM_QUESTIONS, 2):
        freeform[question] = ask_freeform(question, f"[{i}/{total}]")

    return {"work_items": work_items, "freeform": freeform}


def save_reflection(data: dict) -> Path:
    REFLECTIONS_DIR.mkdir(parents=True, exist_ok=True)

    now = datetime.now()
    filepath = REFLECTIONS_DIR / (now.strftime("%Y-%m-%d") + ".md")

    lines = [
        f"## {now.strftime('%H:%M')}",
        "",
        "### What did you work on today?",
        "",
    ]

    if data["work_items"]:
        status_emoji = {
            "completed": "[x]",
            "in progress": "[/]",
            "on hold": "[?]",
        }
        for entry in data["work_items"]:
            emoji = status_emoji[entry["status"]]
            lines.append(f"- {emoji} **{entry['item']}** — {entry['status']}")
    else:
        lines.append("*No response.*")

    lines.append("")

    for question, answer in data["freeform"].items():
        lines.append(f"### {question}")
        lines.append("")
        lines.append(answer if answer else "*No response.*")
        lines.append("")

    content = "\n".join(lines)
    if filepath.exists():
        content = "\n\n---\n\n" + content
        with filepath.open("a", encoding="utf-8") as f:
            f.write(content)
    else:
        filepath.write_text(content, encoding="utf-8")
    return filepath


def relaunch_in_terminal():
    """Relaunch this script in a new Terminal window and exit."""
    script = Path(__file__).resolve()
    os.system(
        f'osascript -e \'tell application "Terminal" to activate\' '
        f'-e \'tell application "Terminal" to do script '
        f'"python3 \\"{script}\\" --in-terminal; '
        f'echo; echo \\"Press any key to close…\\"; read -n 1; exit"\''
    )
    sys.exit(0)


def main():
    if "--in-terminal" not in sys.argv:
        relaunch_in_terminal()

    send_notification()

    try:
        data = prompt_all()
    except (KeyboardInterrupt, EOFError):
        print("\n\nReflection cancelled.")
        sys.exit(0)

    filepath = save_reflection(data)

    print(SEPARATOR)
    print(f"  Reflection saved to:\n  {filepath}")
    print(SEPARATOR)
    print("\n  Have a good evening!\n")


if __name__ == "__main__":
    main()
