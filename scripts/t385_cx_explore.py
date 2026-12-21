"""T385c exploratory: what concentrates the high-scoring B one-offs by page? Delta per class (T385c') with paragraph first lines kept or dropped,
and by section. Descriptive, no decision rule. Usage: t385_cx_explore.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_hapax_explore as E  # noqa: E402
from nulls_hapax_confirm import lines_from  # noqa: E402
from t385_c_codenames import T, tokshare_of  # noqa: E402
from t385_cp_codenames import class_delta  # noqa: E402

if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo); outp = Path(sys.argv[5])
    md = ["# T385c exploratory: where the high-scoring one-offs concentrate\n", "Delta per class as in T385c' (200 low subsamples). Tokens scored on the full B text; "
          "the high/low split and the page shares are taken within each subset.\n",
          "| Transcription | Subset | Hapax tokens | Delta hapax | Delta rare | Hapax tokens in first lines |", "|---|---|---:|---:|---:|---:|"]
    for name, rows in (("ZL", T.zl_lines(repo)), ("IT2a", lines_from(repo / "voynich_20261028/data/IT2a-n.txt"))):
        P = T.build(rows, "B", hdr); tc = collections.Counter(w for p in P for l in p["lines"] for w in l); sec = {p["page"]: p["sec"] for p in P}
        first = []
        for p in P:
            for li, l in enumerate(p["lines"]): first += [li == 0] * max(len(l) - 2, 0)
        toks = [(pg, sum(v), tc[w], f) for (w, pg, v), f in zip(E.token_sides(P), first)]
        for nm, keep in (("all", lambda t: True), ("first lines dropped", lambda t: not t[3]), ("first lines only", lambda t: t[3]),
                         ("S pages", lambda t: sec[t[0]] == "S"), ("non-S pages", lambda t: sec[t[0]] != "S")):
            sub = [t for t in toks if keep(t)]; cnt = collections.Counter(); r = random.Random(7)
            for t in sub: cnt[t[0]] += 1
            tot = sum(cnt.values()); ts = {p: c / tot for p, c in cnt.items()}
            H = [(t[0], t[1]) for t in sub if t[2] == 1]; R = [(t[0], t[1]) for t in sub if 2 <= t[2] <= 4]
            md.append(f"| {name} | {nm} | {len(H)} | {class_delta(H, ts, r, 200):+.2f} | {class_delta(R, ts, r, 200):+.2f} | {sum(t[3] for t in sub if t[2] == 1) / max(len(H), 1):.2f} |")
            print(md[-1], file=sys.stderr, flush=True)
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
