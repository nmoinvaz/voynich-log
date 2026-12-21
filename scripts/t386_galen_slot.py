"""T386 test 1: a Galen degree slot at the head of herbal pages ("calida est et sicca in secundo gradu"), allowing what archive S129
did not: homophone spellings and ends that adapt to the neighbours (word cores, first and last glyph removed).
Statistic T: windows of the first W words of a paragraph, one per page. h(x) = pages whose window holds unit x; E(x) = its expectation
when any of the page's W-word blocks (aligned on that paragraph start) plays the window; null: a random block per page (NNULL draws).
v2: v1 drew null windows only outside the head, so head-only words had E = 0 and the Bible control failed (z 4.8). T = sum of the TOPK largest h(x) - E(x), per page; z against the null
draws scored the same way. Contexts: herbal page heads; herbal second-paragraph heads; page heads outside the herbal section.
D = T(herbal page heads) - max(T of the two other contexts), each on random subsets of N0 pages (SUBS subsets, mean).
Controls: Pliny NH 20-27 chapters poured into the Voynich herbal layout, plain and with the formula planted at the head
(probability .8, a 7-word formula after the first 1-3 words; plain spelling, or 3 homophones with randomised end letters);
Latin Bible 200-word chunks poured the same way (negative).
Usage: t386_galen_slot.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [control]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t386_common import bible_words, load, pliny_words  # noqa: E402

W, TOPK, NNULL, N0, SUBS, SEED = 12, 16, 200, 40, 20, 386
Q1, Q2, DEG = ("calida", "frigida"), ("sicca", "humida"), ("primo", "secundo", "tertio", "quarto")


def unit(w, mode):
    w = tuple(w)
    if mode == "whole": return w
    return w[1:-1] if len(w) >= 3 else None


def page_paras(L, sec, keep):
    """page -> list of paragraphs (lists of words), in order, for pages whose section passes keep."""
    out = collections.OrderedDict()
    for l, s in zip(L, sec):
        if not keep(s): continue
        ps = out.setdefault(l[1], [])
        if l[4] or not ps: ps.append([])
        ps[-1] += [tuple(w) for w in l[2]]
    return out


def windows(pages, which):
    """Per page, the page's W-word blocks aligned on the start of paragraph `which` (0 page head, 1 second paragraph): (blocks, index of
    the target block). The null lets any block play the target, so the test block is exchangeable with the others under no position effect."""
    out = []
    for ps in pages.values():
        if len(ps) <= which or len(ps[which]) < W: continue
        flat = [w for p in ps for w in p]; start = sum(len(p) for p in ps[:which])
        firsts = sorted({start + W * k for k in range(-(start // W), (len(flat) - start) // W + 1) if start + W * k >= 0 and start + W * k + W <= len(flat)})
        if len(firsts) >= 2: out.append(([flat[s:s + W] for s in firsts], firsts.index(start)))
    return out


def tstat(items, mode, r):
    def hits(wins):
        h = collections.Counter()
        for win in wins: h.update({u for u in (unit(w, mode) for w in win) if u is not None})
        return h
    U = [[{u for u in (unit(w, mode) for w in b) if u is not None} for b in blocks] for blocks, _ in items]
    E = collections.Counter()
    for bl in U:
        for b in bl:
            for u in b: E[u] += 1 / len(bl)
    obs = collections.Counter()
    for bl, (_, i) in zip(U, items): obs.update(bl[i])
    nulls = []
    for _ in range(NNULL):
        h = collections.Counter()
        for bl in U: h.update(bl[r.randrange(len(bl))])
        nulls.append(h)
    n = len(items)
    top = lambda h: sum(sorted((c - E[k] for k, c in h.items()), reverse=True)[:TOPK]) / n
    t = top(obs); tn = [top(h) for h in nulls]
    best = sorted(((c - E[k], k) for k, c in obs.items()), reverse=True)[:6]
    return t, (t - statistics.mean(tn)) / (statistics.pstdev(tn) or 1e-9), best


def subset_t(items, mode, r):
    if len(items) <= N0: return tstat(items, mode, r)[0]
    return statistics.mean(tstat(r.sample(items, N0), mode, r)[0] for _ in range(SUBS))


def pour_pages(pages, chunks):
    """One chunk per page, laid into the page's paragraphs and cut at the page's word count."""
    out = collections.OrderedDict()
    for (pg, ps), ch in zip(pages.items(), chunks):
        it = iter(ch); new = []
        for p in ps:
            q = [tuple(w) for w in (next(it, None) for _ in p) if w]
            if q: new.append(q)
        out[pg] = new
    return out


def plant(pages, homo, r):
    out = collections.OrderedDict()
    for pg, ps in pages.items():
        ps = [list(p) for p in ps]
        if ps and r.random() < .8:
            f = [r.choice(Q1), "est", "et", r.choice(Q2), "in", r.choice(DEG), "gradu"]; s = r.randint(1, 3)
            if homo: f = [r.choice("bdg") + x + str(r.randrange(3)) + r.choice("lmn") for x in f]
            p0 = ps[0]
            for i, x in enumerate(f):
                if s + i < len(p0): p0[s + i] = tuple(x)
        out[pg] = ps
    return out


def chapters(dl):
    """Pliny NH 20-27 chapters (as T373)."""
    from t373_herbal_names import latin, tei_chapters
    return [c for c in (latin(x) for x in tei_chapters(Path(dl) / "pliny/phi0978.phi001.perseus-lat2.xml", range(20, 28))) if len(c) >= 40]


if __name__ == "__main__":
    import mx
    mx.setup(sys.argv[1], sys.argv[4])
    repo, bib, dl, src, outp = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[4], sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L, sec = load(repo, src); H = page_paras(L, sec, lambda s: s == "H"); O = page_paras(L, sec, lambda s: s not in ("H", "?"))
    ch = chapters(dl); bw = bible_words(bib, "Latin"); bc = [bw[i:i + 200] for i in range(0, len(bw) - 200, 200)]
    texts = [("Pliny poured (plain)", "base", pour_pages(H, ch)), ("Pliny + formula, plain spelling", "pos", plant(pour_pages(H, ch), False, r)),
             ("Pliny + formula, 3 homophones, ends varied", "pos2", plant(pour_pages(H, ch), True, r)), ("Latin Bible chunks poured", "neg", pour_pages(H, bc))]
    md = [f"## T386 test 1: a Galen degree slot at the head of herbal pages ({src})\n",
          f"Window: first {W} words of a paragraph; T = summed excess page hits of the top {TOPK} units over the page's {W}-word blocks "
          f"aligned on that paragraph start (v2; null: a random block per page, {NNULL} draws), per page; z against those draws. D = T(page heads) - max(T other contexts) on {N0}-page subsets "
          f"({SUBS} subsets).\n", "| Text | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |", "|---|---|---:|---:|---:|---:|---|"]
    res = {}
    for mode in ("core", "whole"):
        for name, kind, pages in texts:
            it = windows(pages, 0); t, z, best = tstat(it, mode, r); ts = subset_t(it, mode, r); res[(kind, mode)] = (t, z, ts)
            md.append(f"| {name} | {mode} | {len(it)} | {t:.3f} | {z:.1f} | {ts:.3f} | {', '.join(''.join(map(str, k)) + f' {v:.1f}' for v, k in best[:4])} |")
            print(md[-1], file=sys.stderr, flush=True)
    ok = res[("pos", "core")][1] >= 4 and res[("pos", "whole")][1] >= 4 and res[("pos2", "core")][1] >= 4 and res[("neg", "core")][1] < 3 and res[("neg", "whole")][1] < 3
    dpos = {"core": res[("pos2", "core")][2] - res[("base", "core")][2], "whole": res[("pos", "whole")][2] - res[("base", "whole")][2]}
    verdicts = {}
    if ok and sys.argv[7:] != ["control"]:
        md += ["", "| Voynich context | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |", "|---|---|---:|---:|---:|---:|---|"]
        for mode in ("core", "whole"):
            vals = {}
            for name, pages, which in (("herbal page heads", H, 0), ("herbal second-paragraph heads", H, 1), ("other sections' page heads", O, 0)):
                it = windows(pages, which); t, z, best = tstat(it, mode, r); ts = subset_t(it, mode, r); vals[name] = (t, z, ts)
                md.append(f"| {name} | {mode} | {len(it)} | {t:.3f} | {z:.1f} | {ts:.3f} | {', '.join('.'.join(k) if mode == 'whole' else '-' + ''.join(k) + '-' for v, k in best[:4])} |")
                print(md[-1], file=sys.stderr, flush=True)
            d = vals["herbal page heads"][2] - max(vals["herbal second-paragraph heads"][2], vals["other sections' page heads"][2]); zh = vals["herbal page heads"][1]
            v = "supported" if zh >= 4 and d >= .5 * dpos[mode] else "refuted" if d <= .25 * dpos[mode] or zh < 2 else "undecided"
            verdicts[mode] = (d, v)
    md += ["", f"- Controls (formula found at z >= 4, plain in both modes and homophones in core mode; Bible chunks z < 3): {'pass' if ok else 'FAIL'}.",
           f"- Planted formula's added excess on subsets over plain Pliny (core: homophone version; whole: plain spelling, since the homophone version randomises whole forms): core {dpos['core']:.3f}, whole {dpos['whole']:.3f}.",
           "- Rule, fixed before the run: per mode, supported if herbal page heads reach z >= 4 and D >= half the planted excess; refuted if "
           "D <= a quarter of it or z < 2; else undecided. Core mode is primary; both transcriptions."]
    md += [f"- Voynich {m}: D = {d:+.3f}; {v}" for m, (d, v) in verdicts.items()] or [f"- Verdict: {'control-failed' if not ok else 'controls only'}"]
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
