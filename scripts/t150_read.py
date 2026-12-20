"""T150 (exploratory): f103v read as Custodi me Domine, and three checks of that word key.
Usage: t150_read.py REPO BIBLES WORK DL"""
import csv, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t149_lord_match import paras  # noqa: E402
from t063_two_processes import spearman  # noqa: E402

def lyrics(dl):
    csv.field_size_limit(10**8); seen, out = set(), []
    for r in csv.DictReader(open(dl / "cantus/csv/chant.csv", encoding="utf-8")):
        w = tuple(re.findall(r"[a-z]+", r["full_text"].lower().replace("j", "i").replace("v", "u")))
        if len(w) >= 8 and w not in seen: seen.add(w); out.append((w, r["cantus_id"]))
    return out

def checks(vw, lw, vc, lc, vbig, lbig):
    pairs = list(zip(vw, lw)); key = {}
    by_lat = {}
    for v, l in pairs: by_lat.setdefault(l, set()).add(v)
    consistent = all(len(s) == 1 for s in by_lat.values())
    for v, l in pairs: key.setdefault(v, l)
    uniq = list(key.items())
    rho = spearman([vc[v] for v, _ in uniq], [lc[l] for _, l in uniq]) if len(uniq) >= 4 else float("nan")
    tr = [(key[a], key[b]) for a, b in vbig if a in key and b in key]
    reuse = sum(1 for t in tr if t in lbig) / len(tr) if tr else float("nan")
    return consistent, rho, reuse, len(tr), by_lat

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    PL = paras(zl_lines(Path(sys.argv[1])), "B")
    vw = next(ws for pg, ws in PL if pg == "f103v" and len(ws) == 17 and ws[2] == ws[12] == "ol")[:13]
    P = {}
    for pg, ws in PL: P.setdefault(pg, []).extend(ws)
    L = lyrics(dl); lc = Counter(w for t, _ in L for w in t); lbig = {b for t, _ in L for b in zip(t, t[1:])}
    target = next(t for t, cid in L if cid == "g00871" and "custodi" in t and len(t) == 13)
    vb = [ws for _, ws in PL]; vc = Counter(w for ws in vb for w in ws); vbig = [b for ws in vb for b in zip(ws, ws[1:])]
    print("## The reading\n\n| # | Voynich | Latin | English | Voynich B tokens | Cantus tokens |\n|---:|---|---|---|---:|---:|")
    eng = "keep me Lord from (the) hand (of the) sinner and from men wicked deliver me Lord".split()
    eng = ["keep", "me", "Lord", "from", "hand", "of-sinner", "and", "from", "men", "wicked", "deliver", "me", "Lord"]
    for i, (v, l) in enumerate(zip(vw, target)):
        print(f"| {i + 1} | {v} | {l} | {eng[i]} | {vc[v]} | {lc[l]:,} |")
    ok, rho, reuse, n, by_lat = checks(vw, target, vc, lc, vbig, lbig)
    print(f"\nConsistency: {'holds' if ok else 'fails'}; " + "; ".join(f"{l} -> {', '.join(sorted(s))}" for l, s in by_lat.items() if len(s) > 1))
    rnd = random.Random(1); pool = [t for t, _ in L if 13 <= len(t) <= 22]; ctrl = []
    for _ in range(200):
        t = rnd.choice(pool); ctrl.append(checks(vw, t[:13], vc, lc, vbig, lbig))
    cr = sorted(c[1] for c in ctrl if c[1] == c[1]); cu = sorted(c[2] for c in ctrl if c[2] == c[2])
    pr = sum(x >= rho for x in cr) / len(cr); pu = sum(x >= reuse for x in cu) / len(cu) if cu else float("nan")
    print(f"\n| Check | This key | Random-chant keys (median, 95th pct) | Share of controls >= this key |\n|---|---:|---:|---:|")
    print(f"| Frequency rho | {rho:+.2f} | {cr[len(cr) // 2]:+.2f}, {cr[int(0.95 * len(cr))]:+.2f} | {pr:.0%} |")
    print(f"| Translated B bigrams attested in Cantus | {reuse:.0%} of {n} | {cu[len(cu) // 2]:.0%}, {cu[int(0.95 * len(cu))]:.0%} | {pu:.0%} |")
    print(f"| Latin repeat keeps one Voynich word | {'yes' if ok else 'no'} | {sum(c[0] for c in ctrl)} of 200 controls yes | |")
    print("\n## The key applied to the first lines of f103v and to f104r\n")
    key = {}
    for v, l in zip(vw, target): key.setdefault(v, l)
    for pg in ("f103v", "f104r"):
        ws = P.get(pg, [])[:60]
        print(f"{pg}: " + " ".join(key.get(w, "·") for w in ws))
        print(f"{' ' * len(pg)}  ({sum(w in key for w in ws)} of {len(ws)} words have a reading)\n")
