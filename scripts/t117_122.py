"""T117 lyrics vs melody at barlines; T118 Macer verse lines; T119 one Bible verse per line;
T121 refrain lines; T122 reset without adjusted line ends. Usage: t117_122.py REPO BIBLES WORK DL"""
import csv, html, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import repeat_screen as rs  # noqa: E402
import vx  # noqa: E402
from t101_104 import edge_info  # noqa: E402
from t106_verse import hymns, verse_pages, words_of  # noqa: E402

def aligned_chants(dl, limit=40000):
    """Chants whose manuscript-spelling text words line up one-to-one with Volpiano words."""
    csv.field_size_limit(10**8); out = []
    for r in csv.DictReader(open(dl / "cantus/csv/chant.csv", encoding="utf-8")):
        v, t = r["volpiano"], r["full_text_manuscript"]
        if not v or not t: continue
        t = re.sub(r"\{[^}]*\}|[~#|]", " ", t.lower())
        tw = re.findall(r"[a-z]+", t.replace("-", "")); vw = mx.parse(v)
        if len(tw) >= 8 and len(tw) == len(vw): out.append((tw, vw))
        if len(out) >= limit: break
    return out

def verses(name, lo=3, hi=15):
    raw = (rs.BIBLES / f"{name}.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        w = [tuple(x) for x in re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", html.unescape(seg).lower()))]
        if lo <= len(w) <= hi: out.append(w)
        if len(out) >= 4000: break
    return out

def refrains(pl, reps=100, thr=0.5):
    def count(pls):
        n = 0
        for ls in pls:
            s = [set(l) for l in ls if len(l) >= 3]
            n += sum(len(a & b) / len(a | b) >= thr for i, a in enumerate(s) for b in s[i + 1:])
        return n
    real = count(pl); rnd = random.Random(0); sh = []
    for _ in range(reps):
        new = []
        for ls in pl:
            w = [x for l in ls for x in l]; rnd.shuffle(w); k, out = 0, []
            for l in ls: out.append(w[k:k + len(l)]); k += len(l)
            new.append(out)
        sh.append(count(new))
    m = sum(sh) / reps
    return real, m, real / m if m else float("inf"), (1 + sum(s >= real for s in sh)) / (reps + 1)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    print("## T117: same chants, lyric words vs melody, coupling kept across barlines\n")
    al = aligned_chants(dl); lyr, mel = [], []
    for tw, vw in al:
        lyr.append([(b, tuple(w)) for w, (b, _) in zip(tw, vw)]); mel.append([(b, tuple(mx.notes(x))) for b, x in vw])
    print(f"{len(al):,} aligned chants\n\n| Layer | Kept across barlines | Kept across staff breaks |\n|---|---:|---:|")
    for n, pg in (("Lyrics (letters)", lyr), ("Melody (notes)", mel)):
        b, kb = mx.retention(pg, {"bar"}); s, ks = mx.retention(pg, {"sys"})
        print(f"| {n} | {b:.0%} ({kb:,}) | {s:.0%} ({ks:,}) |")

    print("\n## T118: Macer Floridus, one hexameter per line\n")
    rows = [l.rstrip("\n").split("\t") for l in open(Path(sys.argv[1]) / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8")][1:]
    pages = {}
    for r in rows: pages.setdefault(r[0], []).append([tuple(w) for w in re.findall(r"[a-z]+", r[-1].lower().replace("j", "i").replace("v", "u"))])
    mp = []
    for vs in pages.values(): mp += verse_pages([v for v in vs if v], per=10**6)
    mc = mx.cut_text([w for vs in pages.values() for v in vs for w in v])
    print("| Text | Lines | First info | Last info | Kept across lines |\n|---|---:|---:|---:|---:|")
    for n, pg in (("Macer, verse lines", mp), ("Macer, 8-word cuts", mc)):
        f, l = edge_info(mx.lines(pg)); k, nk = mx.retention(pg, {"line"})
        print(f"| {n} | {len(mx.lines(pg)):,} | {f:.1%} | {l:.1%} | {k:.0%} ({nk:,}) |")

    print("\n## T119: one Bible verse per line\n")
    print("| Language | Verses | First info | Last info | Kept across lines | Same words in 8-word cuts |\n|---|---:|---:|---:|---:|---:|")
    for name in vx.LANGS5:
        vs = verses(name); pg = verse_pages(vs); f, l = edge_info(mx.lines(pg)); k, _ = mx.retention(pg, {"line"})
        kc, _ = mx.retention(mx.cut_text([w for v in vs for w in v]), {"line"})
        print(f"| {name} | {len(vs):,} | {f:.1%} | {l:.1%} | {k:.0%} | {kc:.0%} |", flush=True)

    print("\n## T121: near-identical line pairs on a page (word-set Jaccard >= 0.5)\n")
    print("| Text | Pairs | Shuffled | Ratio | p |\n|---|---:|---:|---:|---:|")
    hy = hymns(dl); sets = {"Latin hymns (control)": [hy[i:i + 30] for i in range(0, len(hy), 30)]}
    for L in "AB": sets[f"Voynich {L}"] = [mx.lines([p]) for p in mx.voynich_text(L)]
    for n, pl in sets.items():
        r, m, q, p = refrains(pl); print(f"| {n} | {r} | {m:.1f} | {q:.2f} | {p:.3f} |", flush=True)

    print("\n## T122: Voynich B reset with adjusted line ends removed\n")
    print("| Lines kept | Across-line pairs | Kept across lines |\n|---|---:|---:|")
    vb = mx.voynich_text("B")
    adj = lambda l: l[-1][-1] in ("m", "g") or len(l[-1]) <= 2
    for lab, drop in (("all lines", lambda l: False), ("without -m/-g/short line ends", adj)):
        wi, ac = [], []
        for p in vb:
            ls = mx.lines([p])
            for l in ls: wi += [(a[-1], b[0]) for a, b in zip(l, l[1:])]
            ac += [(a[-1][-1], b[0][0]) for a, b in zip(ls, ls[1:]) if not drop(a)]
        sub = random.Random(1).sample(wi, len(ac))
        print(f"| {lab} | {len(ac):,} | {mx.pair_excess(ac) / mx.pair_excess(sub):.0%} |")
