"""T402: what locks y and n to the word's end? Can invented gibberish, natural spelling, copying, a verbose cipher or dyslexic-style
errors lock symbols to word ends as strongly as the Voynich does?
MF (end lock) = mean, over word tokens of 2+ symbols, of P(word-final | that token's last symbol), both from the same window.
Window = 150 consecutive word tokens of 2+ symbols. Large texts: mean MF over 200 random windows. Gaskell & Bowern gibberish: the
first 150 such words of each sample that has them (shorter samples are left out).
Panel: Voynich ZL and IT2a, A and B paragraph text; every alphabetic Bible translation with >= 40,000 words (T392's selection);
Greek and Hebrew counted apart as scripts with word-final letter forms; the gibberish samples; Timm & Schinner's generator output;
the Naibbe verbose cipher (Pliny); Latin with dyslexic-style errors in 10% of words (mirror swaps b/d, p/q, n/u, m/w; adjacent
transposition; dropped letter; doubled letter, in equal shares).
Rule, fixed before running. Positive control: Greek and Hebrew both above the median of the other languages. Sanity: Latin with
word-final s written as its own symbol rises by >= .03 over plain Latin. V = the lower of the ZL A and ZL B means. A group reaches
the Voynich if >= 10% of its members have MF >= V; else it falls short. Groups: languages without final forms; gibberish samples;
Timm; Naibbe; dyslexic Latin. Control-failed if the positive control or the sanity check fails.
Usage: t402_end_lock.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t392_cv_language import SKIP, alphabetic, norm  # noqa: E402

N, REPS, SEED, MINW = 150, 200, 402, 40000
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
FINAL_SCRIPTS = {"Greek", "Hebrew"}
MIRROR = {"b": "d", "d": "b", "p": "q", "q": "p", "n": "u", "u": "n", "m": "w", "w": "m"}


def mf(ws):
    ws = [w for w in ws if len(w) >= 2]; tot = collections.Counter(s for w in ws for s in w); fin = collections.Counter(w[-1] for w in ws)
    return sum(fin[w[-1]] / tot[w[-1]] for w in ws) / len(ws)


def windows(ws, rnd):
    ws = [w for w in ws if len(w) >= 2]
    return statistics.mean(mf(ws[i:i + N]) for i in (rnd.randrange(len(ws) - N) for _ in range(REPS)))


def dyslexic(ws, rnd, rate=.10):
    out = []
    for w in ws:
        w = list(w)
        if len(w) >= 2 and rnd.random() < rate:
            kind = rnd.randrange(4); k = rnd.randrange(len(w))
            if kind == 0:
                idx = [i for i, c in enumerate(w) if c in MIRROR]
                if idx: i = rnd.choice(idx); w[i] = MIRROR[w[i]]
                else: kind = 1
            if kind == 1 and len(w) >= 2: k = rnd.randrange(len(w) - 1); w[k], w[k + 1] = w[k + 1], w[k]
            elif kind == 2 and len(w) >= 3: del w[k]
            elif kind == 3: w.insert(k, w[k])
        out.append(tuple(w))
    return out


def gibberish(dl):
    out = {}
    for f in sorted((dl / "gaskell/gib").glob("*.txt")):
        ws = [norm(w) for line in f.read_text(errors="replace").splitlines() if not line.startswith("____") for w in line.lstrip("-").split()]
        ws = [w for w in ws if len(w) >= 2]
        if len(ws) >= N: out[f.stem.replace("Gibberish - ", "")] = mf(ws[:N])
    return out


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    rnd = random.Random(SEED); md = ["## T402: what locks glyphs to the word's end?\n",
                                    f"End lock = mean P(word-final | last symbol) over words of 2+ symbols, in windows of {N} such words.\n"]
    voy = {}
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = lines(repo / f"voynich_20261028/data/{f}.txt")
        for lg in "AB": voy[f"{k} {lg}"] = windows([tuple(w) for l in L if l[0] == lg for w in l[2]], rnd)
    V = min(voy["ZL A"], voy["ZL B"])
    langs = {}
    for p in sorted(bib.glob("*.xml")):
        if p.stem in SKIP: continue
        ws = [x for x in (norm(w) for w in bible_u(bib, p.stem)) if x]
        if len(ws) >= MINW and alphabetic(ws): langs[p.stem] = windows(ws[:MINW], rnd)
        print(p.stem, file=sys.stderr, flush=True)
    lat = [x for x in (norm(w) for w in bible_u(bib, "Latin")) if x][:MINW]
    lat_s = [w[:-1] + ("S",) if w[-1] == "s" else w for w in lat]; sanity = windows(lat_s, rnd) - langs["Latin"]
    plain = {k: v for k, v in langs.items() if k not in FINAL_SCRIPTS}; med = statistics.median(plain.values())
    ok_pos = all(langs[k] > med for k in FINAL_SCRIPTS); ok = ok_pos and sanity >= .03
    gib = gibberish(dl)
    timm = windows([tuple(G.findall(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()], rnd)
    naibbe = windows([tuple(G.findall(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()], rnd)
    dys = windows(dyslexic(lat, random.Random(SEED)), rnd)
    groups = {"Languages without final forms": list(plain.values()), "Gibberish samples (Gaskell & Bowern)": list(gib.values()),
              "Timm & Schinner generator": [timm], "Naibbe verbose cipher": [naibbe], "Latin with dyslexic-style errors": [dys]}
    md += ["| Text | End lock |", "|---|---:|"] + [f"| Voynich {k} | {v:.3f} |" for k, v in voy.items()]
    md += [f"| Greek (final sigma) | {langs['Greek']:.3f} |", f"| Hebrew (five final letters) | {langs['Hebrew']:.3f} |",
           f"| Latin | {langs['Latin']:.3f} |", f"| Latin, dyslexic-style errors in 10% of words | {dys:.3f} |",
           f"| Timm & Schinner generator | {timm:.3f} |", f"| Naibbe verbose cipher | {naibbe:.3f} |", ""]
    top = sorted(plain.items(), key=lambda x: -x[1])
    md.append(f"Languages without final forms ({len(plain)}): median {med:.3f}; highest " + ", ".join(f"{k} {v:.3f}" for k, v in top[:5]) + ".\n")
    gs = sorted(gib.items(), key=lambda x: -x[1])
    md.append(f"Gibberish samples with >= {N} words ({len(gib)}): median {statistics.median(gib.values()):.3f}; highest " + ", ".join(f"{k} {v:.3f}" for k, v in gs[:5]) + ".\n")
    md += ["| Group | Members | At or above the Voynich (V = %.3f) | Verdict |" % V, "|---|---:|---:|---|"]
    for g, vals in groups.items():
        k = sum(v >= V for v in vals); md.append(f"| {g} | {len(vals)} | {k} | {'reaches' if k / len(vals) >= .1 else 'falls short'} |")
    md.append(f"\nPositive control (Greek and Hebrew above the median): {'pass' if ok_pos else 'FAIL'}. Sanity (final s as its own symbol): {sanity:+.3f} "
              f"({'pass' if sanity >= .03 else 'FAIL'}).\n\nVerdict: {'control-failed' if not ok else 'see the group rows'}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
