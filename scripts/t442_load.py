"""T442 loaders: a native transcription rendered in EVA with t442b's pooled table, as an IVTFF file the old loaders read.

eva_path(repo, dl, name, nogap=False) -> absolute path of DL/ivtff_eva/<name>-eva[-nogap].txt, written on each call
(deterministic). nogap drops every paragraph locus that has a drawing gap (<-> or <~>) in ZL or IT2a, for files
without gap marks of their own (GC, FG): their in-line junctions then never span a drawing.
The old loaders join REPO / "voynich_20261028/data" / FILE; an absolute FILE replaces that prefix, so the returned
path can be put straight into their FILES dicts or passed as their file argument.
"""
import json, os, re
from pathlib import Path
import t442_ivtff as V

NATIVE = {"GC": "GC2a-n.txt", "FG": "FG2a-n.txt", "CD": "CD2a-n.txt"}
DIGRAPHS = {"FG": ("DZ", "HZ", "PZ", "FZ")}


def tables():
    return json.loads((Path(__file__).resolve().parent.parent / "results/t442/t442b_tables.json").read_text())


def gap_loci(dl):
    out = set()
    for f in ("ZL3b-n.txt", "IT2a-n.txt"):
        for l in V.read(Path(dl) / "ivtff" / f)[1]:
            if l["ltype"].startswith("P") and "-" in l["seps"]: out.add((l["page"], l["num"]))
    return out


def eva_path(repo, dl, name, nogap=False):
    dl = Path(dl).resolve(); src = dl / "ivtff" / NATIVE[name]; T = dict(tables()[name])
    for d in DIGRAPHS.get(name, ()):  # digraph units render before their single letters
        T[d] = T.get(d, "?")
    out = dl / "ivtff_eva" / f"{name}-eva{'-nogap' if nogap else ''}.txt"; final, out = out, out.with_suffix(f".{os.getpid()}.part")
    tmp = out.with_suffix(".tmp")
    if DIGRAPHS.get(name):
        txt = src.read_text(encoding="utf-8")
        for i, d in enumerate(DIGRAPHS[name]): txt = txt.replace(d, f"@{200 + i:03d};")
        T.update({f"@{200 + i:03d};": T[d] for i, d in enumerate(DIGRAPHS[name])})
        tmp.parent.mkdir(parents=True, exist_ok=True); tmp.write_text(txt, encoding="utf-8"); V.render(tmp, T, out); tmp.unlink()
    else:
        V.render(src, T, out)
    if nogap:
        drop = gap_loci(dl); keep = []
        for raw in out.read_text(encoding="utf-8").splitlines():
            m = V.LOCUS.match(raw)
            if m and m[4].startswith("P") and (m[1], int(m[2])) in drop: continue
            keep.append(raw)
        out.write_text("\n".join(keep) + "\n", encoding="utf-8")
    os.replace(out, final)
    return str(final)
