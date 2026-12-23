"""T1280: per-finding input frames for the nine findings T763 flagged. Usage: t1280_frames.py DL OUT. Standard library only."""
import csv, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1280_recount as R  # noqa: E402

GL = re.compile(r"@[0-9]{3};|cth|ckh|cph|cfh|ch|sh|[a-z]")
glen = lambda w: len(GL.findall(w))
hasPF = lambda w: any("p" in g or "f" in g for g in GL.findall(w))
W = 12


def wid(r, i):
    """Physical word: (line key, token index) of the i-th accepted word."""
    return (r["key"], r["words"][i][0])


def paragraphs(rows, lang=None, keep=lambda s: True):
    out, cur = [], None
    for r in rows:
        if not r["words"] or (lang and r["lang"] != lang) or not keep(r["sec"]):
            continue
        if r["start"] or r["at"] or cur is None or cur["page"] != r["page"]:
            cur = dict(page=r["page"], sec=r["sec"], lang=r["lang"], key=r["key"], lines=[])
            out.append(cur)
        cur["lines"].append(r)
    return out


def pmap(P):
    return {p["key"]: p for p in P}


def first_of(p, k=0):
    ws = [(r["key"], t) for r in p["lines"] for t, _ in r["words"]]
    return ws[k] if len(ws) > k else None


def last_of(p):
    ws = [(r["key"], t) for r in p["lines"] for t, _ in r["words"]]
    return ws[-1] if ws else None


def compare(mo, ma, elig=lambda p: True, val=first_of):
    ks = sorted({k for k, p in mo.items() if elig(p)} | {k for k, p in ma.items() if elig(p)})
    sh = []
    for k in ks:
        a = val(mo[k]) if k in mo and elig(mo[k]) else None
        b = val(ma[k]) if k in ma and elig(ma[k]) else None
        if a != b:
            sh.append(k)
    return len(sh), len(ks)


def pages_flat(rows, keep):
    """page -> list of paragraphs (each a list of physical words), as page_paras in the reviewed frame."""
    out = {}
    for r in rows:
        if not r["words"] or not keep(r["sec"]):
            continue
        ps = out.setdefault(r["page"], [])
        if r["start"] or r["at"] or not ps:
            ps.append([])
        ps[-1] += [(r["key"], t) for t, _ in r["words"]]
    return out


def windows(pages, which):
    out = {}
    for pg, ps in pages.items():
        if len(ps) <= which or len(ps[which]) < W:
            continue
        flat = [w for p in ps for w in p]
        start = sum(len(p) for p in ps[:which])
        firsts = sorted({start + W * k for k in range(-(start // W), (len(flat) - start) // W + 1)
                         if start + W * k >= 0 and start + W * k + W <= len(flat)})
        if len(firsts) >= 2:
            out[pg] = tuple(flat[start:start + W])
    return out


def cmp_dict(do, da, f):
    ks = sorted(set(do) | set(da))
    return sum(1 for k in ks if f(do.get(k)) != f(da.get(k))), len(ks)


def loci(path, rare):
    """T294's reader: all locus types, `<->` deleted, pages in header order, plain or rare-admitting words."""
    pat = R.RARE if rare else R.PLAIN
    hdr, order, out = {}, [], {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            hdr[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); order.append(h[1]); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]); t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        ws = [(i, x) for i, x in enumerate(t.split(".")) if pat.fullmatch(x)]
        if ws:
            out.setdefault(m[1], []).append((int(m[2]), m[4], ws))
    return out, hdr, order


def catch(path):
    res = {}
    data = {}
    for nm, rare in (("o", False), ("a", True)):
        L, H, order = loci(path, rare)
        pages = [p for p in order if L.get(p)]
        first = {p: tuple((p, n, i) for n, t, ws in L[p] if t.startswith("P") for i, _ in ws)[:3] for p in pages}
        foot = {}
        for p in pages:
            par = [(n, ws) for n, t, ws in L[p] if t.startswith("P")]
            lab = frozenset((p, n, i) for n, t, ws in L[p] if t.startswith("L") for i, _ in ws)
            foot[p] = ((tuple((p, par[-1][0], i) for i, _ in par[-1][1])[-3:] if par else ()), lab)
        trans = {(p, q): (foot[p], first[q]) for p, q in zip(pages, pages[1:])}
        qend = {(p, q) for p, q in zip(pages, pages[1:]) if H[p].get("Q") != H[q].get("Q")}
        data[nm] = (trans, qend)
    to, qo = data["o"]; ta, qa = data["a"]
    win = lambda x: (x[0][0], x[1]) if x else None
    return (cmp_dict(to, ta, win), cmp_dict({k: v for k, v in to.items() if k in qo}, {k: v for k, v in ta.items() if k in qa}, win),
            cmp_dict(to, ta, lambda x: x))


def main(dl, out):
    rows = []
    def add(finding, cell, shifted, union, claim):
        rows.append((finding, cell, shifted, union, claim, f"{shifted}/{union}", "yes" if shifted * 50 > union else "no"))
    for name, f in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        path = dl / "ivtff" / f
        o, a = R.read(path, False), R.read(path, True)
        ob, ab = R.read(path, False, brace_keep=False), R.read(path, True, brace_keep=False)
        def lead(rs, lg, want):
            return {r["key"]: r for r in rs if r["words"] and r["lang"] == lg and r["lead"] == want}
        for lg in "AB":
            # F084: braceless reader, marker at the start of the text
            for want, lab in ((True, "marked-head"), (False, "unmarked")):
                mo, ma = lead(ob, lg, want), lead(ab, lg, want)
                ks = sorted(set(mo) | set(ma))
                sh = sum(1 for k in ks if R.edge(mo.get(k), "first") != R.edge(ma.get(k), "first"))
                rows.append((name, f"F084 {lg} {lab}", sh, len(ks)))
        for lg in "AB":
            Po, Pa = paragraphs(o, lg), paragraphs(a, lg)
            mo, ma = pmap(Po), pmap(Pa)
            # F159: titles of at least 4 glyphs whose length occurs among the other words
            def titles(P):
                return {glen(t) for p in P for i, r in enumerate(p["lines"]) for j, (_, t) in enumerate(r["words"]) if (i, j) != (0, 0)}
            lo, la = titles(Po), titles(Pa)
            def el(lens):
                return lambda p: glen(p["lines"][0]["words"][0][1]) >= 4 and glen(p["lines"][0]["words"][0][1]) in lens
            ks = sorted(set(mo) | set(ma)); sh = u = 0
            for k in ks:
                a1 = first_of(mo[k]) if k in mo and el(lo)(mo[k]) else None
                b1 = first_of(ma[k]) if k in ma and el(la)(ma[k]) else None
                if a1 or b1:
                    u += 1; sh += a1 != b1
            rows.append((name, f"F159 {lg} title", sh, u))
            # F203: second word of the first line when the line has 3+ words and the word has no p or f glyph
            def el2(p):
                ws = p["lines"][0]["words"]
                return len(ws) > 2 and not hasPF(ws[1][1])
            def sec_word(p):
                r = p["lines"][0]
                return wid(r, 1)
            rows.append((name, f"F203 {lg} second", *compare(mo, ma, el2, sec_word)))
        # F373: first and last words of paragraphs by layout and section
        for lg in "AB":
            mo, ma = pmap(paragraphs(o, lg)), pmap(paragraphs(a, lg))
            secs = sorted({p["sec"] for p in list(mo.values()) + list(ma.values())})
            for s in secs:
                el = lambda p, s=s: p["sec"] == s
                rows.append((name, f"F373 {lg} section-{s} first", *compare(mo, ma, el, first_of)))
                rows.append((name, f"F373 {lg} section-{s} last", *compare(mo, ma, el, last_of)))
        # F380: herbal pages with two or more paragraphs, per layout
        for lg in ("A", "B", "All"):
            def hp(rs):
                P = [p for p in paragraphs(rs, None if lg == "All" else lg) if p["sec"] == "H"]
                pages = {}
                for p in P:
                    pages.setdefault((p["lang"], p["page"]), []).append(p)
                return {k: v for k, v in pages.items() if len(v) >= 2}
            ho, ha = hp(o), hp(a)
            rows.append((name, f"F380 {lg} plant-page", *cmp_dict(ho, ha, lambda v: first_of(v[0]) if v else None)))
            lo = {p["key"]: p for v in ho.values() for p in v[1:]}; la = {p["key"]: p for v in ha.values() for p in v[1:]}
            rows.append((name, f"F380 {lg} plant-later", *cmp_dict(lo, la, lambda p: first_of(p) if p else None)))
        # F415: window frames on all pages of a section group
        H_ = lambda s: s == "H"; O_ = lambda s: s not in ("H", "?")
        for lab, keep, which in (("herb-1", H_, 0), ("herb-2", H_, 1), ("other-1", O_, 0)):
            wo, wa = windows(pages_flat(o, keep), which), windows(pages_flat(a, keep), which)
            rows.append((name, f"F415 All {lab}", *cmp_dict(wo, wa, lambda w: w[0] if w else None)))
            rows.append((name, f"F415 All {lab}-window", *cmp_dict(wo, wa, lambda w: w)))
        c = catch(path)
        rows.append((name, "F296 All catch", *c[0]))
        rows.append((name, "F296 All catch-quire", *c[1]))
        rows.append((name, "F296 All catch with label pool", *c[2]))
    return rows


if __name__ == "__main__":
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = main(dl, out)
    with open(out / "frame_counts.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "cell", "shifted", "union", "share"])
        for r in rows:
            w.writerow([r[0], r[1], r[2], r[3], f"{r[2] / r[3]:.5f}" if r[3] else ""])
            print(r[0], r[1], f"{r[2]}/{r[3]}")
