"""T1497 recount under the reviewed conventions, written apart from the reviewed code.
Usage: t1497_recount.py DL ARCHIVE OUTDIR"""
import collections, csv, html, json, random, re, statistics, sys, unicodedata
from pathlib import Path

DL, ARC, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
PAGE, CUT, RATIO_CAP, EXTRA = 300, 30000, 20000, range(1, 31)
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
TAG = re.compile(r"<[^>]*>")
LETTERS = re.compile(r"[^\W\d_]+")


def one_off(a, b):
    la, lb = len(a), len(b)
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if abs(la - lb) != 1:
        return False
    if la > lb:
        a, b = b, a
    i = next((k for k, x in enumerate(a) if x != b[k]), len(a))
    return a[i:] == b[i + 1:]


def full_pages(units):
    return [units[i:i + PAGE] for i in range(0, len(units) - PAGE + 1, PAGE)]


def exact_ratio(words):
    obs = exp = 0
    for p in full_pages(["".join(w) for w in words]):
        c = collections.Counter(p)
        exp += sum(k * (k - 1) for k in c.values()) / (PAGE * (PAGE - 1)) * (PAGE - 1)
        obs += sum(a == b for a, b in zip(p, p[1:]))
    return obs / exp


def oneoff_ratio(words, seed):
    rng, obs, exp = random.Random(seed), 0, 0
    for p in full_pages(words):
        obs += sum(one_off(a, b) for a, b in zip(p, p[1:]))
        hits = 0
        for a in p[:-1]:
            for _ in range(5):
                hits += one_off(a, p[rng.randrange(PAGE)])
        exp += hits / 5
    return obs / exp


def ratios(words):
    w = [list(x) for x in words if x][:RATIO_CAP]
    return {"used": len(w), "exact": exact_ratio(w), "one": oneoff_ratio(w, 0),
            "seeds": [oneoff_ratio(w, s) for s in EXTRA]}


def share(pages):
    hit = 0
    for p in pages:
        for i in range(1, len(p)):
            w = p[i]
            hit += any(one_off(p[j], w) for j in range(max(0, i - 10), i))
    return hit / sum(map(len, pages))


def excess(pages, draws=200):
    real = share(pages)

    def shuffled(seed):
        rng = random.Random(seed)
        return share([rng.sample(p, len(p)) for p in pages])

    five = sum(shuffled(s) for s in range(5)) / 5
    many = [shuffled(s) for s in range(100, 100 + draws)]
    return {"real": 100 * real, "shuffled": 100 * five, "excess": 100 * (real - five),
            "excess_many": 100 * (real - statistics.fmean(many)), "sd": 100 * statistics.stdev(many)}


def stripped(t):
    return html.unescape(TAG.sub(" ", t))


def ij(t):
    return re.findall(r"[a-z]+", t.casefold().replace("j", "i").replace("v", "u"))


def apicius():
    return [w for i in range(1, 6) for w in ij(stripped((DL / f"apicius/apicius{i}.shtml").read_bytes().decode("latin-1")))]


def macer():
    rows = (ARC / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv").read_text("utf-8").split("\n")[1:]
    return [w for r in rows if r for w in ij(r.split("\t")[-1])]


def dioscorides(footnotes=True):
    t = (DL / "dioscorides/dioscorides.xml").read_text("utf-8").split("<text", 1)[1]
    if not footnotes:
        t = re.sub(r"(?s)<note\b[^>]*/>|<note\b[^>]*>.*?</note>", " ", t)
    t = "".join(c for c in unicodedata.normalize("NFD", stripped(t).lower()) if unicodedata.category(c) != "Mn")
    return re.findall(r"[α-ως]+", t)


def iuratus():
    t = (DL / "magic/juratus.htm").read_bytes().decode("latin-1").replace("-|", "").replace("-\n", "")
    t = html.unescape(re.sub(r"\[[^\]]*\]|<[^>]*>", " ", t)).casefold().replace("þ e", "the")
    return re.findall(r"[a-zþ]+", t)


def verses():
    t = (DL / "bible/Latin.xml").read_text("utf-8")
    return re.findall(r"(?s)<seg id=['\"]b\.(\w+)\.(\d+)\.\d+['\"][^>]*>(.*?)</seg>", t)


def pick(vs, book, chapters):
    return [w for b, c, s in vs if b == book and int(c) in chapters
            for w in LETTERS.findall(html.unescape(s).casefold())]


def bible(name, norm="NFC"):
    words = []
    for seg in re.findall(r"(?s)<seg(?:\s[^>]*)?>(.*?)</seg>", (DL / f"bible/{name}.xml").read_text("utf-8")):
        s = unicodedata.normalize(norm, html.unescape(seg).lower())
        kept = "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in s)
        words += [list(w) for w in kept.split()]
        if len(words) >= 60000:
            break
    return words


def chant_words():
    csv.field_size_limit(10**8)
    with open(DL / "cantus/csv/chant.csv", encoding="utf-8") as f:
        rows = [(r["source_id"], r["folio"], r["sequence"], r["volpiano"]) for r in csv.DictReader(f)]

    def key(r):
        m = re.search(r"(\d+)([rv]?)", r[1] or "")
        try:
            seq = float(r[2])
        except ValueError:
            seq = 1e9
        return r[0], (int(m[1]), m[2]) if m else (10**9, r[1] or ""), seq

    out = []
    for r in sorted(rows, key=key):
        v = re.sub(r"[34567]", "---", r[3].replace("1", "", 1))
        v = re.sub(r"[^9a-sA-S-]|[iI]", "", v)
        for word in re.split(r"-{3,}", v):
            joined = "".join(s.replace("-", "").lower() for s in word.split("--"))
            if joined:
                out.append(list(joined))
        if len(out) >= 2 * RATIO_CAP:
            break
    return out


def roman():
    rng, vals = random.Random(0), range(1, 1001)
    table = ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"),
             (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iiij"), (1, "i"))
    out = []
    for n in rng.choices(list(vals), [1 / n for n in vals], k=RATIO_CAP):
        s = ""
        for v, t in table:
            q, n = divmod(n, v)
            s += t * q
        out.append(list(s[:-1] + "j" if s.endswith("i") and len(s) > 1 else s))
    return out


def references():
    korean = bible("Korean")
    lines = (ARC / "voynich_phase6/data/timm_generated_text.txt").read_text("utf-8").splitlines()
    return {
        **{n: bible(n) for n in ("Latin", "Italian", "German", "Turkish", "Finnish", "Hungarian", "Hindi")},
        "Hebrew": [[c for c in w if unicodedata.category(c)[0] == "L"] for w in bible("Hebrew", "NFD")],
        "Vietnamese": bible("Vietnamese", "NFD"),
        "Korean blocks": [list(unicodedata.normalize("NFD", c)) for w in korean for c in w if "가" <= c <= "힣"],
        "Korean words": [list(unicodedata.normalize("NFD", "".join(w))) for w in korean],
        "Roman numerals": roman(), "Chant": chant_words(),
        "Timm generator": [GLYPH.findall(w) for l in lines if not l.startswith("#") for w in l.split()],
    }


def voynich(braces):
    """braces: 'keep' keeps the letters inside {...}, 'delete' drops them."""
    lang, pages = {}, {}
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text("utf-8").split("\n"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = TAG.sub("", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", t).replace(",", ".")
        pages.setdefault((lang[m[1]], m[1]), []).extend(w for w in t.split(".") if re.fullmatch(r"[a-z]+", w))
    return {L: [p for (l, _), p in pages.items() if l == L and p] for L in "AB"}


def band(measures, voy, seed):
    """End points at one one-off seed; seed None is the reviewed seed 0."""
    out = {}
    for k in ("exact", "one"):
        get = lambda m: m[k] if k == "exact" or seed is None else m["seeds"][seed]
        vals = [get(m) for m in measures.values()]
        tol = 0.15 * (max(vals) - min(vals))
        a, b = get(voy["A"]), get(voy["B"])
        out[k] = (min(a, b) - tol, max(a, b) + tol)
    return out


def main():
    vs = verses()
    texts = {
        "apicius": apicius(), "macer": macer(), "dioscorides": dioscorides(), "iuratus": iuratus(),
        "genealogies": pick(vs, "1CH", range(1, 10)), "census": pick(vs, "NUM", (1, 2, 3, 7, 26)),
        "psalms": pick(vs, "PSA", (118, 119, 135, 136)),
        "narrative": ["".join(w) for w in bible("Latin")],
    }
    res = {"texts": {}, "voynich": {}, "beside": {}}

    def text_row(ws):
        ws = [w for w in ws if w][:CUT]
        return {"words": len(ws), **ratios(ws), **excess([ws[i:i + PAGE] for i in range(0, len(ws), PAGE)])}

    for name, ws in texts.items():
        res["texts"][name] = text_row(ws)
        print("done", name, file=sys.stderr, flush=True)

    refs = {n: ratios(w) for n, w in references().items()}
    res["references"] = refs
    for loader in ("delete", "keep"):
        pages = voynich(loader)
        glyph = {L: ratios([GLYPH.findall(w) for p in pages[L] for w in p]) for L in "AB"}
        res["voynich"][loader] = {L: {"words": sum(map(len, pages[L])), **glyph[L], **excess(pages[L])} for L in "AB"}
        b = band(refs, glyph, None)
        res["voynich"][loader]["band"] = b
        res["voynich"][loader]["band_seeds"] = [band(refs, glyph, i)["one"] for i in range(len(EXTRA))]
    b = res["voynich"]["delete"]["band"]
    for m in res["texts"].values():
        m["in_band"] = all(b[k][0] <= m[k] <= b[k][1] for k in b)
        m["in_band_seeds"] = sum(b["exact"][0] <= m["exact"] <= b["exact"][1] and lo <= o <= hi
                                 for o, (lo, hi) in zip(m["seeds"], res["voynich"]["delete"]["band_seeds"]))

    # values under other readings, reported beside the judged ones
    for name, ws in (("dioscorides without footnotes", dioscorides(False)),
                     ("psalms 118 and 135 only", pick(vs, "PSA", (118, 135)))):
        res["beside"][name] = text_row(ws)
    for name in ("dioscorides", "iuratus", "narrative"):
        ws = [list(w) for w in texts[name][:CUT]]
        res["beside"][name + " ratios on 30,000"] = {"words": len(ws), "exact": exact_ratio(ws), "one": oneoff_ratio(ws, 0)}
    c = collections.Counter(texts["iuratus"][:RATIO_CAP])
    res["iuratus_words"] = {w: c[w] for w in ("the", "and", "of", "et", "est", "non")}

    (OUT / "recount.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


main()
