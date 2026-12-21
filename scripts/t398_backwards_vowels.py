"""T398: could the Voynich's words be a language written backwards? Vowel placement is not symmetric: words end in a vowel more or
less often than they start with one, and reversal swaps the two. Asymmetry = share of words (2+ symbols) ending in a vowel-like symbol
minus the share starting with one (Sukhotin's split on each text). Voynich: ZL and IT2a, A and B. Languages: the 78 alphabetic Bible
languages of T392 (first 40,000 words); read backwards, a language's asymmetry changes sign.
Rule, fixed before running. Control: each language's next 40,000 words under T394's H key (vowels one glyph each, consonants with
homophones onto Voynich units), split by Sukhotin on the coded text, keep the asymmetry within .05 of plain text in >= 90% of
languages. Voynich range = lowest to highest cell. "Forward only" if no language read backwards falls within the range widened by .05
while some forward language does; "backwards possible" if some language read backwards falls within it (they are listed); otherwise
undecided.
Usage: t398_backwards_vowels.py REPO BIBLES WORK DL OUT.md"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t391_vowel_placement import sukhotin  # noqa: E402
from t392_cv_language import HALF, SKIP, alphabetic, norm  # noqa: E402
from t394_vowels_fixed import enc, key_h  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
SEED = 398


def asym(words, V=None):
    V = V or sukhotin(words); w2 = [w for w in words if len(w) >= 2]
    first = sum(w[0] in V for w in w2) / len(w2); last = sum(w[-1] in V for w in w2) / len(w2)
    return last - first, first, last, V


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    vy = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB": vy[f"{k} {lg}"] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
    units = [g for g, _ in __import__("collections").Counter(g for ws in vy.values() for w in ws for g in w).most_common(28)]
    langs = {}
    for f in sorted(bib.glob("*.xml")):
        if f.stem.endswith("-tok") or f.stem in SKIP: continue
        ws = [w for w in (norm(x) for x in bible_u(bib, f.stem)) if w]
        if len(ws) >= 2 * HALF and alphabetic(ws): langs[f.stem] = ws
    md = ["## T398: could the words be a language written backwards?\n", "Asymmetry = share of words ending in a vowel-like symbol minus share starting with one.\n",
          "| Voynich | First | Last | Asymmetry | Vowel-like |", "|---|---:|---:|---:|---|"]
    va = {}
    for n, ws in vy.items():
        a, f, l, V = asym(ws); va[n] = a; md.append(f"| {n} | {f:.3f} | {l:.3f} | {a:+.3f} | {' '.join(sorted(V))} |")
    lo, hi = min(va.values()) - .05, max(va.values()) + .05
    rows, keep = [], 0
    for lg, ws in langs.items():
        a, f, l, V = asym(ws[:HALF]); held = ws[HALF:2 * HALF]; c = enc(held, key_h(V, held, units, rnd), rnd); ca = asym(c)[0]
        keep += abs(ca - a) <= .05; rows.append((lg, f, l, a, ca))
    ok = keep / len(langs) >= .9
    fwd = [r[0] for r in rows if lo <= r[3] <= hi]; bwd = [r[0] for r in rows if lo <= -r[3] <= hi]
    md += [f"\nVoynich range widened by .05: {lo:+.3f} to {hi:+.3f}. Control: coded asymmetry within .05 of plain in {keep}/{len(langs)} "
           f"({'pass' if ok else 'FAIL'}).\n", "| Language | First | Last | Asymmetry | Backwards | Coded (H) | Fits forward | Fits backwards |",
           "|---|---:|---:|---:|---:|---:|---|---|"]
    for lg, f, l, a, ca in sorted(rows, key=lambda r: r[3]):
        md.append(f"| {lg} | {f:.3f} | {l:.3f} | {a:+.3f} | {-a:+.3f} | {ca:+.3f} | {'yes' if lo <= a <= hi else ''} | {'yes' if lo <= -a <= hi else ''} |")
    verdict = "control-failed" if not ok else "backwards possible" if bwd else "forward only" if fwd else "undecided"
    md.append(f"\nFit forward ({len(fwd)}): {', '.join(fwd) or 'none'}.\n\nFit backwards ({len(bwd)}): {', '.join(bwd) or 'none'}.\n\nVerdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
