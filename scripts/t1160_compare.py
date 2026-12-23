"""Compare T520's committed outputs and inventory earlier records separately."""
import argparse
import csv
import io
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"
OLD = ROOT / "t520"
OUT = ROOT / "t1160"
NEW = OUT / "replay"


def fields(path):
    if path.suffix != ".json":
        return {str(i): s for i, s in enumerate(path.read_text().splitlines(), 1)}
    query = """paths as $p | getpath($p) as $v
        | select(($v|type) != "object" and ($v|type) != "array")
        | [($p|map(tostring)|join(".")), ($v|tostring)] | @tsv"""
    lines = subprocess.check_output(["jq", "-r", query, path], text=True).splitlines()
    return dict(s.split("\t", 1) for s in lines)


def table(name, rows, verify):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "path_or_line", "recorded", "replayed", "comparison"])
    writer.writerows(rows)
    data = buf.getvalue().encode()
    if verify:
        if (OUT / name).read_bytes() != data:
            raise SystemExit(f"Stale comparison table {name}")
    else:
        (OUT / name).write_bytes(data)


def historical(current):
    old = fields(OLD / "control_v1.json")
    for key in sorted(old.keys() | current.keys()):
        parts = key.split(".")
        if key not in old:
            note = "added estimator"
        elif parts[:2] == ["final", "rows"] and parts[2] != "0" and parts[3] != "f":
            note = "changed plant"
        else:
            note = "shared"
        yield "control_v1.json", key, old.get(key), current.get(key), note
    logs = fields(NEW / "control_v2.log")
    for i, line in fields(OLD / "control_v1.log").items():
        cur = logs[i]
        if cur.startswith("control oa f="):
            groups = cur.split(" | ")
            cur = " | ".join([groups[0], groups[-1]])
        changed = line.startswith("control final f=") and "f=0.00:" not in line
        yield "control_v1.log", i, line, cur, "changed plant" if changed else "shared"
    for name in ("spread.log", "control_v1.time"):
        for i, line in fields(OLD / name).items():
            yield name, i, line, None, "archive only"


def main():
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--verify", action="store_true")
    action.add_argument("--mutate", action="store_true")
    args = parser.parse_args()
    rows = []
    bad = []
    for name in ("control.json", "control_v2.log", "power.json", "power.log"):
        a, b = OLD / name, NEW / name
        recorded, replay = fields(a), fields(b)
        if name == "control.json":
            control = replay
            if args.mutate:
                k = "oa.rows.3.oa.p01"
                replay[k] = str(int(replay[k]) + 1)
        if subprocess.run(["cmp", "-s", a, b]).returncode:
            bad.append(f"{name} bytes differ")
        for k in sorted(recorded.keys() | replay.keys()):
            x, y = recorded.get(k), replay.get(k)
            rows.append((name, k, x, y, "equal" if x == y else "different"))
            if x != y:
                bad.append(f"{name} {k} recorded {x} replay {y}")
        print(name, b.stat().st_size, "bytes,", len(replay), "entries")
    log = (NEW / "control_v2.log").read_text()
    if (control["pass"] != "false" or not log.rstrip().endswith("CONTROL FAILED; not scoring")
            or "PRIMARY" in log or (NEW / "score.json").exists()):
        bad.append("Missing control stop or unexpected scoring")
    if bad:
        raise SystemExit("\n".join(bad))
    if args.mutate:
        raise SystemExit("Mutation escaped detection")
    archive = list(historical(control))
    print("Historical comparisons by scope and equality")
    print(Counter((name, note, x == y) for name, _, x, y, note in archive))
    table("comparisons.csv", rows, args.verify)
    table("archive.csv", archive, args.verify)
    print("All replayed outputs matched. Control stop confirmed.")


if __name__ == "__main__":
    main()
