"""T403: was the Voynich written by a dyslexic scribe? Dyslexic spelling leaves one-edit misspellings of common words, and among them
swapped neighbors (form/from, was/saw) and mirrored letters, which a fixed spelling system does not produce.
On the first 10,000 tokens of each text: base types = types with >= 5 tokens. For every type at one edit from a base type, the edit is
classed as transposition of two adjacent symbols, substitution, or insertion/deletion. T = transposition pairs / all one-edit pairs.
Texts: Voynich ZL and IT2a, A and B paragraph text; Latin, Italian and German Bibles, plain and with dyslexic-style errors in 10% of
words (T402's error model: mirror swaps b/d, p/q, n/u, m/w; adjacent transposition; dropped letter; doubled letter); Timm's generator.
Rule, fixed before running. Control: each language with errors has T >= 2x its plain T and >= .03, else control-failed.
Voynich: dyslexic-like if ZL A and ZL B both have T >= the lowest T among the languages with errors; not dyslexic-like if both are <=
the highest T among the plain languages; else undecided. IT2a rows are a replication check.
Usage: t403_dyslexic.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t392_cv_language import norm  # noqa: E402
from t402_end_lock import dyslexic  # noqa: E402

NT, MINB, SEED = 10000, 5, 403
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def edits(ws):
    c = collections.Counter(ws[:NT]); base = {t for t, n in c.items() if n >= MINB}; pairs = {}
    wild = collections.defaultdict(set)
    for b in base:
        for i in range(len(b)): wild[(len(b), i, b[:i] + b[i + 1:])].add(b)
    for v in c:
        for i in range(len(v) - 1):
            s = v[:i] + (v[i + 1], v[i]) + v[i + 2:]
            if s != v and s in base: pairs[(s, v)] = "T"
        for i in range(len(v)):
            for b in wild.get((len(v), i, v[:i] + v[i + 1:]), ()):
                if b != v: pairs.setdefault((b, v), "S")
            d = v[:i] + v[i + 1:]
            if d in base: pairs.setdefault((d, v), "I")
    for b in base:
        for i in range(len(b)):
            d = b[:i] + b[i + 1:]
            if d in c and d != b: pairs.setdefault((b, d), "D")
    k = collections.Counter(pairs.values()); n = sum(k.values())
    return k["T"] / max(n, 1), k, n


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5])
    texts = {}
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = lines(repo / f"voynich_20261028/data/{f}.txt")
        for lg in "AB": texts[f"Voynich {k} {lg}"] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
    plain, err = {}, {}
    for lg in ("Latin", "Italian", "German"):
        ws = [x for x in (norm(w) for w in bible_u(bib, lg)) if x][:NT]; plain[lg] = ws; err[lg] = dyslexic(ws, random.Random(SEED))
        texts[lg] = ws; texts[f"{lg}, dyslexic-style errors"] = err[lg]
    texts["Timm & Schinner generator"] = [tuple(G.findall(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt")
                                          if not l.startswith("#") for w in l.split() if w.isalpha()]
    res = {k: edits(v) for k, v in texts.items()}
    md = ["## T403: a dyslexic scribe? Swapped neighbors among one-edit variants of common words\n",
          f"First {NT:,} tokens; base types >= {MINB} tokens; every type one edit from a base type.\n",
          "| Text | One-edit pairs | Substitution | Insertion | Deletion | Swapped neighbors | Swap share T |", "|---|---:|---:|---:|---:|---:|---:|"]
    for k, (t, c, n) in res.items():
        md.append(f"| {k} | {n} | {c['S']} | {c['I']} | {c['D']} | {c['T']} | {t:.4f} |")
    ok = all(res[f"{lg}, dyslexic-style errors"][0] >= max(2 * res[lg][0], .03) for lg in plain)
    lo_err = min(res[f"{lg}, dyslexic-style errors"][0] for lg in plain); hi_pl = max(res[lg][0] for lg in plain)
    vz = [res["Voynich ZL A"][0], res["Voynich ZL B"][0]]
    verdict = ("control-failed" if not ok else "dyslexic-like" if min(vz) >= lo_err else "not dyslexic-like" if max(vz) <= hi_pl else "undecided")
    md += ["", f"Control (errors at least double T, to >= .03): {'pass' if ok else 'FAIL'}. Lowest T with errors {lo_err:.4f}; highest plain T {hi_pl:.4f}.",
           f"\nVerdict: {verdict}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
