"""T456 step 1: which definition reproduces Rozanova & Temerev's edge MI and singleton share on ZL.
Usage: t456_replicate.py REPO BIBLES WORK DL OUT.md"""
import random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import gates as G  # noqa: E402

TOKS = {"paper": re.compile(r"cth|ckh|cph|cfh|ch|sh|iin|in|ee|[a-z]"), "gate": re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]"),
        "chars": re.compile(r"[a-z]")}


def loci(path, labels=False):
    """Lines of EVA word strings from an IVTFF file: paragraph loci, or every locus."""
    kind = r"[A-Z]\w?" if labels else r"P\w?"
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<f\d+[rv]\d?\.\d+,[@+*=~&]?" + kind + r">\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[1]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if ws: yield ws


def line_excess(lines, reps=100, seed=0):
    """Edge MI minus its mean over shuffles of the word order inside each line."""
    rnd = random.Random(seed)
    null = sum(G.edge_mi([rnd.sample(l, len(l)) for l in lines]) for _ in range(reps)) / reps
    return G.edge_mi(lines) - null


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]), Path(sys.argv[5])
    zl = repo / "voynich_20261028/data/ZL3b-n.txt"
    rows = ["## T456 step 1: replication on ZL", "",
            "| Loci | Lines | Units | Tokens | Raw MI | Pair-shuffle excess | Within-line excess | Types | Singletons |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for labels in (False, True):
        W = list(loci(zl, labels))
        for minw in (1, 4):
            for tk, rx in TOKS.items():
                L = [[rx.findall(w) for w in ln] for ln in W if len(ln) >= minw]
                total = sum(map(len, L))
                for n in (total, 32747):
                    T = G.first(L, n)
                    rows.append(f"| {'all' if labels else 'paragraph'} | >= {minw} words | {tk} | {sum(map(len, T)):,} | {G.edge_mi(T):.3f} | "
                                f"{G.edge_excess(T):.3f} | {line_excess(T):.3f} | {len(set(tuple(w) for l in T for w in l)):,} | {G.singleton_share(T):.3f} |")
                    print(rows[-1], flush=True)
    out.write_text("\n".join(rows) + "\n")
