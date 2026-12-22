"""T930. Do v101's sh and rare shape splits stay with the word? Plan: results/t930/plan.md.

Usage: t930_forms.py DL OUTDIR fixture|natural|gate|score
Only score joins the real shape labels to word types. The gate uses the labels' totals per stratum.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t788_forms as f  # noqa: E402
import t881_order as o  # noqa: E402

TABLES = Path(__file__).resolve().parents[1] / "results/t442/t442b_tables.json"
GC_SHA = "b09570cb6c99"
CALL, UNDECIDED, RUNS = .01, .05, 200
FAMILIES = {"sh": ("2", "35%+!"), "o": ("o", "A"), "y": ("9", "("), "r": ("y", "xY")}
QUESTIONS = {"sh": ("sh",), "rare": ("o", "y", "r")}
FILED = {"sh": {"informative": 2499, "types": 37, "covered": 1694, "share": .274},
         "o": {"informative": 13948, "types": 223, "covered": 9614, "share": .022},
         "y": {"informative": 12379, "types": 234, "covered": 8917, "share": .024},
         "r": {"informative": 4051, "types": 65, "covered": 2915, "share": .021}}
ARMS = (("word preference", "word", .75, ">=", 160), ("none", None, 0, "<=", 16),
        ("local copying", "page_word", 1, "<=", 16), ("line drift", "line", 1, "<=", 16))
PAIRS = (("t", "c"), ("i", "b"), ("e", "o"))


def seeded(label):
    return f.generator(Random(f"930:{label}"))


def load(lines, table, main, minor, width=1):
    """T788's loader with any set of main codes and `width` glyphs of context each side."""
    quires, rows, page, quire = [], {}, None, None
    for line in lines:
        if m := f.HEADER.match(line):
            page, quire = m[1], m[2]
            if quire not in quires:
                quires.append(quire)
            continue
        if not (m := f.LOCUS.match(line)):
            continue
        loc, text = m[1], re.sub(r"<!.*?>", "", m[2])
        first = int("<%>" in text)
        text = re.sub(r"<[%$~]>", "", text).replace("<->", ".")
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        words = [w for w in re.split(r"[.,\s]+", re.sub(r"[{}']", "", text)) if w]
        for i, w in enumerate(words):
            chars = re.findall(r"@\d+;|.", w)
            eva = [table.get(c, "?") for c in chars]
            if any("?" in e for e in eva):
                continue
            word, pos = "".join(eva).lower(), 0
            place = 0 if i == 0 else 2 if i == len(words) - 1 else 1
            for c, e in zip(chars, eva):
                if c in main or c in minor:
                    prev = ("^" + word[:pos])[-width:]
                    nxt = (word[pos + len(e):] + "$")[:width]
                    rows[loc, word, prev, nxt] = {
                        "page": page, "quire": quire, "line": loc, "word": word,
                        "stratum": (page, prev, nxt, place, first), "label": int(c in minor)}
                pos += len(e)
    return list(rows.values()), quires


def units(d):
    return {"informative": len(d.y), "types": len(d.types), "covered": sum(len(i) for i in d.idx),
            "share": round(float(d.y.mean()), 3)}


def real(dl):
    data = dl / "ivtff/GC2a-n.txt"
    digest = hashlib.sha256(data.read_bytes()).hexdigest()
    f.check(digest.startswith(GC_SHA), f"GC2a hash {digest}")
    lines = data.read_text(encoding="latin-1").splitlines()
    table = json.loads(TABLES.read_text())["GC"]
    designs, raws = {}, {}
    for name, (main, minor) in FAMILIES.items():
        value = table[main]
        f.check({c for c, v in table.items() if v == value} == set(main + minor), f"{name} codes")
        f.FORMS, f.MAIN = main + minor, main
        rows, raws[name], quires = f.load(lines, table)
        designs[name] = f.Design(rows, quires)
        f.check(units(designs[name]) == FILED[name], f"{name} units {units(designs[name])}")
    meta = {"sha256": digest, "units": {n: units(d) for n, d in designs.items()}, "raw": raws}
    return lines, table, designs, meta


def pooled(runs):
    """S and its shuffle values summed over families."""
    observed, null = sum(r[0] for r in runs), sum(r[2] for r in runs)
    return observed, float((1 + (null >= observed - 1e-9).sum()) / (len(null) + 1)), null


def measure(designs, label, keep_types=False):
    """Pooled test of one question on the real labels, with each family alone."""
    runs, zs, alone, types = [], [], {}, []
    for name, d in designs.items():
        shuffles = d.shuffles(seeded(f"{label}:{name}"))
        run = d.test(d.y, shuffles)
        runs.append(run)
        counts = [d.counts(d.y[None, d.idx[a]], a) for a in (0, 1)]
        z, ok = d.z(counts, d.moments(d.y))
        zs.append(z)
        alone[name] = summary(run, units(d))
        if keep_types:
            size = [np.diff(np.append(d.at[a], len(d.idx[a]))) for a in (0, 1)]
            types += [{"family": name, "word": w, "n": [int(size[a][j]) for a in (0, 1)],
                       "minority": [int(counts[a][0, j]) for a in (0, 1)],
                       "z": [round(float(z[a][0, k]), 3) for a in (0, 1)]}
                      for k, (j, w) in enumerate((j, w) for j, w in enumerate(d.types) if ok[j])]
    out = summary(pooled(runs))
    out["correlation"] = round(float(np.corrcoef(*(np.concatenate([z[a][0] for z in zs])
                                                   for a in (0, 1)))[0, 1]), 3)
    out["families"] = alone
    if keep_types:
        out["types"] = types
    return out


def summary(run, extra=None):
    observed, p, null = run
    out = {"S": round(observed, 3), "p": round(p, 5), "null_mean": round(float(null.mean()), 3),
           "null_sd": round(float(null.std()), 3), "null_99": round(float(np.quantile(null, .99)), 3)}
    return {**out, **(extra or {})}


def poured(dl, lines):
    """Latin words in GC's paragraph layout: (locus, page, quire, paragraph start, words)."""
    layout, page, quire = [], None, None
    for line in lines:
        if m := f.HEADER.match(line):
            page, quire = m[1], m[2]
        elif m := f.LOCUS.match(line):
            text = re.sub(r"<!.*?>", "", m[2])
            first = int("<%>" in text)
            text = re.sub(r"<[%$~]>", "", text).replace("<->", ".")
            n = len([w for w in re.split(r"[.,\s]+", text) if w])
            layout.append((m[1], page, quire, first, n))
    need = sum(x[4] for x in layout)
    words = ["".join(w) for w in o.bible(dl, "Latin", need)]
    f.check(len(words) >= need, f"Latin words {len(words)} of {need}")
    out, used = [], 0
    for loc, page, quire, first, n in layout:
        out.append((loc, page, quire, first, words[used:used + n]))
        used += n
    return out


def written_as_one(layout, main, minor, label=None):
    """Two letters written as one sign; the label says which letter, or what `label` says."""
    rows, quires = {}, []
    for loc, page, quire, first, words in layout:
        if quire not in quires:
            quires.append(quire)
        for i, raw in enumerate(words):
            word = raw.replace(minor, main)
            place = 0 if i == 0 else 2 if i == len(words) - 1 else 1
            for pos, c in enumerate(raw):
                if c in (main, minor):
                    prev = word[pos - 1] if pos else "^"
                    nxt = word[pos + 1] if pos + 1 < len(word) else "$"
                    y = label(raw, pos) if label else int(c == minor)
                    rows[loc, word, prev, nxt] = {
                        "page": page, "quire": quire, "line": loc, "word": word,
                        "stratum": (page, prev, nxt, place, first), "label": y}
    return f.Design(list(rows.values()), quires)


def write(out, name, result):
    (out / f"{name}.json").write_text(json.dumps(result, indent=1) + "\n")


def fixture(dl):
    f.fixture()
    lines, table, designs, meta = real(dl)
    for name, (main, minor) in FAMILIES.items():
        f.FORMS, f.MAIN = main + minor, main
        theirs, _, quires = f.load(lines, table)
        f.check(load(lines, table, main, minor) == (theirs, quires), f"{name}: loaders differ")
    print("width 1 gives T788's rows for every family")
    text = ["<f1r>      <! $Q=A $P=A>", "<f1r.1,@P0>       <%>oa28o.A2"]
    rows, _ = load(text, {"o": "o", "A": "o", "a": "a", "2": "sh", "8": "d"}, "o", "A", width=2)
    got = [(r["word"], r["stratum"][1:3], r["label"]) for r in rows]
    want = [("oashdo", ("^", "as"), 0), ("oashdo", ("hd", "$"), 0), ("osh", ("^", "sh"), 1)]
    f.check(got == want, f"width 2 {got}")
    print("width 2 reads two characters each side")
    d = designs["sh"]
    y = f.plant(d, seeded("fixture:plant"), "word", .75)
    shuffles = d.shuffles(seeded("fixture:shuffles"))
    one = d.test(y, shuffles)
    f.check(pooled([one])[:2] == one[:2], "pooled of one family differs from its test")
    print("pooled p of one family is its own p")


def natural(dl, out):
    lines = (dl / "ivtff/GC2a-n.txt").read_text(encoding="latin-1").splitlines()
    layout = poured(dl, lines)
    cases = [(f"{a}/{b}", written_as_one(layout, a, b), True) for a, b in PAIRS]
    cases.append(("long s by place",
                  written_as_one(layout, "s", "\u017f", lambda w, p: int(p < len(w) - 1)), False))
    results = []
    for name, d, expected in cases:
        run = d.test(d.y, d.shuffles(seeded(f"natural:{name}")))
        called = run[1] <= CALL
        results.append({"case": name, **summary(run, units(d)), "called": called,
                        "expected_call": expected})
        print(f"{name}: S {run[0]:.1f}, p {run[1]:.4f}, called {called}", flush=True)
    bible = dl / "bible/Latin.xml"
    write(out, "natural", {"cases": results,
                           "passed": all(r["called"] == r["expected_call"] for r in results),
                           "latin_sha256": hashlib.sha256(bible.read_bytes()).hexdigest()})


def gate(dl, out):
    _, _, designs, meta = real(dl)
    shuffles = {n: d.shuffles(seeded(f"gate:{n}:shuffles")) for n, d in designs.items()}
    questions = {}
    for question, names in QUESTIONS.items():
        arms = []
        for arm, group, sd, side, bar in ARMS:
            draw, called = seeded(f"gate:{question}:{arm}"), 0
            for _ in range(RUNS):
                runs = [designs[n].test(f.plant(designs[n], draw, group, sd), shuffles[n]) for n in names]
                called += pooled(runs)[1] <= CALL
            passed = called >= bar if side == ">=" else called <= bar
            arms.append({"arm": arm, "sd": sd, "called": int(called), "runs": RUNS,
                         "bar": f"{side} {bar}", "passed": bool(passed)})
            print(f"{question}, {arm}: {called}/{RUNS} (bar {side} {bar})", flush=True)
        questions[question] = {"arms": arms, "passed": all(a["passed"] for a in arms)}
    write(out, "gate", {"questions": questions, **meta})


def verdict(p):
    return "supported" if p <= CALL else "undecided" if p <= UNDECIDED else "refuted"


def score(dl, out):
    natural_ok = json.loads((out / "natural.json").read_text())["passed"]
    gates = json.loads((out / "gate.json").read_text())["questions"]
    lines, table, designs, meta = real(dl)
    questions = {}
    for question, names in QUESTIONS.items():
        if not (natural_ok and gates[question]["passed"]):
            questions[question] = {"verdict": "control-failed"}
            continue
        result = measure({n: designs[n] for n in names}, f"score:{question}", keep_types=True)
        result["verdict"] = verdict(result["p"])
        wide = {}
        for n in names:
            rows, quires = load(lines, table, *FAMILIES[n], width=2)
            wide[n] = f.Design(rows, quires)
        result["two_glyph_context"] = measure(wide, f"wide:{question}")
        questions[question] = result
        print(question, json.dumps({k: v for k, v in result.items() if k != "types"}), flush=True)
    contrasts = {}
    for label, kept, merged in (("k/t", "k", "t"), ("ch/sh", "ch", "sh")):
        main = "".join(c for c, v in table.items() if v == kept)
        minor = "".join(c for c, v in table.items() if v == merged)
        as_one = {**table, **{c: kept for c in minor}}
        rows, quires = load(lines, as_one, main, minor)
        d = f.Design(rows, quires)
        result = measure({label: d}, f"contrast:{label}")
        del result["families"]
        contrasts[label] = {**result, **units(d), "codes": [main, minor]}
        print(label, json.dumps(contrasts[label]), flush=True)
    write(out, "score", {"questions": questions, "eva_contrasts": contrasts, **meta})


def main():
    dl, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if phase == "fixture":
        return fixture(dl)
    out.mkdir(parents=True, exist_ok=True)
    {"natural": natural, "gate": gate, "score": score}[phase](dl, out)


if __name__ == "__main__":
    main()
