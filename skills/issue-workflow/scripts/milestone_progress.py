#!/usr/bin/env python3
"""Compute the milestone progress bar of an analysis file.

Reads the `## Milestone` table of `<slug>.analysis.md`
(columns: MoSCoW | Tâche | Issue | Statut), then prints the bar.

Usage:
  milestone_progress.py <analysis.md>           print the bar block
  milestone_progress.py <analysis.md> --write   put the bar under `## Milestone`
  milestone_progress.py <analysis.md> --json    print the score and the Notion Progress of each task
"""
import json
import re
import sys

# Weight of each MoSCoW level in the bar. Won't is never counted.
WEIGHTS = {"Must": 75, "Should": 20, "Could": 5}

# Board status -> (task progress in %, Notion "Progress" option).
# A task without issue ("—" or "Sans statut") is "Not started".
BOARD_TO_PROGRESS = {
    "—": (0, "🛑 Not started"),
    "Sans statut": (0, "🛑 Not started"),
    "Task List": (0, "🔄 Ready - 0%"),
    "In development": (25, "🔄 Delivery - 25%"),
    "To be fixed": (25, "🔄 Delivery - 25%"),
    "Ready for review": (50, "🔄 Delivery - 50%"),
    "To be tested": (75, "🔄 Delivery - 75%"),
    "To be deployed (prod)": (100, "✅ Shipped"),
    "Deployed, changelog pending": (100, "✅ Shipped"),
    "Completed": (100, "✅ Shipped"),
}
ABORTED = "Aborted"  # left out of the bar, Notion Progress is not changed
BAR_WIDTH = 20


def read_rows(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    in_section = False
    rows = []
    for line in lines:
        if line.startswith("## "):
            in_section = line.strip() == "## Milestone"
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("MoSCoW", "") or set(cells[0]) <= {"-", ":"}:
            continue
        rows.append({"moscow": cells[0], "task": cells[1], "issue": cells[2], "status": cells[3]})
    if not rows:
        sys.exit("error: no row found in the `## Milestone` table (4 columns: MoSCoW | Tâche | Issue | Statut)")
    return rows


def score(rows):
    """Return (percent, detail per level). Levels with no task give their weight to the others."""
    by_level = {}
    for row in rows:
        if row["moscow"] not in WEIGHTS or row["status"] == ABORTED:
            continue
        if row["status"] not in BOARD_TO_PROGRESS:
            sys.exit(f"error: unknown board status '{row['status']}' for task {row['task']}")
        by_level.setdefault(row["moscow"], []).append(BOARD_TO_PROGRESS[row["status"]][0])
    present_weight = sum(WEIGHTS[level] for level in by_level)
    if present_weight == 0:
        return 0, {}
    detail = {}
    total = 0.0
    for level, values in by_level.items():
        level_percent = sum(values) / len(values)
        effective_weight = WEIGHTS[level] * 100 / present_weight
        total += level_percent * effective_weight / 100
        detail[level] = {"percent": round(level_percent), "weight": round(effective_weight), "tasks": len(values)}
    return round(total), detail


def render(percent, detail):
    filled = round(BAR_WIDTH * percent / 100)
    bar = "🟩" * filled + "⬜" * (BAR_WIDTH - filled)
    levels = " · ".join(
        f"{level} {d['percent']} % (poids {d['weight']})" for level, d in detail.items()
    )
    return f"**Avancement : {percent} %**\n\n{bar}\n\n_{levels}_"


def write(path, block):
    text = open(path, encoding="utf-8").read()
    pattern = re.compile(r"(## Milestone\n\n)(?:.*?\n\n)?(?=\| MoSCoW)", re.S)
    if not pattern.search(text):
        sys.exit("error: `## Milestone` heading followed by a table not found")
    open(path, "w", encoding="utf-8").write(pattern.sub(lambda m: m.group(1) + block + "\n\n", text, count=1))


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    path, flags = args[0], set(args[1:])
    rows = read_rows(path)
    percent, detail = score(rows)
    if "--json" in flags:
        tasks = [
            {**row, "progress": BOARD_TO_PROGRESS.get(row["status"], (None, None))[1]}
            for row in rows
        ]
        print(json.dumps({"percent": percent, "levels": detail, "tasks": tasks}, ensure_ascii=False, indent=2))
        return
    block = render(percent, detail)
    if "--write" in flags:
        write(path, block)
    print(block)


if __name__ == "__main__":
    main()
