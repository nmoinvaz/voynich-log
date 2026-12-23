"""Recount of T045 under the reviewed code's conventions, checked against the logged values.
Usage: t1566_check.py OUTDIR"""
import csv, html, json, math, random, re, statistics, sys, unicodedata
from collections import Counter
from pathlib import Path

HOME = Path.home()
DL = HOME / "Source/voynich-log/dl"
TIMM = HOME / "Source/voynich-research/voynich_phase6/data/timm_generated_text.txt"
LANGS = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
TEXTS = ["Voynich A", "Voynich B", "Timm"] + LANGS
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
# the reviewed convention with the loader as logged
BASE = {"braces": "delete", "units": "glyph", "lines": "joined", "cap": 30000, "shuffle": 0,
        "windows": "random", "viet": "Vietnamese"}


def voynich(braces):
    lang, pages = {}, {}
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        s = re.sub(r"<[^>]*>", "", s)
        s = re.sub(r"\{[^}]*\}", "", s) if braces == "delete" else re.sub(r"\{([^}]*)\}", r"\1", s)
        words = [w for w in s.replace(",", ".").split(".") if re.fullmatch("[a-z]+", w)]
        if words:
            pages.setdefault(m[1], []).append(words)
    return {L: [u for p, u in pages.items() if lang.get(p) == L] for L in "AB"}


def bible(name, cap):
    words = []
    raw = (DL / f"bible/{name}.xml").read_text(encoding="utf-8")
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = ""
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()) + " ":
            if unicodedata.category(ch)[0] in "LM":
                cur += ch
            elif cur:
                words.append(cur)
                cur = ""
        if len(words) >= cap:
            break
    return words[:cap]


def timm():
    return ["".join(GLYPH.findall(w)) for line in TIMM.read_text().splitlines()
            if not line.startswith("#") for w in line.split()]


def corpus(c):
    """name -> (pages, each a list of lines of words; symbol splitter)"""
    split = (lambda w: GLYPH.findall(w)) if c["units"] == "glyph" else list
    out = {}
    for L, pages in voynich(c["braces"]).items():
        if c["lines"] == "joined":
            pages = [[[w for u in p for w in u]] for p in pages]
        out[f"Voynich {L}"] = (pages, split)
    t = timm()
    out["Timm"] = ([[t[i:i + 300]] for i in range(0, len(t), 300)], split)
    for n in LANGS:
        w = bible(c["viet"] if n == "Vietnamese" else n, c["cap"])
        out[n] = ([[w[i:i + 300]] for i in range(0, len(w), 300)], list)
    return out


def mi(pairs):
    n = len(pairs)
    a = Counter(x for x, _ in pairs)
    b = Counter(y for _, y in pairs)
    return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in Counter(pairs).items())


def pairs(pages, split):
    return [(split(u[i])[-1], split(u[i + 1])[0]) for p in pages for u in p for i in range(len(u) - 1)]


def shuffled(pages, seed):
    rng = random.Random(seed)
    out = []
    for p in pages:
        flat = [w for u in p for w in u]
        it = iter(rng.sample(flat, len(flat)))
        out.append([[next(it) for _ in u] for u in p])
    return out


def hapax(words, windows):
    if windows == "random":
        starts = [random.Random(s).randrange(0, max(1, len(words) - 10000)) for s in range(5)]
    else:
        starts = range(0, len(words) - 9999, 10000)
    shares = [sum(k == 1 for k in Counter(words[i:i + 10000]).values()) / 10000 for i in starts]
    return sum(shares) / len(shares), shares


def measure(pages, split, c, sd_draws=0):
    real = mi(pairs(pages, split))
    null = [mi(pairs(shuffled(pages, c["shuffle"] + s), split)) for s in range(5)]
    words = [w for p in pages for u in p for w in u]
    share, shares = hapax(words, c["windows"])
    r = {"tokens": len(words), "pairs": len(pairs(pages, split)), "mi": real,
         "excess": real - sum(null) / 5, "hapax": share, "hapax_samples": shares}
    if sd_draws:
        r["sd"] = statistics.stdev(mi(pairs(shuffled(pages, 1000 + s), split)) for s in range(sd_draws))
    return r


def run(c, sd_draws=0):
    return {n: measure(p, s, c, sd_draws) for n, (p, s) in corpus(c).items()}


def calls(r):
    out = {}
    for key, name in (("excess", "edge"), ("hapax", "hapax")):
        lv = [r[n][key] for n in LANGS]
        t, lo, hi = r["Timm"][key], min(lv), max(lv)
        out[name] = {"lo": lo, "hi": hi, "timm_outside": not lo <= t <= hi}
        for L in "AB":
            v = r[f"Voynich {L}"][key]
            out[name][f"{L}_above_timm"] = v > t
            out[name][f"{L}_nearer_midrange"] = abs(v - (lo + hi) / 2) < abs(v - t)
    return out


def main():
    out = Path(sys.argv[1])
    base = run(BASE, 200)
    kept = run(dict(BASE, braces="keep"))
    own = run(dict(BASE, shuffle=1566))
    cb, ck = calls(base), calls(kept)
    rows = []

    def row(name, logged, got, tol, deciding, ok, other=("", ""), source=""):
        rows.append([name, logged, got, tol, deciding, "yes" if ok else "no", *other, source])

    def num(name, logged, path, kind, sdtext, source):
        dec = len(logged.split(".")[1]) if "." in logged else 0
        scale = 100 if kind == "hapax" else 1
        get = lambda r: scale * path(r)
        tol = 4 * math.sqrt(2 / 5) * base[sdtext]["sd"] + 0.5 * 10 ** -dec if kind == "excess" else 0
        sign = "+" if kind == "excess" else ""

        def ok(v):
            if kind == "excess":
                return abs(float(logged) - v) <= tol
            return f"{v:.{dec}f}" == f"{float(logged):.{dec}f}"
        other = (f"{get(kept):{sign}.{dec + 1}f}", f"{get(own):{sign}.{dec + 1}f}")
        row(name, logged, f"{get(base):{sign}.{dec + 1}f}", f"{tol:.4f}" if tol else "last digit",
            "yes", ok(get(base)), other, source)

    table = {"Voynich A": ("0.144", "0.118", "19.9"), "Voynich B": ("0.238", "0.226", "16.1"),
             "Timm": ("0.031", "0.019", "11.6"), "Latin": ("0.039", "0.030", "18.0"),
             "Italian": ("0.091", "0.078", "10.0"), "German": ("0.086", "0.074", "7.5"),
             "Finnish": ("0.039", "0.029", "16.9"), "Vietnamese": ("0.192", "0.147", "3.5")}
    for line, n in enumerate(TEXTS, 3):
        src = f"results/t045.md:{line}"
        for logged, kind, label in zip(table[n], ("mi", "excess", "hapax"), ("edge MI", "excess", "hapax %")):
            num(f"{n} {label}", logged, lambda r, n=n, k=kind: r[n][k], kind, n, src)

    f049 = next(i for i, l in enumerate(open("findings.csv"), 1) if l.startswith("F049,"))
    src = f"findings.csv:{f049}"
    for n, v in (("Voynich A", "0.118"), ("Voynich B", "0.226"), ("Timm", "0.019"),
                 ("Latin", "0.030"), ("Vietnamese", "0.147")):
        num(f"F049 {n} excess", v, lambda r, n=n: r[n]["excess"], "excess", n, src)
    for label, v, key, kind, pick in (("excess low", "0.029", "excess", "excess", min),
                                      ("excess high", "0.147", "excess", "excess", max),
                                      ("hapax low %", "3.5", "hapax", "hapax", min),
                                      ("hapax high %", "18.0", "hapax", "hapax", max)):
        setter = pick(LANGS, key=lambda n: base[n][key])
        num(f"language {label}", v, lambda r, k=key, p=pick: p(r[n][k] for n in LANGS), kind, setter,
            "results/t045.md:11" if key == "excess" else "results/t045.md:12")
    num("F049 Timm hapax %", "11.6", lambda r: r["Timm"]["hapax"], "hapax", "Timm", src)
    for L, v in (("B", "16"), ("A", "20")):
        num(f"F049 Voynich {L} hapax % (rounded)", v, lambda r, L=L: r[f"Voynich {L}"]["hapax"], "hapax",
            f"Voynich {L}", src)

    for label, want, key in (("edge: Timm outside language range", True, ("edge", "timm_outside")),
                             ("edge: A above Timm", True, ("edge", "A_above_timm")),
                             ("edge: B above Timm", True, ("edge", "B_above_timm")),
                             ("edge: A nearer language midrange than Timm", True, ("edge", "A_nearer_midrange")),
                             ("edge: B nearer language midrange than Timm", True, ("edge", "B_nearer_midrange")),
                             ("hapax: Timm outside language range", False, ("hapax", "timm_outside")),
                             ("hapax: A nearer language midrange than Timm", False, ("hapax", "A_nearer_midrange")),
                             ("hapax: B nearer language midrange than Timm", False, ("hapax", "B_nearer_midrange"))):
        got = cb[key[0]][key[1]]
        row(label, want, got, "exact", "yes", got == want, (ck[key[0]][key[1]], calls(own)[key[0]][key[1]]),
            "results/t045.md:11" if key[0] == "edge" else "results/t045.md:12")

    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T045", "recount", "tolerance", "deciding", "pass",
                    "committed_loader", "own_shuffle_seed", "source"])
        w.writerows(rows)

    variants = {"base": {}, "braced letters kept": {"braces": "keep"}, "one symbol per character": {"units": "char"},
                "pairs stop at line ends": {"lines": "bounded"}, "first 60,000 Bible words": {"cap": 60000},
                "non-overlapping samples": {"windows": "blocks"}, "Vietnamese-tok.xml": {"viet": "Vietnamese-tok"},
                "shuffle seeds 1566-1570": {"shuffle": 1566}}
    with open(out / "variants.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "text", "tokens", "pairs", "edge_mi", "excess", "hapax_pct"])
        for label, change in variants.items():
            r = run(dict(BASE, **change))
            for n in TEXTS:
                x = r[n]
                w.writerow([label, n, x["tokens"], x["pairs"], f"{x['mi']:.4f}", f"{x['excess']:+.4f}",
                            f"{100 * x['hapax']:.2f}"])
    (out / "values.json").write_text(json.dumps({"logged_loader": base, "committed_loader": kept,
                                                 "calls": cb, "calls_committed": ck}, indent=1) + "\n")
    bad = [r for r in rows if r[5] == "no"]
    print(f"{len(rows)} checks, {len(bad)} failing")
    for r in bad:
        print(r)


main()
