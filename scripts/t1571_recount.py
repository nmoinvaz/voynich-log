"""T1571: T117 under the reviewed code's unstated steps, and under the row's `|` barlines.
Usage: t1571_recount.py CHANT_CSV OUTDIR"""
import csv, json, math, random, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1571_blind import below_normal, expected_mi  # noqa: E402

SEEDS = 200
SRC = "dl/cantus/csv/chant.csv"
RANK = {"": 0, "bar": 1, "sys": 2, "page": 3, "gap": 4}
MARK = {"77": "page", "7": "sys", "3": "bar", "4": "bar", "5": "bar", "6": "gap"}
LOGGED = {"chants": 14407, "bar_pairs": 11069, "staff_pairs": 16790,
          "lyrics bar": 132, "melody bar": 69, "lyrics staff": 83, "melody staff": 82}
# one toggle per unstated step
BASE = {"braces": "drop", "minwords": 8, "hyphen": "join", "midword": "split", "stack": "strongest"}


def rows(path):
    csv.field_size_limit(10**8)
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        head = next(reader)
        v, t = head.index("volpiano"), head.index("full_text_manuscript")
        line = reader.line_num
        for row in reader:
            start, line = line + 1, reader.line_num
            if row[v] and row[t]:
                yield start, row[t], row[v]


def text_words(text, o):
    """Words, and the word indices followed by a `|`."""
    text = text.lower()
    if o["braces"] == "drop":
        text = re.sub(r"\{[^}]*\}", " ", text)
    words, bars = [], set()
    for k, seg in enumerate(text.split("|")):
        if k and words:
            bars.add(len(words) - 1)
        seg = re.sub(r"[~#{}]", " ", seg)
        seg = seg.replace("-", "" if o["hyphen"] == "join" else " ")
        words += re.findall(r"[a-z]+", seg)
    return words, bars


def melody_words(vol, o):
    """[(set of marks before the word, pitch string)]."""
    vol = re.sub(r"[iIwxyzWXYZ0128]", "", re.sub(r"^1", "", vol))
    out, notes, marks = [], [], set()

    def close():
        nonlocal notes, marks
        if notes:
            out.append((marks, "".join(notes).lower()))
            notes, marks = [], set()

    for tok in re.findall(r"77|[34567]|-+|[9a-sA-S]+", vol):
        if tok in MARK:
            if o["midword"] == "split":
                close()
            marks = marks | {MARK[tok]}
        elif tok[0] == "-":
            if len(tok) >= 3:
                close()
        else:
            notes.append(tok)
    close()
    return out


def load(path, o):
    chants = []
    for line, text, vol in rows(path):
        tw, bars = text_words(text, o)
        mw = melody_words(vol, o)
        if len(tw) >= o["minwords"] and len(tw) == len(mw):
            chants.append((line, tw, bars, mw))
    return chants


def pair_sets(chants, o, reading):
    """Break and no-break pairs as ((lyric pair), (melody pair), line, word index)."""
    out = {"none": [], "bar": [], "staff": []}
    for line, tw, bars, mw in chants:
        for i in range(len(tw) - 1):
            marks = mw[i + 1][0]
            top = max(marks, key=RANK.get, default="")
            pair = ((tw[i][-1], tw[i + 1][0]), (mw[i][1][-1], mw[i + 1][1][0]), line, i)
            if reading == "code":
                bar = top == "bar" if o["stack"] == "strongest" else "bar" in marks
                staff = top == "sys" if o["stack"] == "strongest" else "sys" in marks
                none = top == ""
            else:  # the row's `|`
                bar = i in bars and (top in ("", "bar") or reading == "stated-any")
                staff = top == "sys"
                none = i not in bars and (top == "" or (reading == "stated-any" and top == "bar"))
            if bar:
                out["bar"].append(pair)
            if staff:
                out["staff"].append(pair)
            if none:
                out["none"].append(pair)
    return out


def mi(pairs):
    n = len(pairs)
    a, b, ab = Counter(x for x, _ in pairs), Counter(y for _, y in pairs), Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def shuffled_excess(pairs, seeds):
    first = [a for a, _ in pairs]
    base = 0
    for s in seeds:
        second = [b for _, b in pairs]
        random.Random(s).shuffle(second)
        base += mi(list(zip(first, second)))
    return mi(pairs) - base / len(seeds)


def exact_excess(pairs):
    n = len(pairs)
    a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    return mi(pairs) - expected_mi(sorted(a.values()), sorted(b.values()), n)


def one_run(sets, kind, layer, sample_seed, shuffle_seeds):
    brk = [p[layer] for p in sets[kind]]
    ref = [p[layer] for p in random.Random(sample_seed).sample(sets["none"], len(brk))]
    return 100 * shuffled_excess(brk, shuffle_seeds) / shuffled_excess(ref, shuffle_seeds)


def mean_sd(xs):
    m = math.fsum(xs) / len(xs)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def measure(sets, kind, layer, exact):
    logged_draw = one_run(sets, kind, layer, 1, range(5))
    mean, sd = mean_sd([one_run(sets, kind, layer, s, range(5 * s, 5 * s + 5)) for s in range(SEEDS)])
    r = {"seed1": logged_draw, "mean": mean, "sd": sd, "pairs": len(sets[kind])}
    if exact:
        brk = exact_excess([p[layer] for p in sets[kind]])
        shares = [100 * brk / exact_excess([p[layer] for p in
                  random.Random(s).sample(sets["none"], len(sets[kind]))]) for s in range(SEEDS)]
        r["exact_mean"], r["exact_sd"] = mean_sd(shares)
    return r


def main(path, outdir):
    below_normal()
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    chants = load(path, BASE)
    result = {"chants": len(chants), "readings": {}}
    for reading in ("code", "stated", "stated-any"):
        sets = pair_sets(chants, BASE, reading)
        block = {"none_pairs": len(sets["none"])}
        for layer, name in enumerate(("lyrics", "melody")):
            for kind in ("bar", "staff"):
                block[f"{name} {kind}"] = measure(sets, kind, layer, reading != "stated-any")
                print(reading, name, kind, flush=True)
        result["readings"][reading] = block

    result["toggles"] = {}
    for key, val in (("braces", "keep"), ("minwords", 1), ("hyphen", "split"), ("midword", "join"),
                     ("stack", "all")):
        o = dict(BASE, **{key: val})
        c = load(path, o)
        sets = pair_sets(c, o, "code")
        t = {"chants": len(c), "bar_pairs": len(sets["bar"]), "staff_pairs": len(sets["staff"])}
        for layer, name in enumerate(("lyrics", "melody")):
            for kind in ("bar", "staff"):
                t[f"{name} {kind}"] = one_run(sets, kind, layer, 1, range(5))
        result["toggles"][f"{key}={val}"] = t
        print("toggle", key, flush=True)
    (out / "recount.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")

    # every pair on which the row's `|` and the code's barline disagree
    code = {(p[2], p[3]) for p in pair_sets(chants, BASE, "code")["bar"]}
    stated = {(p[2], p[3]) for p in pair_sets(chants, BASE, "stated")["bar"]}
    with open(out / "checks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "reading", "own", "logged", "tolerance", "verdict", "case"])
        for reading in ("stated", "code"):
            block = result["readings"][reading]
            counts = [("D1", "aligned chants", len(chants), LOGGED["chants"])]
            for ident, kind, key in (("D2", "bar", "bar_pairs"), ("D3", "staff", "staff_pairs")):
                counts.append((ident, f"{kind} pairs", block[f"lyrics {kind}"]["pairs"], LOGGED[key]))
            for ident, label, own, logged in counts:
                w.writerow([ident, reading, own, logged, "exact", "pass" if own == logged else "fail", label])
            for ident, key in (("D4", "lyrics bar"), ("D5", "melody bar"), ("D6", "lyrics staff"),
                               ("D7", "melody staff")):
                r = block[key]
                tol = 4 * r["sd"] * math.sqrt(1 + 1 / SEEDS) + 0.5
                ok = abs(r["mean"] - LOGGED[key]) <= tol
                w.writerow([ident, reading, f"{r['mean']:.2f}", LOGGED[key], f"{tol:.2f}",
                            "pass" if ok else "fail", key])
            r = block["lyrics bar"]
            tol = 4 * r["sd"] * math.sqrt(1 + 1 / SEEDS) + 0.5
            w.writerow(["G1", reading, f"{r['mean']:.2f}", ">=60 refuted", f"{tol:.2f}",
                        "pass" if r["mean"] >= 60 - tol else "fail", "no difference between layers"])
        for label, cases in (("Volpiano barline without a `|`", code - stated),
                             ("`|` without a Volpiano barline", stated - code)):
            for line, i in sorted(cases):
                w.writerow(["D2", "stated", "", "", "", "differs", f"{SRC}:{line} words {i + 1}-{i + 2}: {label}"])


if __name__ == "__main__":
    main(*sys.argv[1:3])
