"""T456: edge MI and singleton share as pass/fail gates against Voynich ZL paragraph text.

Edge MI is MI(last symbol; next word's first symbol) within lines, minus its mean over 100 shuffles of
word order inside each line. A text passes when both measures are within 25% of the Voynich value
at the same token count (the first n tokens of each, n = the shorter).

Usage: t456_gates.py REPO BIBLES WORK DL score FILE.lines.jsonl ...   gate any generated texts
       t456_gates.py REPO BIBLES WORK DL study OUT.md                 score the T456 panel"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import gates as G  # noqa: E402
import scorecard as SC  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t456_replicate import line_excess, loci  # noqa: E402

BAND, MIN_TOKENS = .25, 5000


def tokens(lines): return sum(map(len, lines))


def measure(lines, n):
    T = G.first(lines, n)
    return line_excess(T), G.singleton_share(T)


def voynich(lang=None):
    """ZL paragraph lines as glyph-token words, all or one Currier language."""
    return [ws for lg, _, ws, _, _ in zl_lines(vx.REPO) if lang is None or lg == lang]


def layout():
    """All ZL pages -> paragraphs -> lines -> words, for pouring other texts into."""
    pages, last = [], None
    for _, pg, ws, st, _ in zl_lines(vx.REPO):
        if pg != last: pages.append([]); last = pg
        if st or not pages[-1]: pages[-1].append([])
        pages[-1][-1].append(ws)
    return pages


def pour(stream):
    V = layout()
    T = SC.wrap_into(stream, SC.skeleton(V), SC.mean_len(stream[:20000]) / SC.mean_len(SC.words(V)))
    return [ln for pg in T for para in pg for ln in para]


def naibbe():
    path = vx.REPO / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
    return pour([vx.glyphs(w) for l in open(path) for w in l.split()])


def timm():
    """Timm's generator output in its own lines."""
    out = []
    for l in open(vx.REPO / "voynich_phase6/data/timm_generated_text.txt"):
        if l.startswith("#"): continue
        ws = [vx.glyphs(w) for w in l.split()]
        if all(ws) and ws: out.append(ws)
        elif ws: out.append([w for w in ws if w])
    return out


def v101(path):
    """GC2a paragraph lines; each v101 character or @nnn; code is one symbol."""
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<f\d+[rv]\d?\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[1]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"@(\d+);", lambda x: chr(0xE000 + int(x[1])), t)
        ws = [list(w) for w in re.split(r"[.,\s]+", re.sub(r"[{}]", "", t)) if w and "?" not in w]
        if ws: yield ws


def load(path):
    with open(path, encoding="utf-8") as f:
        return [[w for w in json.loads(l) if w] for l in f if l.strip()]


def gate(value, ref): return abs(value - ref) <= BAND * abs(ref)


class Reference:
    def __init__(self, lines):
        self.lines, self.cache = lines, {}

    def at(self, n):
        if n not in self.cache: self.cache[n] = measure(self.lines, n)
        return self.cache[n]


HEAD = ["| Text | Tokens | n | Edge MI | Voynich | Singletons | Voynich | Edge gate | Singleton gate | Passes |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|---|"]


def row(name, lines, ref, cap=None):
    n = min(tokens(lines), tokens(ref.lines), cap or 10**9)
    (e, s), (ve, vs) = measure(lines, n), ref.at(n)
    if n < MIN_TOKENS: marks = ["-", "-", "no verdict"]
    else:
        a, b = gate(e, ve), gate(s, vs)
        marks = ["pass" if a else "fail", "pass" if b else "fail", "yes" if a and b else "no"]
    return f"| {name} | {tokens(lines):,} | {n:,} | {e:.3f} | {ve:.3f} | {s:.3f} | {vs:.3f} | " + " | ".join(marks) + " |"


def panel(dl):
    from t448_abbreviated_latin import abbreviate, norm, pliny
    P = {"Voynich ZL": voynich(), "Voynich ZL A": voynich("A"), "Voynich ZL B": voynich("B"),
         "IT2a (EVA)": [[vx.glyphs(w) for w in ln] for ln in loci(dl / "ivtff/IT2a-n.txt")],
         "GC2a (v101)": list(v101(dl / "ivtff/GC2a-n.txt")),
         "Timm": timm(), "Timm poured": pour([w for ln in timm() for w in ln]), "Naibbe": naibbe()}
    for name, ws in (("Bible", [w for w in map(norm, vx.bible("Latin")) if w]), ("Pliny", pliny(dl))):
        P[f"Latin {name} plain"] = pour([tuple(w) for w in ws])
        P[f"Latin {name} light"] = pour([abbreviate(w, False) for w in ws])
        P[f"Latin {name} heavy"] = pour([abbreviate(w, True) for w in ws])
    P["Italian Bible plain"] = pour([tuple(w) for w in vx.bible("Italian")])
    return P


def study(dl, out):
    P = panel(dl)
    lines = ["## T456: edge MI and singleton share gates", "", f"Pass = within {BAND:.0%} of the Voynich value at n tokens."]
    for title, ref, cap in (("Against ZL all (verdict)", "Voynich ZL", None), ("Against Currier A", "Voynich ZL A", None),
                            ("Against Currier B", "Voynich ZL B", None), ("Against ZL all at 10,000 tokens", "Voynich ZL", 10000)):
        R = Reference(P[ref]); lines += ["", f"### {title}", ""] + HEAD
        for name, T in P.items():
            lines.append(row(name, T, R, cap)); print(title, lines[-1], flush=True)
        out.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4])
    if sys.argv[5] == "study":
        study(Path(sys.argv[4]), Path(sys.argv[6]))
    else:
        files = [(Path(f).name.removesuffix(".lines.jsonl"), load(f)) for f in sys.argv[6:]]
        for title, lang in (("Against ZL all (verdict)", None), ("Against Currier A", "A"), ("Against Currier B", "B")):
            R = Reference(voynich(lang)); print("\n".join(["", f"### {title}", ""] + HEAD), flush=True)
            for name, T in files: print(row(name, T, R), flush=True)
