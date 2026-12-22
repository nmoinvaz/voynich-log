"""Recount T874 and T876 from the transcriptions and compare with their score.csv."""

import csv
import hashlib
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "t878"
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
TASKS = {"t874": (4, 1), "t876": (5, 2)}  # minimum words, final words removed
PAGE = re.compile(r"^<(f[^.>]+)>\s*<!(.*)>")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),.P.>\s*(.*)$")
FIELDS = ["task", "check", "reading", "sample", "quantity", "recorded", "recount", "result", "where"]


def ab_pages(path):
    pages = set()
    for line in path.read_text(encoding="ascii").splitlines():
        m = PAGE.match(line)
        if m and re.search(r"\$L=[AB]", m.group(2)):
            pages.add(m.group(1))
    return pages


def words_of(text):
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def read_lines(path, pages):
    lines = {}
    for raw in path.read_text(encoding="ascii").splitlines():
        m = LOCUS.match(raw)
        if not m or m.group(1) not in pages:
            continue
        key = (m.group(1), int(m.group(2)))
        assert key not in lines and not m.group(3).endswith("/"), key
        text = m.group(3)
        marked = "," in text or "<->" in text or "<~>" in text
        lines[key] = (words_of(text), marked)
    return lines


def population(lines, minimum, drop):
    """Yield (key, word count, interior flags, marked) for each eligible line."""
    for key in sorted(lines):
        words, marked = lines[key]
        if len(words) < minimum or not all(re.fullmatch("[a-z]+", w) for w in words):
            continue
        yield key, len(words), [w.endswith("m") for w in words[1:-drop]], marked


def upper_tail(margins, x):
    dist, denom = [1], 1
    for n, k in margins:
        if k == 0:
            continue
        new = [0] * (len(dist) + 1)
        for i, weight in enumerate(dist):
            new[i] += weight * (n - k)
            new[i + 1] += weight * k
        dist, denom = new, denom * n
    return Fraction(sum(dist[x:]), denom)


def count(rows):
    margins = [(len(flags), sum(flags)) for _, _, flags, _ in rows]
    x = sum(flags[-1] for _, _, flags, _ in rows)
    interior_m = sum(k for _, k in margins)
    return {
        "lines": len(rows),
        "X": x,
        "interior_m": interior_m,
        "earlier_m": interior_m - x,
        "earlier_slots": sum(n - 1 for n, _ in margins),
        "expected_X": float(sum(Fraction(k, n) for n, k in margins)),
        "upper_p": float(upper_tail(margins, x)),
    }


def recorded_scores(task):
    path = ROOT / "results" / task / "score.csv"
    out = {}
    with path.open(newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle), start=2):
            out[row["reading"], row["sample"]] = (row, f"results/{task}/score.csv:{number}")
    return out


def main():
    data = Path(sys.argv[1])
    pages = ab_pages(data / FILES["ZL3b"])
    lines = {reading: read_lines(data / name, pages) for reading, name in FILES.items()}
    out = []

    def add(task, check, reading, sample, quantity, recorded, recount, result, where):
        out.append(dict(zip(FIELDS, [task, check, reading, sample, quantity, recorded, recount, result, where])))

    for task, (minimum, drop) in TASKS.items():
        scores = recorded_scores(task)
        for reading in FILES:
            rows = list(population(lines[reading], minimum, drop))
            for sample in ("all", "clean"):
                got = count([r for r in rows if sample == "all" or not r[3]])
                row, where = scores[reading, sample]
                for quantity in ("lines", "X", "earlier_m", "earlier_slots"):
                    ok = int(row[quantity]) == got[quantity]
                    add(task, 1, reading, sample, quantity, row[quantity], got[quantity], "pass" if ok else "fail", where)
                recorded_m = int(row["X"]) + int(row["earlier_m"])
                add(task, 1, reading, sample, "interior_m", recorded_m, got["interior_m"],
                    "pass" if recorded_m == got["interior_m"] else "fail", where)
                for quantity in ("expected_X", "upper_p"):
                    ok = f"{float(row[quantity]):.2e}" == f"{got[quantity]:.2e}"
                    add(task, 2, reading, sample, quantity, row[quantity], f"{got[quantity]:.10g}",
                        "pass" if ok else "fail", where)
            tuples = [(key, 1, length - drop, sum(flags)) for key, length, flags, _ in rows]
            digest = hashlib.sha256(repr(tuples).encode()).hexdigest()
            plan = ROOT / "results" / task / "plan.md"
            where = next((f"results/{task}/plan.md:{i}" for i, t in enumerate(plan.read_text().splitlines(), 1)
                          if t.startswith(f"| {reading} |")), "")
            frozen = plan.read_text().splitlines()[int(where.rsplit(":", 1)[1]) - 1].split("|")[4].strip()
            add(task, "hash", reading, "all", "preflight_sha256", frozen, digest,
                "info-match" if frozen == digest else "info-differ", where)

    review = OUT / "code_review.csv"
    if review.exists():
        with review.open(newline="") as handle:
            out.extend(csv.DictReader(handle))

    with (OUT / "checks.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    for row in out:
        if row["result"] not in ("pass", "info-match"):
            print(*row.values())
    print(len(out), "rows")


if __name__ == "__main__":
    main()
