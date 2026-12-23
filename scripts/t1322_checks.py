"""Check the printed T638 manuscript values and distinguish literal marks from blocks."""
import csv
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1322_count as b
import t1322_review as reviewed

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def context(dl, out):
    marks, expanded, details = [], [], []
    for edition in b.FILES[:2]:
        text = (dl/(edition+"-n.txt")).read_text().splitlines()
        base, current = b.parse(text), reviewed.revise(text)
        a = {x.key for rows in current.values() for x in rows if x.mark}
        marks.append(a)
        expanded.append(a | {x.key for rows in current.values() for x in rows if x.loc.startswith("@")})
        first = b.prepare(current, a, cutoff=.7)[2]
        second = b.prepare(current, a, cutoff=.7, ref_fn=reviewed.ref)[2]
        for page in current:
            for old, new in zip(base[page], current[page], strict=True):
                for label in ("tall", "adjacent", "length"):
                    x, y = getattr(old, label), getattr(new, label)
                    if x != y:
                        details.append((edition, *new.key, new.source, label, x, y))
                k = new.key
                if k in first and k in second and k in a and first[k] != second[k]:
                    details.append((edition, *k, new.source, "short70", first[k][0], second[k][0]))
    joint = marks[0] & marks[1]
    with_blocks = expanded[0] & expanded[1]
    b.save(out/"extra_starts.csv", "page line ZL_mark IT_mark",
           [(*k, int(k in marks[0]), int(k in marks[1])) for k in sorted(with_blocks-joint)])
    b.save(out/"parse_changes.csv", "edition page line source field blind reviewed", details)
    return len(joint), len(with_blocks)


def run(dl, out):
    r = out/"review"
    refs = {s: (ROOT/"results/t638"/(s+".md")).read_text().splitlines()
            for s in ("marks", "README", "plan", "facts")}
    f717 = next(n for n, s in enumerate((ROOT/"findings.csv").read_text().splitlines(), 1)
                if s.startswith("F717,"))
    scores = {x["sample"]: x for x in read(r/"scores.csv")}
    call = read(r/"decision.csv")[0]["call"]
    rows = []

    def add(s, n, key, target, actual, deciding=False, error=None):
        src = "findings.csv" if s == "F717" else f"results/t638/{s}.md"
        text = str(target).replace("−", "-").replace(",", "").rstrip("%")
        tol = 0
        try:
            wanted = float(text)
        except ValueError:
            passed = str(actual) == text
        else:
            if error is not None:
                tol = float(error)
                digits = len(text.split(".")[-1])
                passed = abs(round(float(actual), digits)-wanted) <= tol
            elif "." in text:
                digits = len(text.split(".")[1])
                tol = f"round {digits} dp"
                passed = round(float(actual), digits) == wanted
            else:
                passed = float(actual) == wanted
        rows.append((f"{s}.{n}.{key}", target, actual, tol, int(deciding), int(passed), f"{src}:{n}"))

    def cells(s, n):
        return [x.strip() for x in refs[s][n-1].strip("|").split("|")]

    def compare(s, n, name, keys, values, deciding):
        x = scores[name].copy()
        for side in ("full", "short"):
            x[side+"_share"] = 100*int(x[side+"_g"])/int(x[side+"_n"])
        for key, value in zip(keys.split(), values, strict=True):
            # T638 prints the exact hypergeometric mean, with no Monte Carlo uncertainty.
            err = x.get("tol_"+key) if key in ("low", "high", "p") else None
            add(s, n, name+"."+key, value, x[key], deciding, err)

    base = "full_g full_n full_share short_g short_n short_share D low high p "
    for s, numbers in (("marks", [7, *range(16, 22), 8, *range(22, 28), 33, 34, 35]),
                       ("README", [9, 10])):
        names = list(scores) if s == "marks" else list(b.FILES[:2])
        for n, name in zip(numbers, names, strict=True):
            line = cells(s, n)
            values = re.findall(r"\d+(?:\.\d+)?%?", " ".join(line[1:3]))
            values.extend([line[3], *line[4].split(" to "), *line[5:]])
            compare(s, n, name, base+("mean call" if s == "marks" else "call"),
                    values, name in b.FILES[:2])
    means = read(r/"sample_means.csv")
    numbers = [7, *range(16, 22), 8, *range(22, 28), 33, 34, 35]
    for n, name, x in zip(numbers, scores, means, strict=True):
        add("marks", n, name+".simulated_mean", cells("marks", n)[6], x["simulated"],
            name in b.FILES[:2], x["tol_mean"])
    max_error = max(abs(float(x["p"])-float(x["exact"])) for x in scores.values())
    add("README", 83, "exact_tail_check", "within .02", "within .02" if max_error <= .02 else "outside")
    for source, n in (("marks", 10), ("README", 3), ("F717", f717)):
        add(source, n, "joint", "undecided", call, True)
    compare("F717", f717, "ZL3b", base,
            [96, 103, "93.2%", 319, 372, "85.8%", "+.075", "+.007", "+.140", ".079"], True)
    compare("F717", f717, "IT2a", "full_g full_n short_g short_n D",
            [105, 136, 319, 373, "-.083"], True)
    for i, x in enumerate(read(r/"facts.csv"), 5):
        for key, value in zip(b.FACTS.split(), cells("facts", i)[1:], strict=True):
            add("facts", i, key, value, x[key])
    for i, x in enumerate(read(r/"matrix.csv"), 45):
        actual = [x["lines"], x["marked"], 100*int(x["marked"])/int(x["lines"])]
        reported = re.findall(r"\d+(?:\.\d+)?", " ".join(cells("marks", i)[3:]))
        for k, v, w in zip(("lines", "marked", "percent"), reported, actual, strict=True):
            add("marks", i, k, v, w)
    for i, x in enumerate(read(r/"agreement.csv"), 39):
        actual = [x["lines"], x["gallows"], 100*int(x["gallows"])/int(x["lines"]),
                  x["full"], x["full_gallows"]]
        reported = re.findall(r"\d+(?:\.\d+)?", " ".join(cells("marks", i)[1:]))
        for k, v, w in zip(("lines", "gallows", "share", "full", "full_gallows"),
                           reported, actual, strict=True):
            add("marks", i, k, v, w)
    matrix = read(r/"matrix.csv")
    for i, label in ((2, "gallows"), (3, "other")):
        for k in ("marked", "lines"):
            add("README", 65, label+"."+k, [[96, 389], [7, 2831]][i-2][k == "lines"], matrix[i][k])
    quick = read(r/"quick.csv")[1]
    for s, n in (("plan", 4), ("README", 80)):
        for k, count in zip(("usual_m", "marked", "usual_u", "unmarked"), (619, 740, 302, 3390)):
            add(s, n, k, count, quick[k])
    add("README", 80, "rare_benches", 12, quick["rare_m"])
    literal, expanded = context(dl, out)
    add("plan", 93, "literal_overlap", 729, literal)
    add("plan", 93, "including_blocks", 729, expanded)
    assert literal == int(read(r/"decision.csv")[0]["overlap"])
    assert len(set(v[0] for v in rows)) == len(rows)
    b.save(out/"checks.csv", "name T638 recount tolerance deciding pass source", rows)
    failed = [row for row in rows if not row[5]]
    print(len(rows), "checks", sum(row[4] for row in rows), "deciding", failed)
    print("refuted" if any(row[4] for row in failed) else "supported")
    print("largest exact tail deviation", max(abs(float(x["p"])-float(x["exact"])) for x in scores.values()))


if __name__ == "__main__":
    b.cli(run)
