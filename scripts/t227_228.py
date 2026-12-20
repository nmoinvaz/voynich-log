"""T227 noise titration of a coded text vs the Voynich's weak solver fit; T228 language ID normalized per language model.
Usage: t227_228.py REPO BIBLES WORK DL {t227|t228}"""
import html, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, neighbor_index  # noqa: E402
from t215_217_218 import Model4  # noqa: E402
from t223_solver3 import KN, pliny, lm_lines  # noqa: E402
from t226_langs import page_lines, shuffled, flat, score  # noqa: E402
from t153_odd import dioscorides  # noqa: E402

def bible_u(bibles, name):
    raw = (bibles / f"{name}.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    return out

def norm(ws): return [w.replace("j", "i").replace("v", "u") for w in ws]

def gain(pages, lm):
    real = score(flat(pages), lm); nulls = [score(shuffled(pages, k), lm) for k in (1, 2)]
    return real - sum(nulls) / 2, abs(nulls[0] - nulls[1])

def coded(V, pt): return page_lines(Model4(V, pt, 1).generate(3, 27), lambda w: w[1:] if len(w) > 1 else w)

def noisy(pages, q, V, seed=5):
    vc = Counter(w[1:] for pg in V for para in pg for ln in para for w in ln if len(w) > 1); nb = neighbor_index(list(vc)); rnd = random.Random(seed)
    cache, out, changed, tot = {}, [], 0, 0
    for pg in pages:
        npg = []
        for ln in pg:
            nl = []
            for s in ln:
                tot += 1
                if rnd.random() < q:
                    if s not in cache: cache[s] = sorted(nb(s)) if s in vc else sorted(nb(s) | set())
                    c = cache[s]
                    if c: s = rnd.choices(c, [vc[x] or 1 for x in c])[0]; changed += 1
                nl.append(s)
            npg.append(nl)
        out.append(npg)
    return out, changed / tot

def cut(lst, spans, gap=5000):
    keep = [True] * len(lst)
    for a, b in spans:
        for i in range(max(0, a - gap), min(len(lst), b + gap)): keep[i] = False
    return [w for w, k in zip(lst, keep) if k]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); bib, dl, part = Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
    V = {L: structure(L) for L in "AB"}; n = sum(len(ln) for pg in V["B"] for para in pg for ln in para)
    stem = lambda w: w[1:] if len(w) > 1 else w; core = lambda w: (w[1:-1] if len(w) > 2 else ("-",))
    lat = norm(bible_u(bib, "Latin")); ger = bible_u(bib, "German"); pl = pliny(dl, set(range(20, 28)))
    if part == "t227":
        LMS = {"Latin Bible": KN(lm_lines(lat)), "German Bible": KN(lm_lines(ger))}
        base = coded(V["B"], pl[:n])
        print("## T227: how noisy must a real code be to fit as weakly as the Voynich?\n\nModel 4 coding Pliny 20-27, read as stems; a share q of tokens swapped for an attested one-edit neighbor stem.\n")
        print("| Cipher | Tokens changed | Gain, Latin Bible | Gain, German Bible | Null spread |\n|---|---:|---:|---:|---:|")
        rows = [(f"Coded Pliny, q = {q}", *noisy(base, q, V["B"])) for q in (0, .1, .2, .4, .6)]
        rows += [("Voynich B cores", page_lines(V["B"], core), None), ("Voynich B stems", page_lines(V["B"], stem), None)]
        for name, pages, ch in rows:
            g = {k: gain(pages, lm) for k, lm in LMS.items()}
            print(f"| {name} | {'-' if ch is None else f'{ch:.0%}'} | {g['Latin Bible'][0]:+.3f} | {g['German Bible'][0]:+.3f} | {max(s for _, s in g.values()):.3f} |", flush=True)
    else:
        ita = bible_u(bib, "Italian"); dio = [w for c in dioscorides(dl) for w in c]
        S = {"Latin Bible": (lat, 200000, 300000), "Italian Bible": (ita, 200000, 300000), "German Bible": (ger, 200000, 300000), "Greek Dioscorides": (dio, 60000, 100000)}
        LMS, N, C = {}, {}, {}
        for k, (ws, a, b) in S.items():
            LMS[k] = KN(lm_lines(cut(ws, [(a, a + n), (b, b + n)]))); N[k] = ws[a:a + n]; C[k] = ws[b:b + n]
        LMS["Latin Pliny"] = KN(lm_lines(pliny(dl, set(range(1, 20)) | set(range(28, 38))))); N["Latin Pliny"] = pl[:n]; C["Latin Pliny"] = pl[n:2 * n]
        names = ["Latin Bible", "Latin Pliny", "Italian Bible", "German Bible", "Greek Dioscorides"]
        norm_g = {k: gain(coded(V["B"], N[k]), LMS[k])[0] for k in names}
        print("## T228: language ID normalized per language model\n\nScore = solver gain on the cipher / gain on model 4 coding that model's own held-out stretch.\n")
        print("Normalizers (gain on own coded stretch): " + ", ".join(f"{k} {norm_g[k]:+.3f}" for k in names) + "\n", flush=True)
        print("| Cipher | " + " | ".join(names) + " | Top |\n|---|" + "---:|" * (len(names) + 1))
        ciphers = {"Control: coded Pliny (want Latin)": coded(V["B"], C["Latin Pliny"]), "Control: coded Italian (want Italian)": coded(V["B"], C["Italian Bible"]),
                   "Control: coded German (want German)": coded(V["B"], C["German Bible"]),
                   "Voynich B stems": page_lines(V["B"], stem), "Voynich B cores": page_lines(V["B"], core), "Voynich A stems": page_lines(V["A"], stem)}
        for cname, pages in ciphers.items():
            sc = {k: gain(pages, LMS[k])[0] / norm_g[k] for k in names}; top = max(sc, key=sc.get)
            print(f"| {cname} | " + " | ".join(f"{sc[k]:.2f}" for k in names) + f" | {top} |", flush=True)
        print()
