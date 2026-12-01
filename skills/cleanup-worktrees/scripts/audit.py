#!/usr/bin/env python3
"""Audit des workspaces Orca (worktrees git) d'un repo. Lecture seule.

Usage: audit.py [--idle-days N] [--json]

Sources : `orca worktree list/ps --json`, `git`, `gh`. Aucune suppression ici.
Chaque ligne reçoit un bucket : keep | safe | review | wip.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ORCA = os.environ.get("ORCA_CLI_COMMAND", "orca-ide")


def run(args, cwd=None):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    return result.returncode, result.stdout.strip()


def orca_json(*args):
    code, out = run([ORCA, *args, "--json"])
    if code != 0:
        sys.exit(f"orca {' '.join(args)} a échoué : {out[:200]}")
    return json.loads(out)["result"]["worktrees"]


def disk_mb(path):
    _, out = run(["du", "-sk", path])
    return int(out.split()[0]) // 1024 if out else 0


def git_state(path):
    _, status = run(["git", "status", "--porcelain=v1"], cwd=path)
    lines = [line for line in status.splitlines() if line]
    untracked = sum(1 for line in lines if line.startswith("??"))
    return {"wip": len(lines) - untracked, "scratch": untracked}


def commits_not_on_main(path):
    _, out = run(["git", "rev-list", "--count", "HEAD", "--not", "origin/main"], cwd=path)
    return int(out) if out.isdigit() else 0


def unpushed_commits(path, branch):
    if not branch:
        return 0
    code, out = run(["git", "rev-list", "--count", f"origin/{branch}..HEAD"], cwd=path)
    return int(out) if code == 0 and out.isdigit() else commits_not_on_main(path)


def pr_states(path, branch, head):
    query = ["gh", "pr", "list", "--state", "all", "--json", "number,state"]
    query += ["--head", branch] if branch else ["--search", head]
    code, out = run(query, cwd=path)
    if code != 0 or not out:
        return []
    return [f"#{pr['number']} {pr['state']}" for pr in json.loads(out)]


def short_branch(ref):
    return ref.removeprefix("refs/heads/") if ref else None


def audit_one(worktree, live, idle_days):
    path, head = worktree["path"], worktree["head"]
    branch = short_branch(worktree.get("branch"))
    live_row = live.get(worktree["id"], {})
    working = [a for a in live_row.get("agents", []) if a.get("state") == "working"]
    idle = (time.time() * 1000 - worktree.get("lastActivityAt", 0)) / 86_400_000
    git = git_state(path)
    unpushed = unpushed_commits(path, branch)
    prs = pr_states(path, branch, head)
    merged = any("MERGED" in pr for pr in prs)

    reasons = []
    if worktree["isMainWorktree"]:
        reasons.append("checkout principal")
    if worktree["isPinned"]:
        reasons.append("épinglé dans Orca")
    if worktree.get("childWorktreeIds"):
        reasons.append("a des workspaces enfants")
    if os.path.realpath(os.getcwd()).startswith(os.path.realpath(path)):
        reasons.append("workspace courant")
    if live_row.get("liveTerminalCount", 0) > 0 or working:
        reasons.append("terminal ou agent actif")
    if reasons:
        bucket = "keep"
    elif git["wip"] or (unpushed and not merged):
        bucket, reasons = "wip", [f"{git['wip']} fichiers modifiés", f"{unpushed} commits non poussés"]
    elif merged:
        bucket, reasons = "safe", ["PR mergée, rien à perdre"]
    elif idle >= idle_days:
        bucket, reasons = "review", [f"inactif depuis {idle:.0f} j, PR non mergée"]
    else:
        bucket, reasons = "keep", [f"actif il y a {idle:.0f} j"]

    return {
        "id": worktree["id"],
        "name": worktree["displayName"][:60],
        "path": path,
        "branch": branch or "(detached)",
        "prs": prs,
        "size_mb": disk_mb(path),
        "idle_days": round(idle),
        "wip": git["wip"],
        "scratch": git["scratch"],
        "unpushed": unpushed,
        "bucket": bucket,
        "why": "; ".join(r for r in reasons if not r.startswith("0 ")),
    }


def print_table(rows):
    order = {"safe": 0, "review": 1, "wip": 2, "keep": 3}
    rows.sort(key=lambda r: (order[r["bucket"]], -r["size_mb"]))
    print(f"{'BUCKET':7} {'MB':>6} {'IDLE':>5}  {'PR':14} NAME  (why)")
    for r in rows:
        pr = ",".join(r["prs"]) or "-"
        print(f"{r['bucket']:7} {r['size_mb']:>6} {r['idle_days']:>4}j  {pr[:14]:14} {r['name']}  ({r['why']})")
    freed = sum(r["size_mb"] for r in rows if r["bucket"] == "safe")
    print(f"\nRécupérable sans risque (safe) : {freed} MB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--idle-days", type=int, default=14)
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()

    worktrees = orca_json("worktree", "list")
    live = {row["worktreeId"]: row for row in orca_json("worktree", "ps")}
    run(["git", "fetch", "origin", "main", "--quiet"])
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(lambda w: audit_one(w, live, options.idle_days), worktrees))

    if options.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        print_table(rows)


if __name__ == "__main__":
    main()
