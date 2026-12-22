"""List the lines that differ from margins.csv, then test a post hoc page reading."""

import csv
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t878_recount as rc


def write(name, fields, rows):
    with (rc.OUT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(dict(zip(fields, row)) for row in rows)


def line_numbers(path):
    out = {}
    for number, raw in enumerate(path.read_text(encoding="ascii").splitlines(), 1):
        m = rc.LOCUS.match(raw)
        if m:
            out[m.group(1), int(m.group(2))] = number
    return out


def main():
    data = Path(sys.argv[1])
    pages = rc.ab_pages(data / rc.FILES["ZL3b"])
    lines = {reading: rc.read_lines(data / name, pages) for reading, name in rc.FILES.items()}
    cases, posthoc = [], []
    for task, (minimum, drop) in rc.TASKS.items():
        with (rc.ROOT / "results" / task / "margins.csv").open(newline="") as handle:
            stored = {(r["reading"], r["page"], int(r["locus"])): (int(r["interior"]), int(r["ending_m"]))
                      for r in csv.DictReader(handle)}
        scores = rc.recorded_scores(task)
        for reading, name in rc.FILES.items():
            mine = {(reading, *key): (len(flags), sum(flags))
                    for key, _, flags, _ in rc.population(lines[reading], minimum, drop)}
            theirs = {key: value for key, value in stored.items() if key[0] == reading}
            numbers = line_numbers(data / name)
            for key in sorted(mine.keys() | theirs.keys()):
                if mine.get(key) != theirs.get(key):
                    cases.append((task, 1, reading, "all", f"line {key[1]}.{key[2]} (interior; m)",
                                  "absent" if key not in theirs else "%d; %d" % theirs[key],
                                  "absent" if key not in mine else "%d; %d" % mine[key],
                                  "fail", f"dl/ivtff/{name}:{numbers[key[1:]]}"))

            folios = {k: v for k, v in lines[reading].items() if re.fullmatch(r"f\d+[rv]\d?", k[0])}
            rows = list(rc.population(folios, minimum, drop))
            for sample in ("all", "clean"):
                got = rc.count([r for r in rows if sample == "all" or not r[3]])
                row = scores[reading, sample][0]
                for quantity in ("lines", "X", "earlier_m", "earlier_slots"):
                    posthoc.append((task, reading, sample, quantity, row[quantity], got[quantity],
                                    "pass" if int(row[quantity]) == got[quantity] else "fail"))
                for quantity in ("expected_X", "upper_p"):
                    ok = f"{float(row[quantity]):.2e}" == f"{got[quantity]:.2e}"
                    posthoc.append((task, reading, sample, quantity, row[quantity], f"{got[quantity]:.10g}",
                                    "pass" if ok else "fail"))
            tuples = [(key, 1, len(flags) - 1, sum(flags)) for key, _, flags, _ in rows]
            digest = hashlib.sha256(repr(tuples).encode()).hexdigest()
            plan = (rc.ROOT / "results" / task / "plan.md").read_text()
            frozen = next(t for t in plan.splitlines() if t.startswith(f"| {reading} |")).split("|")[4].strip()
            posthoc.append((task, reading, "all", "preflight_sha256", frozen, digest,
                            "pass" if frozen == digest else "fail"))
    write("cases.csv", rc.FIELDS, cases)
    write("posthoc.csv", ["task", "reading", "sample", "quantity", "recorded", "recount", "result"], posthoc)
    print(len(cases), "differing lines;", sum(r[-1] == "fail" for r in posthoc), "post hoc failures of", len(posthoc))


if __name__ == "__main__":
    main()
