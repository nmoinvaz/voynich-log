"""T413d2 (exploratory, after T413d's result was seen): is the page head's p/f excess only its first word?
Same pages, null and draws as T413d. m1a = p/f share of the head line's first word alone (p, f, cph, cfh units); m1b = p/f share of the
rest of the line (first word left out). Descriptive only.
Usage: t413d2_page_head_parts.py REPO BIBLES WORK DL OUT.md"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t328_gap_junction import lines  # noqa: E402
from t413d_page_head import PF, heads, m1, test  # noqa: E402


def first(ws): return m1(ws[:1])
def rest(ws): return m1(ws[1:])
def initial(ws): return float(bool(ws) and ws[0][0] in PF)


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(4135)
    md = ["## T413d2 (exploratory): where in the page head is the p/f excess?\n",
          "| Text | Layout | Pages | Measure | Page head / later heads | D (null) | p upper |", "|---|---|---:|---|---|---|---:|"]
    for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
        L = lines(repo / f"voynich_20261028/data/{f}.txt")
        for lg in "AB":
            H, _ = heads([l for l in L if l[0] == lg])
            for name, fn in (("first word starts with p/f", initial), ("p/f share, first word", first), ("p/f share, rest of line", rest)):
                ph = sum(fn(H[p][0]) for p in H) / len(H); lh = sum(fn(h) for p in H for h in H[p][1:]) / sum(len(H[p]) - 1 for p in H)
                obs, nm, pu, _ = test(H, fn, r)
                md.append(f"| Voynich {k} | {lg} | {len(H)} | {name} | {ph:.3f} / {lh:.3f} | {obs:+.3f} ({nm:+.3f}) | {pu:.4f} |")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
