"""T441c2 (descriptive): does one medieval coiner's word-making habit lock word ends as the Voynich's vocabulary does?

Scribe's process tested: a single person invents about a thousand nouns (Hildegard's Lingua Ignota, c. 1150) and, by habit, ends
many of them alike (283 of the 621 parsed words end in z). Measured on word lists, each type once: MF_type = mean over types of
2+ symbols of P(type-final | its last symbol), T402's end lock counted over types instead of tokens.
Lists: the Lingua Ignota words of the 1895 edition (OCR parse, T441c), the Latin and German glosses on the same lines (a natural
noun list of the same ideas); Voynich label types (L loci) and all paragraph-text types (ZL, IT2a); the 2,000 commonest types of
the Latin and German Bibles.
Rule, fixed before running (descriptive): the coiner "reaches the Voynich" if MF_type(Lingua Ignota) >= the lower of the ZL and
IT2a label-type values; else "falls short". Sanity: the Latin and German gloss lists must give a value within .10 of their
Bible-type values (the gloss parse is a fair natural list).
Usage: t441c2_coiner_types.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import collections, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u, norm  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t402_end_lock import mf  # noqa: E402
from t434_load import vlabels  # noqa: E402
from t441c_invented_roots import EDITION  # noqa: E402

FLAT = lambda w: "".join(c for c in unicodedata.normalize("NFD", w).lower() if "a" <= c <= "z")


def glossary(dl):
    """(Lingua Ignota word, Latin gloss, German gloss) from the edition's numbered lines."""
    L = (Path(dl) / EDITION).read_text(encoding="utf-8").splitlines()
    a = next(i for i, s in enumerate(L) if "GLOSSAE  HILDEGARDIS" in s); b = next(i for i, s in enumerate(L) if "GLOSSAE  HERRADINAE" in s)
    out, seen = [], set()
    for s in L[a + 1:b]:
        s = s.strip()
        if not s or s[0] in "*^\"'": continue
        toks = s.split()
        if toks[0].isdigit(): toks = toks[1:]
        elif toks[-1].isdigit(): toks = toks[:-1]
        else: continue
        if not toks or not toks[0][:1].isupper(): continue
        li = FLAT(toks[0]); rest = [t for t in toks[1:] if re.fullmatch(r"[a-zäöüß]+", t)]
        ab = next((i for i, t in enumerate(rest) if t in ("ab", "ah", "aft", "aö", "a")), None)
        lat = FLAT(rest[0]) if rest and ab != 0 else ""; ger = FLAT(rest[ab + 1]) if ab is not None and ab + 1 < len(rest) else ""
        if len(li) >= 2 and li not in seen: seen.add(li); out.append((li, lat, ger))
    return out


def mft(types): return mf([tuple(t) for t in types if len(t) >= 2])


if __name__ == "__main__":
    repo, bib, dl, outp, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    gl = glossary(dl); li = [g[0] for g in gl]
    lat = sorted({g[1] for g in gl if len(g[1]) >= 2}); ger = sorted({g[2] for g in gl if len(g[2]) >= 2})
    rows = [("Lingua Ignota words (Hildegard)", li), ("Their Latin glosses", lat), ("Their German glosses", ger)]
    for n in ("Latin", "German"):
        ws = norm(bible_u(bib, n)) if n == "Latin" else bible_u(bib, n)
        rows.append((f"{n} Bible, 2,000 commonest types", ["".join(w) for w, _ in collections.Counter(map(tuple, ws)).most_common(2000)]))
    lab = {}
    for k, f, v in (() if phase == "controls" else (("ZL", "ZL3b-n", "ZL"), ("IT2a", "IT2a-n", "IT2a"))):
        lab[k] = sorted({tuple(mx.vx.glyphs(w)) for r in vlabels(repo, v) for w in r["words"]})
        rows.append((f"Voynich {k} label types", lab[k]))
        L = lines(repo / f"voynich_20261028/data/{f}.txt")
        rows.append((f"Voynich {k} text types", sorted({tuple(w) for l in L for w in l[2]})))
    vals = {name: mft(t) for name, t in rows}
    fin = collections.Counter(w[-1] for w in li)
    md = ["## T441c2 (descriptive): end lock of an invented vocabulary, counted over word types\n",
          f"Glossary lines parsed: {len(gl)}. Lingua Ignota final letters: " + ", ".join(f"{c} {n}" for c, n in fin.most_common(6)) + ".\n",
          "| List | Types | MF_type |", "|---|---:|---:|"] + [f"| {name} | {len(t):,} | {vals[name]:.3f} |" for name, t in rows]
    if phase == "controls":
        san = abs(vals["Their Latin glosses"] - vals["Latin Bible, 2,000 commonest types"]) <= .10 and abs(vals["Their German glosses"] - vals["German Bible, 2,000 commonest types"]) <= .10
        md.append(f"\nSanity (gloss lists within .10 of Bible types): {'pass' if san else 'FAIL'}.")
        outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md)); sys.exit()
    V = min(vals["Voynich ZL label types"], vals["Voynich IT2a label types"])
    san = abs(vals["Their Latin glosses"] - vals["Latin Bible, 2,000 commonest types"]) <= .10 and abs(vals["Their German glosses"] - vals["German Bible, 2,000 commonest types"]) <= .10
    md.append(f"\nSanity (gloss lists within .10 of Bible types): {'pass' if san else 'FAIL'}.")
    md.append(f"\nVerdict (descriptive): Hildegard's coinages {'reach' if vals['Lingua Ignota words (Hildegard)'] >= V else 'fall short of'} the Voynich label types (V = {V:.3f})"
              + ("" if san else "; sanity failed, so the gloss comparison is not fair") + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
