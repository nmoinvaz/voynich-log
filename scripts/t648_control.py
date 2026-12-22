"""Write a copy of STRUCTURE.md with ten made-up errors for the T648 control.

usage: t648_control.py REPO OUT_COPY OUT_KEY

The pool holds every place in scope where a pattern below matches, outside the spans that
control/corrections_used.csv, the first-pass corrections, already rewrites. Nothing about the draw is printed.
"""
import csv
import random
import re
import sys

SEED = 257648
KINDS = ["number"] * 3 + ["verdict"] * 2 + ["correction"] * 2 + ["citation"] * 3

VERDICT = [
    (r" \(exploratory\)", ""), (r", exploratory(?=[),;])", ""), (r"\bexploratory: ", ""), (r"; exploratory(?=[),;])", ""),
    (r"\(exploratory, ", "("), (r"\bundecided\b", "supported"), (r"\bcontrol-failed\b", "refuted"),
    (r"\bis unlikely\b", "is ruled out"), (r"\ba little more than chance\b", "far more than chance"),
    (r"\bbarely (fixe[sd]|depend)\b", r"never \1"), (r"\bmay be\b", "is"), (r"\bcan't be tested\b", "is excluded"),
    (r"\bcannot pick\b", "picks"), (r"\bmostly\b", "always"), (r"\bat most slight\b", "absent"),
    (r"\babout as often as chance\b", "exactly as often as chance"), (r"\(descriptive\b", "(tested"),
]
CAVEAT = r"exploratory|undecided|fail|not excluded|corrected|correction|can't|cannot|lacks|not pinned|few quires|only|mostly|though|but|not proof|Without|descriptive|open"
CLAUSE = re.compile(r"(?:, (?:but|though|so|yet)|;|:) [^.;|()]*?(?=[.;|]| \()|(?<=[.)] )[A-Z][^.|]*\.(?= )| \([^()|]*\)")
NUMBER = re.compile(r"(?<![\w.,/–-])(\d*\.\d+|\d{1,3})(?=%|[ ,;)/]|\.(?!\d))")


def pool(text, end, blocked, known):
    out = {k: [] for k in ("number", "verdict", "correction", "citation")}

    def add(kind, a, b, new):
        if b <= end and not any(a < y and b > x for x, y in blocked):
            out[kind].append((a, b, new))

    pos = 0
    for line in text[:end].split("\n"):
        cited = re.search(r"\b[TF]\d{3}", line) or (line.startswith("| ") and re.search(r"\d", line))
        if cited and not line.startswith(("#", "!", "Updated")):
            for m in NUMBER.finditer(line):
                if not re.search(r"\b[TF]\d*$", line[:m.start(1)]) and not re.match(r"\| \d+ ", line[max(0, m.start(1) - 2):m.end() + 1]):
                    add("number", pos + m.start(1), pos + m.end(1), None)
            for pat, new in VERDICT:
                for m in re.finditer(pat, line):
                    add("verdict", pos + m.start(), pos + m.end(), m.expand(new))
            for m in CLAUSE.finditer(line):
                if re.search(CAVEAT, m.group()) and len(m.group()) > 12:
                    add("correction", pos + m.start(), pos + m.end(), "")
            for m in re.finditer(r"\b([TF])(\d{3})(?!\d)", line):
                add("citation", pos + m.start(), pos + m.end(), None)
        pos += len(line) + 1
    return out


def change(rng, kind, old, new, known):
    if kind == "number":
        dec = len(old.split(".")[1]) if "." in old else 0
        value = float(old)
        while True:
            v = value * rng.choice([0.5, 0.6, 0.7, 1.4, 1.6, 2.0]) if value else rng.choice([2, 5, 9])
            s = f"{v:.{dec}f}"
            s = s[1:] if old.startswith(".") and s.startswith("0.") else s
            if s != old and abs(float(s) - value) >= 2 * 10 ** -dec:
                return s
            if not dec and value < 4:
                return str(int(value) + 3)
    if kind == "citation":
        if rng.random() < 0.3:
            return f"{old[0]}{rng.randint(800, 989)}"
        return rng.choice([x for x in known if x[0] == old[0] and x != old])
    return new


def main():
    repo, out_copy, out_key = sys.argv[1:4]
    text = open(f"{repo}/STRUCTURE.md", encoding="utf-8").read()
    end = text.index("\n## Changelog")
    blocked = []
    for r in csv.DictReader(open(f"{repo}/results/t648/control/corrections_used.csv", encoding="utf-8")):
        a = text.index(r["old text"])
        blocked.append((a, a + len(r["old text"])))
    known = [r["id"] for f in ("findings", "tasks") for r in csv.DictReader(open(f"{repo}/{f}.csv", encoding="utf-8")) if re.fullmatch(r"[TF]\d{3}", r["id"])]
    places = pool(text, end, blocked, known)
    rng = random.Random(SEED)
    chosen, lines = [], {}
    for kind in KINDS:
        while True:
            a, b, new = rng.choice(places[kind])
            line = text.count("\n", 0, a) + 1
            if lines.get(line, 0) < 2 and all(b + 80 < x or a > y + 80 for x, y, *_ in chosen):
                break
        lines[line] = lines.get(line, 0) + 1
        chosen.append((a, b, change(rng, kind, text[a:b], new, known), kind, line))
    for a, b, new, *_ in sorted(chosen, reverse=True):
        text = text[:a] + new + text[b:]
    open(out_copy, "w", encoding="utf-8").write(text)
    with open(out_key, "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["line", "kind", "old", "new", "context"])
        orig = open(f"{repo}/STRUCTURE.md", encoding="utf-8").read()
        for a, b, new, kind, line in sorted(chosen):
            w.writerow([line, kind, orig[a:b], new, orig[max(0, a - 60):b + 40].replace("\n", " ")])
    print("pool", {k: len(v) for k, v in places.items()}, "written")


main()
