#!/usr/bin/env python3
"""Build the scenario overview page from an overview data file.

Usage: build_overview.py <overview.json> <output.html>

Reads the data file, checks it, escapes every text value, and puts it in the
HTML template (assets/overview-template.html). Exit code 1 when the data has an
error. Warnings (for example a task that is in no parcours) go to stderr and do
not stop the build.
"""
import html
import json
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "overview-template.html"
PRIORITIES = {"must", "should", "could", "wont"}
TAGS = {"limite", "confirmer", "ajout", "verifier"}
FORMATS = {"liste", "regle", "avant-apres", "matrice"}


def check(data):
    """Return (errors, warnings) for the data."""
    errors, warnings = [], []

    pitch = data.get("pitch", {})
    for key in ("title", "artifactTitle", "summary"):
        if not pitch.get(key):
            errors.append(f"pitch.{key} is missing")
    if len(pitch.get("summary", "")) > 350:
        warnings.append(f"pitch.summary has {len(pitch['summary'])} characters: keep it under 350")
    if not data.get("issueBaseUrl"):
        errors.append("issueBaseUrl is missing")

    lot_ids = {lot.get("id") for lot in data.get("lots", [])}
    if not lot_ids:
        errors.append("lots is empty")

    task_numbers = []
    for task in data.get("tasks", []):
        number = task.get("n")
        label = f"task {number}"
        task_numbers.append(number)
        if task.get("lot") not in lot_ids:
            errors.append(f"{label}: lot {task.get('lot')!r} is not in lots")
        if task.get("p") not in PRIORITIES:
            errors.append(f"{label}: p must be one of {sorted(PRIORITIES)}")
        if not task.get("title"):
            errors.append(f"{label}: title is missing")
        fmt = task.get("format", "regle" if task.get("table") else "liste")
        if fmt not in FORMATS:
            errors.append(f"{label}: format must be one of {sorted(FORMATS)}")
        elif fmt == "liste" and task.get("table"):
            errors.append(f"{label}: format liste has no table, remove `table` or choose another format")
        elif fmt != "liste" and not task.get("table"):
            errors.append(f"{label}: format {fmt} needs a table")
        elif fmt == "avant-apres" and len(task.get("table", {}).get("cols", [])) < 3:
            errors.append(f"{label}: format avant-apres needs at least 3 cols (situation, avant, après)")
        if not task.get("action"):
            warnings.append(f"{label}: no `action` sentence, the page will show the pitch title")
        table = task.get("table")
        if table:
            cols = table.get("cols", [])
            rows = table.get("rows", [])
            if len(cols) < 2 or not rows:
                errors.append(f"{label}: table needs at least 2 cols and 1 row")
            for index, row in enumerate(rows, start=1):
                if len(row.get("cells", [])) != len(cols):
                    errors.append(f"{label}, table row {index}: {len(row.get('cells', []))} cells for {len(cols)} cols")
                for tag in row.get("tags", []):
                    if tag not in TAGS:
                        errors.append(f"{label}, table row {index}: unknown tag {tag!r}")
            in_table = sum(1 for sc in task.get("scen", []) if sc.get("inTable"))
            if rows and len(rows) != in_table:
                warnings.append(f"task {number}: table has {len(rows)} rows but {in_table} scenarios with inTable")
        if task.get("note"):
            errors.append(f"{label}: notes under tasks are not allowed, remove `note`")
        if not task.get("scen"):
            errors.append(f"{label}: no scenario")
        for index, scenario in enumerate(task.get("scen", []), start=1):
            if not scenario.get("sit") or not scenario.get("res"):
                errors.append(f"{label}, scenario {index}: sit and res are both needed")
            for tag in scenario.get("tags", []):
                if tag not in TAGS:
                    errors.append(f"{label}, scenario {index}: unknown tag {tag!r}")
    if len(task_numbers) != len(set(task_numbers)):
        errors.append("task numbers are not unique")
    if not task_numbers:
        errors.append("tasks is empty")

    used_in_parcours = set()
    parcours_ids = []
    for parcours in data.get("parcours", []):
        parcours_ids.append(parcours.get("id"))
        step_count = len(parcours.get("steps", []))
        if not 3 <= step_count <= 6:
            warnings.append(f"parcours {parcours.get('id')}: {step_count} steps, aim for 3 to 6")
        with_result = sum(1 for step in parcours.get("steps", []) if step.get("res"))
        if with_result > 3:
            warnings.append(f"parcours {parcours.get('id')}: {with_result} steps have a result, keep it on 1 to 3 key steps")
        for index, step in enumerate(parcours.get("steps", []), start=1):
            label = f"parcours {parcours.get('id')}, step {index}"
            if not step.get("sit"):
                errors.append(f"{label}: sit (the action) is needed")
            if index == len(parcours.get("steps", [])) and not step.get("res"):
                errors.append(f"{label}: the last step needs a res (it proves the parcours)")
            if len(step.get("sit", "").split()) > 14:
                warnings.append(f"{label}: sit has more than 14 words, keep one short action")
            if not step.get("tasks"):
                errors.append(f"{label}: tasks is empty")
            for number in step.get("tasks", []):
                used_in_parcours.add(number)
                if number not in task_numbers:
                    errors.append(f"{label}: task {number} does not exist")
    if len(parcours_ids) != len(set(parcours_ids)):
        errors.append("parcours ids are not unique")
    if not parcours_ids:
        errors.append("parcours is empty")

    for task in data.get("tasks", []):
        if task["n"] not in used_in_parcours and task.get("p") != "wont":
            warnings.append(f"task {task['n']} is in no parcours")
        if task.get("p") == "must" and not task.get("ticket"):
            warnings.append(f"task {task['n']} is a Must with no ticket")
    return errors, warnings


def escape_strings(value):
    """Escape every string in the data, so it is safe in innerHTML and attributes."""
    if isinstance(value, str):
        return html.escape(value, quote=True)
    if isinstance(value, list):
        return [escape_strings(item) for item in value]
    if isinstance(value, dict):
        return {key: escape_strings(item) for key, item in value.items()}
    return value


def tag_deduced_scenarios(data):
    """A scenario with `deduced: true` always gets the `confirmer` tag (to review by the PO)."""
    for task in data.get("tasks", []):
        for scenario in task.get("scen", []):
            if scenario.get("deduced") and "confirmer" not in scenario.get("tags", []):
                scenario["tags"] = scenario.get("tags", []) + ["confirmer"]


def render(data):
    tag_deduced_scenarios(data)
    template = TEMPLATE.read_text(encoding="utf-8")
    safe = escape_strings(data)
    payload = json.dumps(safe, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(data["pitch"]["artifactTitle"], quote=True)
    return template.replace("__ARTIFACT_TITLE__", title).replace("__OVERVIEW_DATA__", payload)


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    errors, warnings = check(data)
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    Path(sys.argv[2]).write_text(render(data), encoding="utf-8")
    by_level = {level: sum(1 for task in data["tasks"] if task["p"] == level) for level in ("must", "should", "could", "wont")}
    tickets = sum(1 for task in data["tasks"] if task.get("ticket"))
    print(
        f"ok: {len(data['tasks'])} tasks (Must {by_level['must']}, Should {by_level['should']}, Could {by_level['could']}, Won't {by_level['wont']}), {tickets} with a ticket, "
        f"{len(data['parcours'])} parcours -> {sys.argv[2]}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
