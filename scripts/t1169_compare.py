"""Compare all T575 raw scalars and published lines with their source locations."""
import argparse
import csv
import io
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"
OLD, OUT = ROOT / "t575", ROOT / "t1169"
NEW = OUT / "replay"
FILES = ("check.log", "arms.json", "run.log", "t575.json", "t575.md", "final.log")
METRICS = {"mean", "min", "max", "p5", "p50", "p95", "m", "o", "diff"}
QUERY = """paths as $p | getpath($p) as $v
    | select(($v|type) != "object" and ($v|type) != "array")
    | [($p|map(tostring)|join(".")), ($v|tojson)] | @tsv"""


def entries(path):
    lines = list(enumerate(path.read_text().splitlines(), 1))
    if path.suffix != ".json":
        return {str(i): (i, line) for i, line in lines}
    paths = subprocess.check_output(["jq", "-r", QUERY, path], text=True).splitlines()
    scalars = [(i, s.strip().rstrip(",")) for i, s in lines
               if '": ' in s and not s.endswith(("{", "["))]
    result = {}
    for pair, (i, line) in zip(paths, scalars, strict=True):
        key, value = pair.split("\t")
        name, raw = line.split(": ", 1)
        # jq may expand scientific notation. Compare the two source strings below.
        same_value = value == raw or (raw[0] in "-0123456789" and float(value) == float(raw))
        if name != '"' + key.split(".")[-1] + '"' or not same_value:
            raise ValueError((path, i, key, raw, value))
        result[key] = (i, raw)
    return result


def compare(name, key, old, new):
    if old == new:
        return "equal"
    if old is None or new is None:
        return "missing"
    if name == "check.log" and old.replace("'chapters': [], ", "") == new:
        return "empty field"
    if name == "run.log":
        # Full precision for the same summaries appears in t575.json.
        def published(s):
            return re.sub(r"(?<=: )-?\d+\.\d+(?:e[+-]?\d+)?",
                          lambda m: format(float(m[0]), "+.4f"), s)
        if published(old) == published(new):
            return "same at four decimals"
    if name.endswith(".json") and key.split(".")[-1] in METRICS:
        if format(float(old), "+.4f") == format(float(new), "+.4f"):
            return "same at four decimals"
    return "mismatch"


def main():
    parser = argparse.ArgumentParser()
    opt = parser.add_mutually_exclusive_group()
    opt.add_argument("--verify", action="store_true")
    opt.add_argument("--mutate", action="store_true")
    args = parser.parse_args()
    buf = io.StringIO()
    output = csv.writer(buf, lineterminator="\n")
    output.writerow(["file", "key", "original_line", "replay_line", "original", "replay", "comparison"])
    failures = []
    for name in FILES:
        a, b = OLD / name, NEW / name
        old, new = entries(a), entries(b)
        if args.mutate and name == "arms.json":
            field = "arms.a.0.seed"
            new[field] = (new[field][0], "1")
        counts = Counter()
        delta = []
        for k in dict.fromkeys([*old, *new]):
            i, x = old.get(k, (None, None))
            j, y = new.get(k, (None, None))
            status = compare(name, k, x, y)
            counts[status] += 1
            output.writerow([name, k, i, j, x, y, status])
            if status in ("mismatch", "missing"):
                failures.append(f"{name} {k} line {i} {x} vs line {j} {y}")
            if name.endswith(".json") and status == "same at four decimals":
                delta.append((abs(float(x) - float(y)), k))
        identical = subprocess.run(["cmp", "-s", a, b]).returncode == 0
        print(name, "identical bytes", identical, dict(counts), "max drift", max(delta, default=None))
    if failures:
        raise SystemExit("\n".join(failures))
    if args.mutate:
        raise SystemExit("Mutation escaped detection")
    target = OUT / "comparisons.csv"
    if args.verify:
        if target.read_bytes() != buf.getvalue().encode():
            raise SystemExit("Stale comparisons")
    else:
        target.write_bytes(buf.getvalue().encode())


if __name__ == "__main__":
    main()
