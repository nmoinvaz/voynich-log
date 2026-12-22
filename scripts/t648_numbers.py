"""List the numbers and citations in a STRUCTURE file that its cited findings and result files do not hold.

usage: t648_numbers.py STRUCTURE_FILE [REPO]
"""
import csv
import glob
import os
import re
import sys

path = sys.argv[1]
repo = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(f"{repo}/findings.csv", encoding="utf-8")))
tasks = {r["id"] for r in csv.DictReader(open(f"{repo}/tasks.csv", encoding="utf-8"))}
by_id = {r["id"]: r for r in rows}
by_task = {}
for r in rows:
    for t in re.findall(r"T\d{3}", r["task_id"]):
        by_task.setdefault(t, []).append(r)

NUM = re.compile(r"(?<![\w.])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)?\.?\d+(?![\w])")


def norm(s):
    return s.replace("\u2212", "-").replace("\u2013", " ").replace("~", " ")


def numbers(s):
    out = []
    for m in NUM.finditer(norm(s)):
        t = m.group().replace(",", "").lstrip("+-")
        try:
            out.append((m.group(), float(t), len(t.split(".")[1]) if "." in t else 0))
        except ValueError:
            pass
    return out


def files(task):
    n = task.lower()
    pats = [f"{n}.md", f"{n}_*.md", f"{n}[a-z].md", f"{n}/*.md", f"{n}[a-z]/*.md", f"{n}[a-z][0-9]/*.md"]
    names = {f for p in pats for f in glob.glob(f"{repo}/results/{p}")}
    names |= {f"{repo}/{f.strip()}" for r in by_task.get(task, []) for f in r["result_file"].split(",")}
    return "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in sorted(names) if f.endswith(".md") and os.path.isfile(f))


def main():
    lines = open(path, encoding="utf-8").read().split("\n")
    end = next(i for i, l in enumerate(lines) if l.startswith("## Changelog"))
    fence = False
    for i, line in enumerate(lines[:end], 1):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence or not line.strip():
            continue
        for part in segments(line):
            check(i, part)


def segments(line):
    if line.startswith("|"):
        return [line]
    out, start = [], 0
    for m in re.finditer(r"\([^()]*(?:\([^()]*\)[^()]*)*\)", line):
        if re.search(r"\b[TF]\d{3}", m.group()):
            out.append(line[start:m.end()])
            start = m.end()
    return out + [line[start:]] if line[start:].strip(" .;,") else out


def check(i, line):
    ids = re.findall(r"\b([TF]\d{3})(?!\d)", line)
    for a, b in re.findall(r"\b[TF](\d{3})[a-z]?\u2013[TF](\d{3})\b", line):
        kind = re.search(r"([TF])" + a, line).group(1)
        ids += [f"{kind}{k:03d}" for k in range(int(a), int(b) + 1)]
    missing = sorted({x for x in ids if (x[0] == "F" and x not in by_id) or (x[0] == "T" and x not in tasks)})
    got = {}
    for x in ids:
        for r in [by_id[x]] if x in by_id else by_task.get(x, []):
            got[r["id"]] = r
    stored = [v for r in got.values() for _, v, _ in numbers(" ".join((r["finding"], r["key_numbers"], r["controls"], r["caveats"])))]
    of = {t for r in got.values() for t in re.findall(r"T\d{3}", r["task_id"])} | {x for x in ids if x[0] == "T"}
    stored_files = [v for t in of for _, v, _ in numbers(files(t))]
    text = re.sub(r"\b[TF]\d{3}\w*|\bf\d+[rv]?\b|https?://\S+|\]\([^)]*\)", " ", line)
    text = re.sub(r"^\d+\. ", "", text)
    bad, only_file = [], []
    for raw, v, d in numbers(text):
        tol = 0.5 * 10 ** -d + 1e-9

        def has(pool):
            return any(abs(p - v) <= tol or (d == 0 and abs(p * 100 - v) <= tol) for p in pool)

        if not has(stored):
            (only_file if has(stored_files) else bad).append(raw)
    verdicts = " ".join(f"{k}:{r['verdict']}" for k, r in sorted(got.items()) if r["verdict"] not in ("supported", "refuted", "made"))
    if missing or bad or only_file or (numbers(text) and not ids):
        print(f"L{i} ids={','.join(dict.fromkeys(ids))} missing={missing} nowhere={bad} only-in-result-file={only_file} weak=[{verdicts}] :: {line.strip()[:90]}")


main()
