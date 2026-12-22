"""T800. Are B paragraph ends padded with words copied from the line above? Plan: results/t800/plan.md.

Usage: t800_padding.py IVTFF_DIR TIMM OUTDIR fixture|gate|score|report
Only score looks for a word in the line above it. The gate draws every outcome from chance rates.
"""
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from random import Random

import numpy as np

SEED, RUNS, ALPHA = 800, 200, .05
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
UNITS = {"ZL": (414, 331), "IT": (407, 327)}  # paragraphs, last lines long enough for B
HEADER = re.compile(r"<(f\w+)>\s+<!(.*?)>")
LOCUS = re.compile(r"<(f\w+)\.\w+,[@+*=&~/!]P\w?>\s*(.*)")


def check(ok, message):
    if not ok:
        sys.exit(f"check failed: {message}")


def split(text):
    """The words of one locus, each a tuple of glyph units."""
    text = re.sub(r"<[%$~]>", "", re.sub(r"<!.*?>", "", text)).replace("<->", ".")
    text = re.sub(r"[{}']", "", re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text))
    return [tuple(re.findall(r"@\d+;|ch|sh|.", w)) for w in re.split(r"[.,\s]+", text) if w]


def near(a, b):
    """True when the words are at most one edit apart."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return a[i + (len(a) >= len(b)):] == b[i + (len(b) >= len(a)):]


def pages_of_ivtff(lines):
    pages = {}
    for line in lines:
        if m := HEADER.match(line):
            pages[m[1]] = {"meta": dict(re.findall(r"\$(\w)=(\w)", m[2])), "rows": []}
        elif m := LOCUS.match(line):
            pages[m[1]]["rows"].append((split(m[2]), "<%>" in m[2], "<$>" in m[2]))
    return pages


def pages_of_timm(lines):
    """Timm's lines as 29-line pages; a paragraph ends at a line under 53 characters."""
    pages, start = {}, True
    kept = [[w for w in line.split() if w.isalpha()] for line in lines if not line.startswith("#")]
    for i, words in enumerate(kept):
        page = pages.setdefault(f"t{i // 29}", {"meta": {"I": "T", "L": "B"}, "rows": []})
        end = len(" ".join(words)) < 53
        page["rows"].append((split(".".join(words)), start, end))
        start = end
    return pages


def paragraphs(pages):
    """Complete paragraphs of 3 or more lines. Lines 2 onward carry units with their chance rate."""
    out = []
    for name, page in pages.items():
        rows, current = page["rows"], None
        for n, (_, first, last) in enumerate(rows):
            if first:
                current = [n]
            elif current:
                current.append(n)
            if not (current and last):
                continue
            done, current = current, None
            if len(done) < 3:
                continue
            lines = []
            for depth, k in enumerate(done[1:], 2):
                others = [{w for w in rows[j][0] if "?" not in w} for j in range(len(rows)) if j not in (k, k - 1)]
                if len(others) < 3:
                    continue
                units = [(pos, sum(any(near(w, v) for v in o) for o in others) / len(others), w)
                         for pos, w in enumerate(rows[k][0][1:], 2) if "?" not in w]
                if units:
                    above = [w for w in rows[k - 1][0] if "?" not in w]
                    lines.append({"depth": depth, "last": k == done[-1], "units": units, "above": above})
            if sum(l["last"] for l in lines) == 1 and len(lines) > 1:
                out.append({"page": name, "language": page["meta"].get("L"),
                            "section": page["meta"].get("I"), "lines": lines})
    return out


class Design:
    """The layout of one text's units, and the two statistics for any vector of outcomes."""

    def __init__(self, paras):
        lines = [(i, l) for i, p in enumerate(paras) for l in p["lines"]]
        sections, pages = {}, {}
        self.para = np.array([i for i, _ in lines])
        self.last = np.array([l["last"] for _, l in lines])
        self.depth = np.array([l["depth"] for _, l in lines])
        self.words = np.array([len(l["units"]) for _, l in lines])
        self.lines = [l for _, l in lines]
        self.line = np.repeat(np.arange(len(lines)), self.words)
        index = np.concatenate([np.arange(n) for n in self.words])
        self.pos = np.array([min(u[0], 9) for _, l in lines for u in l["units"]])
        self.base = np.array([u[1] for _, l in lines for u in l["units"]])
        section = np.repeat([sections.setdefault(paras[i]["section"], len(sections)) for i, _ in lines], self.words)
        self.page = np.repeat([pages.setdefault(paras[i]["page"], len(pages)) for i, _ in lines], self.words)
        self.tail = self.words[self.line] - 1 - index
        self.late = self.tail < self.words[self.line] // 2
        self.final = self.last[self.line]
        cell = np.unique(section * 100 + self.pos, return_inverse=True)[1]
        columns = [cell == c for c in range(cell.max() + 1)]
        columns += [self.depth[self.line] == d for d in (2, 3, 4)]
        columns += [self.tail == t for t in (0, 1, 2)] + [self.late]
        self.x = np.array(columns, float).T
        self.solve = np.linalg.pinv(self.x[~self.final])
        self.unfitted = int((~np.isin(cell[self.final], cell[~self.final])).sum())
        half = self.words // 2
        self.weight = np.where(self.late, 1 / np.maximum(half, 1)[self.line],
                               -1 / np.maximum(self.words - half, 1)[self.line])
        self.long = self.words >= 4
        self.size = np.bincount(self.para)

    def test(self, match):
        e = match - self.base
        r = e - self.x @ (self.solve @ e[~self.final])
        total = np.bincount(self.line, r, len(self.words))
        rate = np.bincount(self.para, total) / np.bincount(self.para, self.words)
        u = total - self.words * rate[self.para]
        spread = math.sqrt((np.bincount(self.para, u * u) / self.size).sum())
        count = self.words[self.last].sum()
        a = self.result(u[self.last].sum() / count, spread / count)
        d = np.bincount(self.line, self.weight * r, len(self.words))
        x, y = d[self.long & self.last], d[self.long & ~self.last]
        b = self.result(x.mean() - y.mean(), math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)))
        return {"A": a, "B": b}

    @staticmethod
    def result(effect, se):
        z = effect / se if se else 0.0
        return {"effect": float(effect), "se": float(se), "z": float(z), "p": .5 * math.erfc(z / math.sqrt(2))}

    def matches(self):
        """Whether each unit is within one edit of a word on the line above it."""
        return np.array([any(near(u[2], v) for v in l["above"]) for l in self.lines for u in l["units"]], float)

    def counts(self):
        return {"paragraphs": len(self.size), "last_lines": int(self.last.sum()),
                "last_lines_in_B_test": int((self.long & self.last).sum()),
                "other_lines_in_B_test": int((self.long & ~self.last).sum()),
                "words_last": int(self.final.sum()), "words_other": int((~self.final).sum()),
                "last_words_in_unfitted_cells": self.unfitted}


def arms(d):
    """Arm name, each unit's planted share of chance misses turned into copies, counted test, side and bar."""
    n = d.words[d.line] + 1  # words on the line
    share = np.bincount(d.page, d.final) / np.bincount(d.page)
    many = (share > np.median(share))[d.page]
    size = (d.size[d.para] + 1)[d.line]  # lines in the paragraph
    end = d.late & d.final
    tie = ("AB", "<=", 20)
    return (("end plant .10 over echo .10", 1 - .9 * (1 - .10 * end), "B", ">=", 150),
            ("short lines, linear", np.clip(.02 * (11 - n), 0, 1), *tie),
            ("short lines, 7 words or fewer", .10 * (n <= 7), *tie),
            ("pages with many last lines", .10 * many, *tie),
            ("short paragraphs", .4 / size, *tie),
            ("deeper lines", np.clip(.015 * d.depth[d.line], 0, .3), *tie),
            ("later positions", .02 * d.pos, *tie),
            ("every line's last two words", .10 * (d.tail < 2), *tie),
            ("every line's second half", .10 * d.late, *tie),
            ("no copying", 0 * end, None, None, None),
            ("whole-line plant .05", .05 * d.final, None, None, None))


def gate_of(d):
    rng = np.random.default_rng(Random(SEED).getrandbits(64))
    out = []
    for name, q, counted, side, bar in arms(d):
        p = d.base + q * (1 - d.base)
        hits, effect = {"A": 0, "B": 0, "AB": 0}, {"A": 0., "B": 0.}
        for _ in range(RUNS):
            res = d.test((rng.random(len(p)) < p).astype(float))
            called = {s: res[s]["p"] <= ALPHA for s in "AB"}
            for s in "AB":
                hits[s] += called[s]
                effect[s] += res[s]["effect"] / RUNS
            hits["AB"] += called["A"] and called["B"]
        arm = {"arm": name} | hits | {"mean_effect": {s: round(v, 5) for s, v in effect.items()}}
        if counted:
            arm |= {"counted": counted, "bar": f"{side} {bar}",
                    "passed": hits[counted] >= bar if side == ">=" else hits[counted] <= bar}
        print(f"  {name}: A {hits['A']}, B {hits['B']}, both {hits['AB']}" +
              (f" ({counted} {side} {bar}: {'pass' if arm['passed'] else 'FAIL'})" if counted else ""), flush=True)
        out.append(arm)
    return {"arms": out, "passed": all(a.get("passed", True) for a in out)}


def designs(ivtff, timm):
    out, meta = {}, {}
    for key, name in FILES.items():
        raw = (ivtff / name).read_bytes()
        paras = paragraphs(pages_of_ivtff(raw.decode("latin-1").splitlines()))
        out[key] = Design([p for p in paras if p["language"] == "B"])
        counts = out[key].counts()
        check((counts["paragraphs"], counts["last_lines_in_B_test"]) == UNITS[key], f"{key} units {counts}")
        meta[key] = {"file": name, "sha256": hashlib.sha256(raw).hexdigest(), **counts}
    raw = timm.read_bytes()
    out["Timm"] = Design(paragraphs(pages_of_timm(raw.decode().splitlines())))
    meta["Timm"] = {"file": timm.name, "sha256": hashlib.sha256(raw).hexdigest(), **out["Timm"].counts()}
    return out, meta


def gate(ivtff, timm, out):
    data, meta = designs(ivtff, timm)
    result = {"inputs": meta, "files": {}}
    for key in FILES:
        print(key)
        result["files"][key] = gate_of(data[key])
    result["passed"] = all(f["passed"] for f in result["files"].values())
    (out / "gate.json").write_text(json.dumps(result, indent=1) + "\n")
    print(f"gate passed: {result['passed']}")


def score(ivtff, timm, out):
    check(json.loads((out / "gate.json").read_text())["passed"], "gate not passed: untestable")
    data, meta = designs(ivtff, timm)
    result = {"inputs": meta, "scores": {}}
    for key, d in data.items():
        match = d.matches()
        rates = {name: {"match": float(match[rows].mean()), "chance": float(d.base[rows].mean())}
                 for name, rows in (("last", d.final), ("other", ~d.final))}
        result["scores"][key] = d.test(match) | {"rates": rates}
    called = {k: {s: result["scores"][k][s]["p"] <= ALPHA for s in "AB"} for k in FILES}
    result["verdict"] = ("supported" if all(c["A"] and c["B"] for c in called.values())
                         else "refuted" if not any(c["B"] for c in called.values()) else "undecided")
    print(json.dumps(result["scores"]))
    print(f"verdict: {result['verdict']}")
    (out / "score.json").write_text(json.dumps(result, indent=1) + "\n")


def fixture():
    w = lambda s: split(s)[0]
    cases = (("daiin", "daiin", True), ("daiin", "dain", True), ("daiin", "kaiin", True), ("aiin", "daiin", True),
             ("chedy", "shedy", True), ("chedy", "edy", True), ("@221;ol", "ol", True), ("@221;ol", "aol", True),
             ("daiin", "kain", False), ("chedy", "chdey", False), ("ol", "okol", False), ("chol", "dy", False))
    for a, b, want in cases:
        check(near(w(a), w(b)) == want == near(w(b), w(a)), f"near {a} {b}")
    print(f"one-edit matching: {len(cases)} cases")
    check(split("<%>ab<!x>,[ch:s]o<->{ith}'y.?a<$>") == [("a", "b"), ("ch", "o"), ("i", "t", "h", "y"), ("?", "a")],
          "split")

    lines = ["<f1r>      <! $I=S $L=B>", "<f1r.1,@P0>       <%>aaaaa.bbbbb", "<f1r.2,+P0>       kkkkk.ccccc.d?ddd",
             "<f1r.3,+P0>       eeeee.ccccc<$>", "<f1r.4,*P0>       <%>ccccc.fffff", "<f1r.5,+P0>       ggggg.ccccc"]
    (para,) = paragraphs(pages_of_ivtff(lines))
    got = [(l["depth"], l["last"], [u[:2] for u in l["units"]], len(l["above"])) for l in para["lines"]]
    want = [(2, False, [(2, 1.0)], 2), (3, True, [(2, 2 / 3)], 2)]
    check(got == want and list(Design([para]).matches()) == [0, 1], f"loader {got}")
    print("loader, chance rate and match read a hand-worked page")

    rng = Random(SEED)
    glyphs = "abdefgiklmnopqrtxyz"
    fresh = lambda: "".join(rng.choice(glyphs) for _ in range(7))

    def text(copied):
        out = []
        for page in range(1, 41):
            out.append(f"<f{page}r>      <! $I=S $L=B>")
            n = 0
            for _ in range(4):
                above = []
                for depth in range(1, 5):
                    words = [fresh() for _ in range(6 if depth == 4 else 10)]
                    if copied == "end" and depth == 4:
                        words[-2:] = above[-2:]
                    n += 1
                    out.append(f"<f{page}r.{n},+P0>  {'<%>' if depth == 1 else ''}{'.'.join(words)}"
                               f"{'<$>' if depth == 4 else ''}")
                    above = words
        return Design(paragraphs(pages_of_ivtff(out)))

    planted, clean = text("end"), text("none")
    res = planted.test(planted.matches())
    check(res["A"]["z"] > 5 and res["B"]["z"] > 5, f"known end plant {res}")
    print(f"known end plant: A z {res['A']['z']:.1f}, B z {res['B']['z']:.1f}, "
          f"B effect {res['B']['effect']:.3f} with both late words copied")
    check(abs(res["B"]["effect"] - 1) < .02, f"B effect {res['B']['effect']}")
    check(clean.matches().sum() == 0 and abs(clean.test(clean.matches())["A"]["effect"]) < .01,
          "a text with nothing copied")
    print("a text with nothing copied gives no match and no effect")


def report(out):
    g, s = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "score"))
    text = ["# T800 tables", "", "## Units", "",
            "| Text | Paragraphs | Last lines in B | Other lines in B | Words on last lines | On other lines |",
            "|---|---:|---:|---:|---:|---:|"]
    text += [f"| {k} | {v['paragraphs']:,} | {v['last_lines_in_B_test']:,} | {v['other_lines_in_B_test']:,} | "
             f"{v['words_last']:,} | {v['words_other']:,} |" for k, v in s["inputs"].items()]
    text += ["", "## Gate", "", "| Arm | ZL A | ZL B | ZL both | IT2a A | IT2a B | IT2a both | Bar |",
             "|---|---:|---:|---:|---:|---:|---:|---|"]
    for z, i in zip(g["files"]["ZL"]["arms"], g["files"]["IT"]["arms"]):
        bar = f"{'B' if z['counted'] == 'B' else 'both'} {z['bar']}" if "bar" in z else "beside"
        text.append(f"| {z['arm']} | {z['A']} | {z['B']} | {z['AB']} | {i['A']} | {i['B']} | {i['AB']} | {bar} |")
    text += ["", "Counts are of 200 runs.", "", "## Score", "",
             "| Text | A effect (points) | A p | B effect (points) | B p | Match, last lines | Chance | "
             "Match, other lines | Chance |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, v in s["scores"].items():
        a, b, r = v["A"], v["B"], v["rates"]
        text.append(f"| {k} | {100 * a['effect']:+.1f} | {a['p']:.3f} | {100 * b['effect']:+.1f} | {b['p']:.3f} | "
                    f"{100 * r['last']['match']:.1f}% | {100 * r['last']['chance']:.1f}% | "
                    f"{100 * r['other']['match']:.1f}% | {100 * r['other']['chance']:.1f}% |")
    text += ["", f"Verdict: **{s['verdict']}**. Timm is not part of it."]
    (out / "t800.md").write_text("\n".join(text) + "\n")


def main():
    ivtff, timm, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if phase == "fixture":
        return fixture()
    if phase == "report":
        return report(out)
    {"gate": gate, "score": score}[phase](ivtff, timm, out)


if __name__ == "__main__":
    main()
