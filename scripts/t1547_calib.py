"""T1547: Voynich token-count calibration against T097's 11,232 / 23,039 words (counts only, no rho).
Usage: t1547_calib.py DL"""
import sys, re, itertools
from pathlib import Path
DL = Path(sys.argv[1])
def load(types, braces, comma, qdrop):
    out = {"A": [0, 0], "B": [0, 0]}; lang = None
    for raw in (DL / "ivtff" / "ZL3b-n.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("#") or not raw.strip(): continue
        m = re.match(r"<(f\d+[rv]\d*)>\s+<!(.*)>", raw)
        if m:
            mm = re.search(r"\$L=(.)", m.group(2)); lang = mm.group(1) if mm else None; continue
        m = re.match(r"<(f\d+[rv]\d*)\.(\d+)[^,>]*,([^>]*)>\s+(.*)", raw)
        if not m or lang not in ("A", "B"): continue
        lt = m.group(3)
        if lt[1:2] not in types: continue
        txt = re.sub(r"<[-~]>", ".", m.group(4)); txt = re.sub(r"<[^>]*>", "", txt)
        for _ in range(3): txt = re.sub(r"\[([^\[\]:]*):[^\[\]]*\]", r"\1", txt)
        txt = re.sub(r"\{[^}]*\}", "", txt) if braces == "delete" else re.sub(r"[{}]", "", txt)
        txt = re.sub(r"@\d+;", "", txt)
        txt = txt.replace(",", ".") if comma == "break" else txt.replace(",", "")
        ws = [w for w in txt.split(".") if w]
        if qdrop == "drop": ws = [w for w in ws if "?" not in w]
        if ws: out[lang][0] += len(ws); out[lang][1] += 1
    return out
for types in ("P", "PC", "PCR", "PCRL"):
    for braces in ("delete", "keep"):
        for comma in ("break", "join"):
            for q in ("keep", "drop"):
                o = load(types, braces, comma, q)
                print(types, braces, comma, q, "A", o["A"], "B", o["B"])
