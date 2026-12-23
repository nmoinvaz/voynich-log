"""Usage: t1379_judged.py OUTDIR. Recount under the reviewed code's conventions."""
import csv, math, os, random, re, statistics, sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
from t1379_recount import glyphs, lev, mi

PATH = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
BASE = dict(braces="keep", words="alpha", split=".,", start="mark_or_at", page="keep_first",
            end="ignore", unit="glyph", seed=9, sd="sample")


def read(o):
    lang, rows = {}, []
    for raw in open(PATH, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        start = "<%>" in t or (o["start"] == "mark_or_at" and m[2] == "@")
        end = "<$>" in t
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] == "keep" else "", t)
        if "," in o["split"]:
            t = t.replace(",", ".")
        else:
            t = t.replace(",", "")
        if o["words"] == "alpha":
            words = [glyphs(w) for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        else:
            words = [glyphs(re.sub(r"@\d+;", "?", w).lower()) for w in re.split(r"[.\s]+", t)]
            words = [w for w in words if w]
        if words:
            rows.append((lang.get(m[1]), m[1], words, start, end))
    return rows


def paragraphs(rows, lang, o):
    paras, cur, page = [], None, None
    for lg, pg, words, start, end in rows:
        if lg != lang:
            continue
        if start or cur is None or page != pg:
            if cur:
                paras.append(cur)
            cur, page = [], pg
            if start or o["page"] == "drop_first":
                continue
        cur.append(words)
        if end and o["end"] == "close":
            paras.append(cur)
            cur = None
    if cur:
        paras.append(cur)
    return [p for p in paras if len(p) >= 2]


def measure(paras, o):
    first = [[tuple(l[0]) if o["unit"] == "glyph" else ("".join(l[0]), l[0][0]) for l in p] for p in paras]
    cache = {}

    def ok(u, v):
        if (u, v) not in cache:
            if o["unit"] == "glyph":
                cache[u, v] = u[0] != v[0] and "?" not in (u[0], v[0]) and lev(u, v) > 2
            else:
                cache[u, v] = u[1] != v[1] and "?" not in (u[1], v[1]) and lev(u[0], v[0]) > 2
        return cache[u, v]

    head = 0 if o["unit"] == "glyph" else 1

    def pairs(ps, lag):
        return [(u[head], v[head]) for p in ps for u, v in zip(p, p[lag:]) if ok(u, v)]

    p1, p2 = pairs(first, 1), pairs(first, 2)
    m1, m2 = mi(p1), mi(p2)
    rng = random.Random(o["seed"])
    n1, nd = [], []
    for _ in range(500):
        shuffled = []
        for p in first:
            q = p[:]
            rng.shuffle(q)
            shuffled.append(q)
        a, b = mi(pairs(shuffled, 1)), mi(pairs(shuffled, 2))
        n1.append(a)
        nd.append(a - b)
    sd = statistics.stdev if o["sd"] == "sample" else statistics.pstdev
    return {"pairs1": len(p1), "pairs2": len(p2), "mi1": m1, "mi2": m2,
            "z1": (m1 - statistics.fmean(n1)) / sd(n1),
            "zd": (m1 - m2 - statistics.fmean(nd)) / sd(nd)}


def run(rows, o):
    return {lang: measure(paragraphs(rows, lang, o), o) for lang in "AB"}


TARGET = {"A": dict(pairs1="914", pairs2="641", mi1="0.4339", mi2="0.3880", z1="6.62", zd="3.17"),
          "B": dict(pairs1="1180", pairs2="786", mi1="0.4031", mi2="0.3485", z1="8.36", zd="4.22")}


def show(key, value):
    return str(value) if key.startswith("pairs") else f"{value:.4f}" if key.startswith("mi") else f"{value:.2f}"


def main():
    out = Path(sys.argv[1])
    judged = run(read(BASE), BASE)
    seeded = run(read(BASE), dict(BASE, seed=1379))
    deleted = run(read(dict(BASE, braces="delete")), BASE)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("name T317 recount recount_seed1379 braces_deleted tolerance deciding pass".split())
        for lang in "AB":
            for k, target in TARGET[lang].items():
                got = judged[lang][k]
                if k in ("z1", "zd"):
                    z = seeded[lang][k]
                    tol = 4 * math.sqrt(2 * (1 / 500 + z * z / (2 * 499))) + 0.005
                    ok = all(abs(x - float(target)) <= tol for x in (got, z))
                    tol = f"{tol:.3f}"
                else:
                    ok, tol = show(k, got) == target, "exact"
                w.writerow([f"{lang} {k} (t317.md and F320)", target, show(k, got), show(k, seeded[lang][k]),
                            show(k, deleted[lang][k]), tol, "yes", "pass" if ok else "FAIL"])
        for name, d in (("judged", judged), ("seed 1379", seeded)):
            call = "supported" if max(d[l]["zd"] for l in "AB") >= 3 else "explained-by-control"
            w.writerow([f"call, {name} (zd >= 3 in A or B)", "supported", call, "", "", "exact", "yes",
                        "pass" if call == "supported" else "FAIL"])
    alts = [("braces", "delete", "letters inside {...} deleted"),
            ("words", "any", "words with ? or @ codes kept, not dropped"),
            ("split", ".", "comma does not split words"),
            ("start", "mark", "only <%> opens a paragraph, not the @ locus marker"),
            ("page", "drop_first", "first line also dropped where a page opens without a paragraph start"),
            ("end", "close", "<$> closes the paragraph"),
            ("unit", "char", "edit distance over EVA characters, not glyphs"),
            ("seed", 1379, "another shuffle seed (T317 uses 9)"),
            ("sd", "population", "population, not sample, standard deviation in z")]
    with open(out / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "alternative", "lang"] + list(TARGET["A"]))
        for key, alt, text in alts:
            d = run(read(dict(BASE, **{key: alt})), dict(BASE, **{key: alt}))
            for lang in "AB":
                w.writerow([key, BASE[key], text, lang] + [show(k, d[lang][k]) for k in TARGET["A"]])
    print((out / "checks.csv").read_text())
    print((out / "unstated.csv").read_text())
    rows = read(BASE)
    for lang in "AB":
        paras = paragraphs(rows, lang, BASE)
        heads = sorted({l[0][0] for p in paras for l in p})
        print(lang, "paragraphs", len(paras), "lines", sum(map(len, paras)), "first glyphs", len(heads))
    kept, cur, page = {"A": 0, "B": 0}, set(), None
    for lg, pg, words, start, end in rows:
        if lg in kept and not start and page != (lg, pg):
            kept[lg] += 1
        if lg in kept:
            page = (lg, pg)
    print("pages opening without a paragraph start", kept)


if __name__ == "__main__":
    main()
