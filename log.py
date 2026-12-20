"""Task and finding log for the Voynich experiments. Two CSVs linked by IDs:
tasks.csv (T###) lists every task with its finding IDs; findings.csv (F###) names its task.

  python3 log.py task add --title T --hypothesis H --rule R [--parent T###] [--origin new|backfill]
  python3 log.py task set T### [--status todo|doing|done|blocked|dropped] [--script S] [--rule R]
  python3 log.py finding add --task T### --verdict V --finding TEXT [--numbers N] [--controls C]
                             [--caveats C] [--result PATH]
  python3 log.py status
"""
import argparse
import csv
import datetime
import sys
from pathlib import Path

HERE = Path(__file__).parent
TASKS, FINDINGS = HERE / "tasks.csv", HERE / "findings.csv"
TCOLS = ["id", "created", "origin", "parent", "title", "hypothesis", "rule", "status", "script",
         "finding_ids", "completed"]
FCOLS = ["id", "task_id", "date", "verdict", "finding", "key_numbers", "controls", "caveats", "result_file"]
VERDICTS = {"refuted", "supported", "undecided", "control-failed", "explained-by-control", "exploratory",
            "made", "blocked"}


def read(path, cols):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, cols, rows):
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader(); w.writerows(rows)
    tmp.replace(path)


def next_id(rows, prefix):
    return f"{prefix}{max([int(r['id'][1:]) for r in rows] or [0]) + 1:03d}"


def today():
    return datetime.date.today().isoformat()


def main(argv):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="kind", required=True)
    t = sub.add_parser("task"); ts = t.add_subparsers(dest="op", required=True)
    ta = ts.add_parser("add")
    for a in ("title", "hypothesis", "rule"):
        ta.add_argument(f"--{a}", required=a == "title", default="")
    ta.add_argument("--parent", default=""); ta.add_argument("--origin", default="new")
    ta.add_argument("--status", default="todo"); ta.add_argument("--date", default=""); ta.add_argument("--script", default="")
    tset = ts.add_parser("set"); tset.add_argument("id")
    for a in ("status", "script", "rule", "title", "hypothesis"):
        tset.add_argument(f"--{a}")
    f = sub.add_parser("finding"); fs = f.add_subparsers(dest="op", required=True)
    fa = fs.add_parser("add")
    fa.add_argument("--task", required=True); fa.add_argument("--verdict", required=True)
    fa.add_argument("--finding", required=True); fa.add_argument("--date", default="")
    for a in ("numbers", "controls", "caveats", "result"):
        fa.add_argument(f"--{a}", default="")
    sub.add_parser("status")
    a = p.parse_args(argv)
    tasks, finds = read(TASKS, TCOLS), read(FINDINGS, FCOLS)
    if a.kind == "task" and a.op == "add":
        tid = next_id(tasks, "T")
        tasks.append({"id": tid, "created": a.date or today(), "origin": a.origin, "parent": a.parent,
                      "title": a.title, "hypothesis": a.hypothesis, "rule": a.rule, "status": a.status,
                      "script": a.script, "finding_ids": "", "completed": ""})
        write(TASKS, TCOLS, tasks); print(tid)
    elif a.kind == "task" and a.op == "set":
        row = next(r for r in tasks if r["id"] == a.id)
        for k in ("status", "script", "rule", "title", "hypothesis"):
            if getattr(a, k) is not None:
                row[k] = getattr(a, k)
        if a.status == "done" and not row["completed"]:
            row["completed"] = today()
        write(TASKS, TCOLS, tasks); print(a.id, row["status"])
    elif a.kind == "finding":
        if a.verdict not in VERDICTS:
            sys.exit(f"verdict must be one of {sorted(VERDICTS)}")
        row = next(r for r in tasks if r["id"] == a.task)
        fid = next_id(finds, "F")
        finds.append({"id": fid, "task_id": a.task, "date": a.date or today(), "verdict": a.verdict,
                      "finding": a.finding, "key_numbers": a.numbers, "controls": a.controls,
                      "caveats": a.caveats, "result_file": a.result})
        row["finding_ids"] = " ".join(x for x in (row["finding_ids"], fid) if x)
        write(FINDINGS, FCOLS, finds); write(TASKS, TCOLS, tasks); print(fid)
    else:
        new = [r for r in tasks if r["origin"] == "new"]
        done = [r for r in new if r["status"] == "done"]
        print(f"tasks {len(tasks)} ({len(tasks) - len(new)} backfilled); new created {len(new)}, "
              f"new completed {len(done)}; open: {' '.join(r['id'] for r in new if r['status'] in ('todo', 'doing'))}")
        print(f"findings {len(finds)}")


if __name__ == "__main__":
    main(sys.argv[1:])
