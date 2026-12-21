"""T397: which column of the word carries the page's topic? A scribe encoding content (one plant per herbal page) puts it in the
columns that change from page to page; columns set by the neighbors (the junction ends) should carry little of it. In Latin the stem
carries the topic and the ending the grammar.
Page specificity of a slot: PS = (MI(slot value; page) - MI with page labels shuffled across tokens, mean of 20) / H(slot), over
conforming tokens (T395 slots). Same for a word's first two and last two units (words of 4+ units) beside Latin, Italian and German
letters with Bible chapters as pages (descriptive).
Labels per cell: "content in the core" if PS(core) >= 1.5 x max(PS crust prefix, PS crust suffix); "content in the ends" if that max
>= 1.5 x PS(core); otherwise "spread".
Rule, fixed before running. Controls on each Voynich cell: negative, core values shuffled across the cell, |PS(core)| <= .005;
positive, half the non-empty cores on each page set to that page's own randomly drawn core, labeled "content in the core". Voynich
(ZL, IT2a x A, B): a label holds if all four cells share it; otherwise undecided. The Timm generator text (29-line pages) is
reported.
Usage: t397_slot_topic.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import vx  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t395_slot_columns import H, SLOTS, parse  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
NSH, SEED, PLANT = 20, 397, .5


def ps(vals, pages, rnd):
    def mi(p): return H(collections.Counter(vals)) + H(collections.Counter(p)) - H(collections.Counter(zip(vals, p)))
    h = H(collections.Counter(vals)); null = sum(mi(rnd.sample(pages, len(pages))) for _ in range(NSH)) / NSH
    return (mi(pages) - null) / h if h else 0.


def slot_map(toks, rnd):
    """toks: (page, slots)."""
    pages = [p for p, _ in toks]; return [ps([s[i] for _, s in toks], pages, rnd) for i in range(5)]


def label(m):
    core, ends = m[2], max(m[0], m[4])
    return "content in the core" if core >= 1.5 * ends else "content in the ends" if ends >= 1.5 * core else "spread"


def headtail(words_pages, rnd):
    t = [(p, tuple(w)) for p, w in words_pages if len(w) >= 4]; pages = [p for p, _ in t]
    return ps([w[:2] for _, w in t], pages, rnd), ps([w[-2:] for _, w in t], pages, rnd)


def bible_pages(bib, lang):
    import xml.etree.ElementTree as ET
    out = []
    root = ET.parse(bib / f"{lang}.xml").getroot()
    for ch in root.iter():
        if ch.get("type") == "chapter":
            cid = ch.get("id")
            for seg in ch.iter():
                if seg.text and seg.get("type") == "verse":
                    for w in seg.text.split():
                        s = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if "a" <= c <= "z")
                        if s: out.append((cid, s))
        if len(out) > 60000: break
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    cells, raw = {}, {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB":
            ws = [(l[1], list(w)) for l in L if l[0] == lg for w in l[2]]; raw[f"{k} {lg}"] = ws
            cells[f"{k} {lg}"] = [(p, s) for p, s in ((p, parse(w)) for p, w in ws) if s]
    md = ["## T397: which column carries the page's topic?\n", "PS = page information beyond shuffled pages, over the slot's entropy.\n",
          "| Text | " + " | ".join(SLOTS) + " | Label | First 2 units | Last 2 units |", "|---|" + "---:|" * 5 + "---|---:|---:|"]
    ok, labs = True, set()
    for name, toks in cells.items():
        m = slot_map(toks, rnd); h, t = headtail(raw[name], rnd); labs.add(label(m))
        md.append(f"| Voynich {name} | " + " | ".join(f"{x:.3f}" for x in m) + f" | {label(m)} | {h:.3f} | {t:.3f} |")
        cores = [s[2] for _, s in toks]; neg = [(p, s[:2] + (c,) + s[3:]) for (p, s), c in zip(toks, rnd.sample(cores, len(cores)))]
        nps = ps([s[2] for _, s in neg], [p for p, _ in neg], rnd)
        nonempty = [c for c in cores if c]; pick = {p: rnd.choice(nonempty) for p, _ in toks}
        pos = [(p, s[:2] + (pick[p],) + s[3:]) if s[2] and rnd.random() < PLANT else (p, s) for p, s in toks]
        pm = slot_map(pos, rnd); good = abs(nps) <= .005 and label(pm) == "content in the core"; ok &= good
        md.append(f"| control: {name} cores shuffled / planted | | | {nps:.3f} / {pm[2]:.3f} | | | {label(pm)} ({'pass' if good else 'FAIL'}) | | |")
    tl = [l for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") and l.strip()]
    tw = [(i // 29, vx.glyphs(w)) for i, l in enumerate(tl) for w in l.split() if w.isalpha()]
    tt = [(p, s) for p, s in ((p, parse(w)) for p, w in tw) if s]; m = slot_map(tt, rnd); h, t = headtail(tw, rnd)
    md.append(f"| Timm generator (29-line pages) | " + " | ".join(f"{x:.3f}" for x in m) + f" | {label(m)} | {h:.3f} | {t:.3f} |")
    md += ["\n| Language (Bible chapters as pages) | First 2 letters | Last 2 letters |", "|---|---:|---:|"]
    for lg in ("Latin", "Italian", "German"):
        bp = bible_pages(bib, lg); h, t = headtail(bp, rnd); md.append(f"| {lg} | {h:.3f} | {t:.3f} |")
    verdict = "control-failed" if not ok else labs.pop() if len(labs) == 1 else "undecided"
    md.append(f"\nControls: {'pass' if ok else 'FAIL'}. Verdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
