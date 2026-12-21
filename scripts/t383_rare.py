"""T383c: where do the rare marked glyphs sit? ZL codes glyphs it could not fit in EVA: ligatures in braces ({ikh}, {ckhh}, {ck},
{c@133;h}), a plume written with an apostrophe on glyphs other than c ({ch'}, {c'y}, i'h), and odd glyphs as @nnn;. IT2a codes none of
them, so this is ZL only. Families: gallows over another base (i, y, o: {ikh} {ith} {ykh}), wide bench ({ckhh} {cthh} {chh}), open bench
(c + gallows without h: {ck} {ct}), odd gallows on a bench ({c@133;h}), plume elsewhere (any '), odd glyph (@nnn; outside braces).
If a rare form is a display ornament it gathers in paragraph first lines (as p and f do) or labels; if it is a one-off variant or slip
of a common glyph it sits where that glyph sits. Reference: the benched gallows ckh/cth/cph/cfh for the bench families, sh for the
plume family, all words for odd glyphs. Per family and place (paragraph first line, line-first word, line-last word, label): share of
family words there over the reference share; z against shuffling family/reference labels among the pooled words.
Controls: in the Voynich, a fake family made from ckh words, picked in paragraph first lines at 3x the rate elsewhere (positive), and at
one rate everywhere (negative).
Usage: t383_rare.py REPO BIBLES WORK DL OUT.md [NPERM]"""
import collections, random, re, statistics, sys
from pathlib import Path

NPERM, RATIO, ZBAR, MINN = 2000, 2., 3., 15
UNIT = re.compile(r"\{[^}]*\}|@\d{3};|cth|ckh|cph|cfh|ch|sh|[a-z?]'?")
PLACES = ("first-line", "line-first", "line-last", "label")


def family(u):
    if "'" in u: return "plume elsewhere"
    if u.startswith("@"): return "odd glyph"
    if not u.startswith("{"): return None
    b = u[1:-1]
    if "@" in b: return "odd gallows on bench" if b.startswith("c") else "odd glyph"
    if re.fullmatch(r"c[ktpf]h{2,}|ch{2,}", b): return "wide bench"
    if re.fullmatch(r"[iyoe][ktpf]h*|[iyoe]h", b): return "gallows over other base"
    if re.fullmatch(r"c[ktpf]", b): return "open bench"
    return "other ligature"


def words(path):
    """Word records: (units, page, place set) for paragraph and label loci of ZL."""
    out = []
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w)\w*>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"<![^>]*>", "", m[5]); t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        st, en = "<%>" in t or m[3] == "@", "<$>" in t
        t = t.replace("<->", ".").replace(",", "."); t = re.sub(r"<[^>]*>", "", t)
        ws = [x for x in t.split(".") if x]
        for j, w in enumerate(ws):
            us = UNIT.findall(w)
            if not us or "".join(us) != w: continue
            pl = set()
            if m[4] == "P":
                if st: pl.add("first-line")
                if j == 0 and not st: pl.add("line-first")
                if j == len(ws) - 1 and not en: pl.add("line-last")
            elif m[4] == "L": pl.add("label")
            else: continue
            out.append((us, m[1], pl))
    return out


def compare(fam, ref, r, nperm):
    """Per place: (share in fam, share in ref, ratio, z)."""
    pool = fam + ref; k = len(fam); res = {}
    for p in PLACES:
        x = [int(p in pl) for pl in pool]; o = sum(x[:k]) / k - sum(x[k:]) / len(ref); null = []
        for _ in range(nperm):
            r.shuffle(x); null.append(sum(x[:k]) / k - sum(x[k:]) / len(ref))
        x = [int(p in pl) for pl in pool]
        a, b = sum(x[:k]) / k, sum(x[k:]) / len(ref)
        res[p] = (a, b, a / b if b else float("inf"), (o - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9))
    return res


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    nperm = int(sys.argv[6]) if len(sys.argv) > 6 else NPERM; r = random.Random(3835)
    W = words(repo / "voynich_20261028/data/ZL3b-n.txt")
    fams = collections.defaultdict(list); examples = collections.defaultdict(collections.Counter)
    for us, pg, pl in W:
        fs = {family(u) for u in us} - {None}
        for f in fs: fams[f].append(pl); examples[f].update(u for u in us if family(u) == f)
    bench = [pl for us, pg, pl in W if any(u in ("ckh", "cth", "cph", "cfh") for u in us) and not any(family(u) for u in us)]
    sh = [pl for us, pg, pl in W if "sh" in us and not any(family(u) for u in us)]
    allw = [pl for us, pg, pl in W if not any(family(u) for u in us)]
    ref = {"plume elsewhere": ("sh words", sh), "odd glyph": ("all words", allw), "other ligature": ("all words", allw)}
    ckh = [pl for us, pg, pl in W if "ckh" in us and not any(family(u) for u in us)]
    hi, lo = .3, .1
    pos = [pl for pl in ckh if r.random() < (hi if "first-line" in pl else lo)]; neg = [pl for pl in ckh if r.random() < .1]
    rows = [("control: ckh picked 3x in first lines", pos, "benched gallows", bench), ("control: ckh picked at random", neg, "benched gallows", bench)]
    for f in sorted(fams, key=lambda f: -len(fams[f])):
        nm, rf = ref.get(f, ("benched gallows", bench)); rows.append((f, fams[f], nm, rf))
    md = ["## T383c: where the rare marked glyphs sit (ZL3b-n only)\n",
          f"Words holding a rare form, by family, against a reference. Share of words in each place, family over reference (ratio), z against "
          f"{nperm} label shuffles. Paragraph text and labels; circular and radial text left out.\n",
          "| Family | Words | Reference | " + " | ".join(f"{p}: share, ratio, z" for p in PLACES) + " |", "|---|---:|---|" + "---|" * len(PLACES)]
    verdict = {}
    for name, fam, nm, rf in rows:
        if len(fam) < MINN: md.append(f"| {name} | {len(fam)} | {nm} | " + " | ".join("-" for _ in PLACES) + " |"); continue
        c = compare(fam, rf, r, nperm)
        md.append(f"| {name} | {len(fam)} | {nm} | " + " | ".join(f"{a:.2f} vs {b:.2f}, {q:.1f}, {z:+.1f}" for a, b, q, z in c.values()) + " |")
        verdict[name] = [p for p, (a, b, q, z) in c.items() if q >= RATIO and z >= ZBAR]
    ctl = "first-line" in verdict.get("control: ckh picked 3x in first lines", []) and not verdict.get("control: ckh picked at random")
    md += ["", "Most common forms per family: " + "; ".join(f"{f}: " + " ".join(f"`{u}` {n}" for u, n in examples[f].most_common(6)) for f in fams), "",
           f"- Controls pass: {ctl}",
           f"- Rule, fixed before the run: a family gathers in a place if its share there is >= {RATIO:.0f}x the reference's with z >= {ZBAR:.0f} "
           f"(families with >= {MINN} words). A display ornament gathers in first lines or labels; a variant or slip gathers nowhere.",
           f"- Places where a family gathers: " + "; ".join(f"{k}: {', '.join(v) or 'none'}" for k, v in verdict.items()) + "\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
