"""Recount of line-final against mid-line word lengths under the reviewed conventions.

Usage: t1365_recount.py [OUTDIR]"""
import csv
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "dl/ivtff/ZL3b-n.txt"
if not SRC.exists():
    SRC = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
DRAWS, TARGET_DRAWS, SEED = 2000, 200, 1365
REVIEWED = dict(para="start", min_words=3, drop="before", tilde="join", unit="line",
                glyph="compound", comma="split", mid="inner")


def lines(cfg):
    """(lang, words, starts a paragraph, ends one, page) for each paragraph-text line."""
    lang = {}
    for raw in SRC.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if cfg["tilde"] == "split":
            t = t.replace("<~>", ".")
        start, end = "<%>" in t or m[2] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        words = [w for w in re.split(r"[.,]" if cfg["comma"] == "split" else r"\.", t.strip().replace(
            ",", "," if cfg["comma"] == "split" else "")) if w]
        if cfg["drop"] == "before":
            words = [w for w in words if re.fullmatch("[a-z]+", w)]
        if words:
            yield lang[m[1]], words, start, end, m[1]


def body_lines(cfg, L):
    """Lines of one language without paragraph-final lines, as (final glyphs, mid glyph lists)."""
    paras, page, out = [], None, []
    for lang, words, start, end, pg in lines(cfg):
        if lang != L:
            continue
        if cfg["para"] == "start":
            if start or not paras or pg != page:
                paras.append([])
            paras[-1].append(words)
        elif not end:
            out.append(words)
        page = pg
    if cfg["para"] == "start":
        out = [ln for p in paras for ln in p[:-1]]

    def glyphs(w):
        if not re.fullmatch("[a-z]+", w):
            return None
        return GLYPH.findall(w) if cfg["glyph"] == "compound" else list(w)

    return [(glyphs(ln[-1]), [g for g in map(glyphs, ln[1 if cfg["mid"] == "inner" else 0:-1]) if g])
            for ln in out if len(ln) >= cfg["min_words"]]


def counts(ls, keep=lambda w: True):
    f = [len(w) for w, _ in ls if w and keep(w)]
    m = [len(w) for _, mid in ls for w in mid if keep(w)]
    return dict(fn=len(f), mn=len(m), f=sum(f) / len(f), m=sum(m) / len(m),
                s=1 - (sum(f) / len(f)) / (sum(m) / len(m)))


def quantile(s, p):
    h = (len(s) - 1) * min(max(p, 0), 1)
    i = int(h)
    j = min(i + 1, len(s) - 1)
    return s[i] + (h - i) * (s[j] - s[i])


def bootstrap(ls, unit, tag):
    rng = random.Random(f"{SEED}-{tag}")
    parts = [(len(w) if w else 0, 1 if w else 0, sum(map(len, mid)), len(mid)) for w, mid in ls]
    draws = []
    if unit == "line":
        for _ in range(DRAWS):
            fs, fn, ms, mn = map(sum, zip(*rng.choices(parts, k=len(parts))))
            draws.append(1 - (fs / fn) / (ms / mn))
    else:
        f = [len(w) for w, _ in ls if w]
        m = [len(w) for _, mid in ls for w in mid]
        for _ in range(DRAWS):
            a, b = rng.choices(f, k=len(f)), rng.choices(m, k=len(m))
            draws.append(1 - (sum(a) / len(a)) / (sum(b) / len(b)))
    draws.sort()
    bounds = []
    for p in (0.025, 0.975):
        e = (p * (1 - p) / DRAWS) ** 0.5
        bounds.append((quantile(draws, p), (quantile(draws, p + e) - quantile(draws, p - e)) / 2))
    return bounds, sum(v <= -0.0084 for v in draws) / DRAWS


def measure(cfg):
    r = {}
    for L in "AB":
        ls = body_lines(cfg, L)
        r[L] = counts(ls)
        (r[L]["lo"], r[L]["hi"]), r[L]["p"] = bootstrap(ls, cfg["unit"], L)
    ls = body_lines(cfg, "B")
    r["nomg"] = counts(ls, lambda w: w[-1] not in ("m", "g"))
    fin = Counter(w[-1] for w, _ in ls if w)
    mid = Counter(w[-1] for _, ms in ls for w in ms)
    r["share"] = {g: (fin[g] / sum(fin.values()), mid[g] / sum(mid.values())) for g in "ymlnrsg"}
    r["top6"] = "".join(g for g, _ in fin.most_common(6))
    return r


def write(path, head, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results/t1365"
    r = measure(REVIEWED)
    rows = []

    def exact(name, target, got, deciding="yes", tol="exact as printed"):
        rows.append((name, target, got, tol, deciding, "yes" if target == got else "no"))

    def pct(x, sign=False):
        return f"{100 * x:+.1f}" if sign else f"{100 * x:.1f}"

    def bound(name, target, lang, side, digit):
        value, se = r[lang][side]
        tol = 4 * (se ** 2 + se ** 2 * DRAWS / TARGET_DRAWS) ** 0.5 + digit / 2
        ok = abs(value - target) <= tol
        shown = f"{100 * value:+.3f}" if digit else repr(value)
        printed = f"{100 * target:+.1f}" if digit else repr(target)
        rows.append((name, printed, shown, f"{100 * tol:.3f} points", "yes", "yes" if ok else "no"))

    for L, fn, mn, f, m, s in (("A", 1315, 7354, "4.17", "4.05", "-3.1"),
                               ("B", 1975, 15900, "4.28", "4.60", "+6.9")):
        c = r[L]
        exact(f"T169 {L} line-final words", fn, c["fn"])
        exact(f"T169 {L} mid-line words", mn, c["mn"])
        exact(f"T169 {L} line-final mean", f, f"{c['f']:.2f}")
        exact(f"T169 {L} mid-line mean", m, f"{c['m']:.2f}")
        exact(f"T169 {L} shortening %", s, pct(c["s"], True))
    for name, L, lo, hi in (("T169 A", "A", -.057, -.009), ("T169 B", "B", .055, .084)):
        bound(f"{name} CI low %", lo, L, "lo", .001)
        bound(f"{name} CI high %", hi, L, "hi", .001)
    for L, s, lo, hi in (("A", -0.030543852910349, -0.0574803177048302, -0.009443700585531234),
                         ("B", 0.06871747918633297, 0.05529583594270948, 0.08350961710860583)):
        rows.append((f"T169 dump {L} shortening", repr(s), repr(r[L]["s"]), "1e-12", "yes",
                     "yes" if abs(s - r[L]["s"]) <= 1e-12 else "no"))
        bound(f"T169 dump {L} CI low", lo, L, "lo", 0)
        bound(f"T169 dump {L} CI high", hi, L, "hi", 0)
    for name, s in (("F171 B shortening %", "+6.9"), ("F171 A shortening %", "-3.1")):
        exact(name, s, pct(r[name.split()[1]]["s"], True))
    for name, t, L, side in (("F171 B CI low %", .055, "B", "lo"), ("F171 B CI high %", .084, "B", "hi"),
                             ("F171 A CI low %", -.057, "A", "lo"), ("F171 A CI high %", -.009, "A", "hi")):
        bound(name, t, L, side, .001)
    exact("T170 line-final words, all", 1975, r["B"]["fn"])
    exact("T170 shortening, all %", "+6.9", pct(r["B"]["s"], True))
    exact("T170 line-final words without m/g", 1538, r["nomg"]["fn"])
    exact("T170 shortening without m/g %", "+6.8", pct(r["nomg"]["s"], True))
    for name, t, got in (("all", 0.06871747918633297, r["B"]["s"]),
                         ("without m/g", 0.06767141889393213, r["nomg"]["s"])):
        rows.append((f"T170 dump shortening {name}", repr(t), repr(got), "1e-12", "yes",
                     "yes" if abs(t - got) <= 1e-12 else "no"))
    exact("T170 six commonest line-final glyphs, in order", "ymlnrs", r["top6"])
    for g, f, m in (("y", "40.4", "47.1"), ("m", "20.4", "0.6"), ("l", "12.5", "14.5"),
                    ("n", "10.3", "16.6"), ("r", "8.3", "14.2"), ("s", "2.4", "2.2")):
        exact(f"T170 share {g} line-final %", f, pct(r["share"][g][0]))
        exact(f"T170 share {g} mid-line %", m, pct(r["share"][g][1]))
    exact("F172 shortening all %", "6.9", pct(r["B"]["s"]))
    exact("F172 shortening without m/g %", "6.8", pct(r["nomg"]["s"]))
    exact("F172 m share line-final %", "20.4", pct(r["share"]["m"][0]))
    exact("F172 m share mid-line %", "0.6", pct(r["share"]["m"][1]))
    exact("T170 call (general if >= 5%)", "general",
          "general" if r["nomg"]["s"] >= .05 else "endings" if r["nomg"]["s"] < .02 else "neither")
    exact("T169 call B (>= control + 5 points, p < 0.01)", "yes",
          "yes" if r["B"]["s"] + .0084 >= .05 and r["B"]["p"] < .01 else "no")
    exact("T169 call A (>= control + 5 points, p < 0.01)", "no",
          "yes" if r["A"]["s"] + .0084 >= .05 and r["A"]["p"] < .01 else "no")
    write(out / "checks.csv", ("name", "reviewed", "recount", "tolerance", "deciding", "pass"), rows)

    steps = (
        ("paragraph-final line is the last line before a <%> or @ locus or a new page, not the line with <$>",
         "para", "end"),
        ("lines with fewer than three words are left out", "min_words", 1),
        ("words with anything but a-z are dropped before first and last are set", "drop", "after"),
        ("the <~> break joins the two sides instead of splitting them", "tilde", "split"),
        ("the bootstrap resamples lines, not words", "unit", "word"),
        ("ch, sh, cth, ckh, cph and cfh count as one glyph each", "glyph", "eva"),
        ("a comma (uncertain space) splits words", "comma", "join"),
        ("mid-line leaves out the first word of the line", "mid", "all but last"),
    )

    def brief(x):
        return (f"A {x['A']['fn']}/{x['A']['mn']} {pct(x['A']['s'], True)} "
                f"[{pct(x['A']['lo'][0], True)} {pct(x['A']['hi'][0], True)}]; "
                f"B {x['B']['fn']}/{x['B']['mn']} {pct(x['B']['s'], True)} "
                f"[{pct(x['B']['lo'][0], True)} {pct(x['B']['hi'][0], True)}]; "
                f"no m/g {x['nomg']['fn']} {pct(x['nomg']['s'], True)}")

    table = [(text, brief(r), brief(measure({**REVIEWED, key: alt}))) for text, key, alt in steps]
    table.append(("interval is the 6th and 195th of 200 line draws; seed shared with the control wrap",
                  "200 draws", "not stated in report or task row; recount uses 2000 draws"))
    write(out / "unstated.csv", ("step (reviewed convention)", "with it", "with the other reading"), table)
    bad = [row for row in rows if row[5] == "no"]
    print(f"{len(rows)} checks, {sum(x[4] == 'yes' for x in rows)} deciding, {len(bad)} failing")
    for row in bad:
        print("FAIL", row)
    print(f"A p={r['A']['p']} B p={r['B']['p']}")


if __name__ == "__main__":
    main()
