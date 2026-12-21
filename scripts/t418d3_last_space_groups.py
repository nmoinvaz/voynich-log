"""T418d3 (exploratory, after T418d2's rows were seen; ZL only, since IT2a marks no uncertain spaces in its text): is the last space
uncertain only in lines that reach the margin?
Groups as T418c2: N = non-final paragraph lines (not paragraph-first), FF = paragraph-final lines with fill >= .85, SF = paragraph-final
lines with fill <= .6; no drawing gaps. For the gap before the last word (k1) and for mid gaps (as T418d: not the first gap, not k1 or
k2), the Mantel-Haenszel odds ratio of an uncertain space in N against FF and against SF, strata page x left last glyph x right first
glyph x right word length (1-2, 3-4, 5+). Squeezing at the margin predicts N's and FF's last spaces alike and SF's fewer; a habit of
lines that continue predicts FF like SF. Mid gaps check that the groups do not differ in marking overall. 95% CIs: pages resampled
(1000 draws). No verdict.
Usage: t418d3_last_space_groups.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t162_169 import mh  # noqa: E402
from t418c2_line_end_groups import group  # noqa: E402
from t418c_short_line_end import full_lines  # noqa: E402
from t418d_margin_squeeze import lb  # noqa: E402

NBOOT, SEED = 1000, 41843


def records(L, lgs):
    by = collections.defaultdict(list)
    for l in L:
        if l["lg"] in lgs and not l["plast"]: by[l["page"]].append(l["chars"])
    med = {p: statistics.median(v) for p, v in by.items()}; out = []
    for l in L:
        if l["lg"] not in lgs or l["gap"] or l["page"] not in med: continue
        g = group(l, med)
        if not g: continue
        t = l["toks"]; n = len(t)
        for j in range(2, n):
            (_, a), (s, b) = t[j - 1], t[j]
            if a is None or b is None or s not in (".", ","): continue
            pos = "k1" if j == n - 1 else "k2" if j == n - 2 else "mid"
            if pos != "k2": out.append((l["page"], g, pos, (l["page"], a[-1], b[0], lb(len(b))), s == ","))
    return out


def odds(R, pos, ref):
    st = collections.defaultdict(lambda: [0, 0, 0, 0])
    for p, g, ps, c, u in R:
        if ps != pos or g not in ("N", ref): continue
        st[c][(0 if u else 1) if g == "N" else (2 if u else 3)] += 1
    return mh([tuple(v) for v in st.values()])


def ci(R, pos, ref, r):
    by = collections.defaultdict(list)
    for x in R: by[x[0]].append(x)
    pages = sorted(by); v = []
    for _ in range(NBOOT):
        B = []
        for k, p in enumerate(r.choice(pages) for _ in pages): B += [(x[0], x[1], x[2], (k,) + x[3], x[4]) for x in by[p]]
        v.append(odds(B, pos, ref))
    v.sort(); return v[int(.025 * NBOOT)], v[int(.975 * NBOOT) - 1]


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = full_lines(repo / "voynich_20261028/data/ZL3b-n.txt")
    md = ["## T418d3 (exploratory, ZL): is the last space uncertain only in lines that reach the margin?\n",
          "Mantel-Haenszel odds ratio of an uncertain space in non-final lines (N) against full (FF) or short (SF) paragraph-final lines, "
          "same page and glyph context. Above 1: N's spaces more often uncertain.\n",
          "| Layout | Uncertain rate at k1: N / FF / SF (gaps) | k1: N vs FF (CI) | k1: N vs SF (CI) | mid: N vs FF (CI) | mid: N vs SF (CI) |",
          "|---|---|---|---|---|---|"]
    for lgs, lab in ((("A", "B"), "A+B"), (("A",), "A"), (("B",), "B")):
        R = records(ZL, lgs); cells = []
        rate = {g: (sum(x[4] for x in R if x[1] == g and x[2] == "k1"), sum(1 for x in R if x[1] == g and x[2] == "k1")) for g in ("N", "FF", "SF")}
        for pos in ("k1", "mid"):
            for ref in ("FF", "SF"):
                lo, hi = ci(R, pos, ref, r); cells.append(f"{odds(R, pos, ref):.2f} ({lo:.2f} to {hi:.2f})")
        md.append(f"| {lab} | " + " / ".join(f"{u / max(n, 1):.3f} ({n})" for u, n in rate.values()) + " | " + " | ".join(cells) + " |")
        print(md[-1], file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
