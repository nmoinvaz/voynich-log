"""T409: do labels close? 92-96% of running-text words end in a closing glyph (y n r l m s g; STRUCTURE item 10). A label stands alone
beside a drawing, with no next word. If the closer belongs to the word itself, labels close as often as text; if the next word or the
sentence supplies it (a junction ending or a syntactic suffix), labels close less.
Label words = words of label loci (locus type L*); text words = words of paragraph, ring and circle loci (P*, R*, C*). Words of 2+
glyphs made only of [a-z]. Matched null: each label word paired with a random text word from pages of the same illustration type ($I),
or of the same language ($L) when that type has under 300 text words; 2000 draws; 99% interval of the closer share.
Rule, fixed before running. Per transcription: labels close as text if their closer share lies inside the matched 99% interval; less
if below; more if above. Verdict: the same answer in ZL and IT2a, else undecided. Per-closer shares are descriptive.
Usage: t409_label_closers.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from anomaly_map import headers  # noqa: E402

G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CLOSE = set("ynrlmsg"); NDRAW, SEED = 2000, 409
LOC = re.compile(r"<(f\w+?)\.(\d+),[@+=*&~]?([A-Z])\w*>\s*(.*)")


def words(path):
    out = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        m = LOC.match(raw)
        if not m: continue
        s = re.sub(r"<!.*?>", "", m[4]); s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s)
        s = s.replace("<->", ".").replace("{", "").replace("}", ""); s = re.sub(r"<[^>]*>", "", s)
        for w in re.split(r"[.,]", s):
            if re.fullmatch(r"[a-z]+", w):
                g = tuple(G.findall(w))
                if len(g) >= 2: out.append((m[1], m[3], g))
    return out


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); hdr = headers(repo); r = random.Random(SEED)
    md = ["## T409: do labels close?\n", "Closer = last glyph y, n, r, l, m, s or g. Labels: L loci. Text: P, R, C loci. Matched by illustration type "
          f"(language when the type has under 300 text words), {NDRAW} draws.\n",
          "| Transcription | Label words | Labels closing | Matched text | 99% interval | Answer |", "|---|---:|---:|---:|---|---|"]
    ans, desc = {}, []
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        W = words(repo / f"voynich_20261028/data/{f}.txt")
        lab = [(pg, g) for pg, t, g in W if t == "L"]; txt = [(pg, g) for pg, t, g in W if t in "PRC"]
        byI, byL = collections.defaultdict(list), collections.defaultdict(list)
        for pg, g in txt:
            h = hdr.get(pg, {}); byI[h.get("I")].append(g); byL[h.get("L")].append(g)
        pools = []
        for pg, g in lab:
            h = hdr.get(pg, {}); p = byI.get(h.get("I"), [])
            pools.append(p if len(p) >= 300 else byL.get(h.get("L")) or [x for _, x in txt])
        obs = sum(g[-1] in CLOSE for _, g in lab) / len(lab)
        null = sorted(sum(r.choice(p)[-1] in CLOSE for p in pools) / len(lab) for _ in range(NDRAW))
        lo, hi = null[int(.005 * NDRAW)], null[int(.995 * NDRAW) - 1]; mean = sum(null) / NDRAW
        a = "as text" if lo <= obs <= hi else "less" if obs < lo else "more"; ans[k] = a
        md.append(f"| {k} | {len(lab)} | {obs:.3f} | {mean:.3f} | {lo:.3f}-{hi:.3f} | {a} |")
        lc = collections.Counter(g[-1] if g[-1] in CLOSE else "other" for _, g in lab)
        mc = collections.Counter(r.choice(p)[-1] if True else None for p in pools for _ in range(20))
        mc = collections.Counter(x if x in CLOSE else "other" for x in mc.elements())
        n1, n2 = sum(lc.values()), sum(mc.values())
        desc.append(f"| {k} | " + " | ".join(f"{lc[c] / n1:.2f} / {mc[c] / n2:.2f}" for c in ("y", "n", "l", "r", "m", "s", "g", "other")) + " |")
        fc = collections.Counter(g[0] for _, g in lab); tc = collections.Counter(r.choice(p)[0] for p in pools for _ in range(20))
        desc.append(f"| {k} first glyph | " + ", ".join(f"{x} {c / n1:.2f} ({tc[x] / n2:.2f})" for x, c in fc.most_common(6)) + " | | | | | | | |")
    verdict = ans["ZL"] if ans["ZL"] == ans["IT"] else "undecided"
    md += ["", f"Verdict: labels close {verdict}." if verdict != "undecided" else "Verdict: undecided.", "",
           "Per closer, label share / matched text share (descriptive):\n", "| | y | n | l | r | m | s | g | other |", "|---|---|---|---|---|---|---|---|---|"] + desc
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
