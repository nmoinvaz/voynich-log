"""T1240: recompute the counts and pilot values that results/t812/README.md states but no gate file holds, with t812_far's own functions.
Usage: t1240_extra.py IVTFF_DIR OUTFILE    (run with T812_SEED=8120 T812_NBASE=20)"""
import json, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t812_far as f

iv, out = sys.argv[1:3]; res = dict(seed=f.SEED, nbase=f.NBASE, cells={})
for reading in f.READINGS:
    for lang in f.LANGS:
        all_pages = f.load(Path(iv) / f.FILE[reading]); pages = f.get_pages(iv, reading, lang, "base"); c = f.cell_of(pages)
        r = f.rng_for(reading, lang, "base", "boot"); S, N = f.stats(c, r); _, Nf = f.stats(c, r, full=True)
        row = dict(pages_all=sum(l == lang for p, q, ls, l in all_pages), pages_9plus=len(pages), tokens=int(sum(len(x) for x in c.line)), tokens_far=int(N.sum()))
        if reading == "ZL3b":
            Sm, Nm = f.stats(c, f.rng_for(reading, lang, "base", "boot"), matched=True); Sf, Nf = f.stats(c, r, full=True)
            row.update(D=f.D_of(S, N), D_all_full=f.D_of(Sf, Nf), D_all_matched=f.D_of(Sm, Nm))
            nl = f.null_bases(c, f.rng_for(reading, lang, "base", "shuf"), "shuf"); row.update(shuffle_D_lo=nl["D_lo"], shuffle_D_hi=nl["D_hi"])
            re_ = f.rng_for(reading, lang, "base", "euler"); ds = []
            for _ in range(10):
                e = f.cell_of(f.eulerian(pages, re_)); S2, N2 = f.stats(e, re_); f.stats(e, re_, matched=True); ds.append(f.D_of(S2, N2))
            row.update(euler_D_min=min(ds), euler_D_max=max(ds))
        res["cells"][f"{reading}_{lang}"] = row
Path(out).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
