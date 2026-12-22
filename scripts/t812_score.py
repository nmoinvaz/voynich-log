"""T812 score phase: observed D per reading, language and variant against the gate bars; the call table. Run through t812_far.py score."""
import gzip, hashlib, json
from pathlib import Path
import numpy as np
import t812_far as f


def check_plan(out):
    h = hashlib.sha256(Path(out, "plan.md").read_bytes()).hexdigest()
    if Path(out, "plan.sha256").read_text().split()[0] != h: raise SystemExit("plan.md changed since it was frozen")


def boot(S, N, idx_fn, rng):
    n = len(S); ds = []
    for _ in range(f.NBOOT):
        ix = rng.integers(0, n, n); ds.append(idx_fn(ix))
    return [float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))]


def timm_words(timm):
    out = []
    for p in sorted(Path(timm).glob("seed*.txt.gz")):
        out.append([w for w in gzip.open(p, "rt").read().split() if w.isalpha()])
    return out


def call(D, Dm, gate, nl):
    if not gate["gate3"]: return "control-failed"
    if not gate["gate1"]: return "untestable"
    if not gate["gate2"]: return "far-line not reuse-free"
    if D > nl["D_hi"]: return "endings page-specific"
    if D < nl["D_lo"]: return "openings page-specific"
    if Dm > nl["Dall_hi"]: return "near-line only"
    return "neither"


def run(ivtff, dl, timm, out):
    check_plan(out)
    res = {}
    for reading in f.READINGS:
        for lang in f.LANGS:
            gates = {v: json.loads(Path(out, f"gate_{reading}_{lang}_{v}.json").read_text()) for v in f.VARIANTS}
            row = {}
            for v in f.VARIANTS:
                g = gates[v]; pages = f.get_pages(ivtff, reading, lang, v); c = f.cell_of(pages)
                r = f.rng_for(reading, lang, v, "boot"); S, N = f.stats(c, r); Sm, Nm = f.stats(c, r, matched=True); Sf, Nf = f.stats(c, r, full=True)
                gm = f.G(S, N); rb = f.rng_for(reading, lang, v, "boot")
                D, Dm, Df = f.D_of(S, N), f.D_of(Sm, Nm), f.D_of(Sf, Nf)
                ci = boot(S, N, lambda ix: f.D_of(S, N, ix), rb); cim = boot(Sm, Nm, lambda ix: f.D_of(Sm, Nm, ix), rb)
                row[v] = dict(G=[float(x) for x in gm], D=D, D_ci=ci, D_all_matched=Dm, D_all_matched_ci=cim, D_all_full=Df, null=g["null"], reuse_null=g["reuse_null"], tokens=int(N.sum()), tokens_dropped=int(sum(len(x) for x in c.line) - N.sum()), pages=len(pages),
                              page_rows=len(pages), call=call(D, Dm, gates["base"], g["null"]) if v == "base" else None)
                if v == "base":
                    names = [p for p, q, ls in pages]; med = np.median([len(ls) for p, q, ls in pages])
                    for nm, sel in (("short", [i for i, (p, q, ls) in enumerate(pages) if len(ls) <= med]), ("long", [i for i, (p, q, ls) in enumerate(pages) if len(ls) > med])):
                        row["base"][f"D_{nm}_pages"] = f.D_of(S, N, sel) if sel else None
                    row["base"]["Dfull_drop_ratio"] = None
                if v != "base": row[v]["call"] = call(D, Dm, gates["base"], g["null"])
            row["gates"] = {k: gates["base"].get(k) for k in ("gate1", "gate2", "gate3", "plants", "latin", "reuse_null")}
            tm = []
            pages = f.get_pages(ivtff, reading, lang, "base")
            for i, w in enumerate(timm_words(timm)):
                rt = f.rng_for(reading, lang, i, "timm"); poured = f.pour(pages, w, rt); c = f.cell_of(poured, latin=False); S, N = f.stats(c, rt)
                tm.append(f.D_of(S, N))
            row["timm_D"] = dict(mean=float(np.mean(tm)), lo=float(np.min(tm)), hi=float(np.max(tm)), n=len(tm))
            res[f"{reading}_{lang}"] = row
    Path(out, "score.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    for k, row in res.items(): print(k, row["base"]["call"], round(row["base"]["D"], 4), [round(row["base"]["null"]["D_lo"], 4), round(row["base"]["null"]["D_hi"], 4)])
