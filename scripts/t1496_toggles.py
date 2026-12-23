#!/usr/bin/env python3
"""T1496: effect of each unstated convention, one change at a time.
Usage: t1496_toggles.py REPO DL RUNDIR OUT.csv
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1496_recount as rc

VOYNICH = ("start=short", "start=skip_n", "start=skip_max", "start=pad", "start=wrap", "pages=all",
           "gap=space", "tag=space", "comma=join", "brace=delete", "alt=second", "word=letters",
           "glyph=letters", "line=newline", "loo=none", "k=0.5")
BIBLE = ("start=short", "latin=keep", "markup=strip", "stretch=024")
BNAME = ("Afrikaans", "Latin")


def curves(repo):
    with open(repo / "results/t864/curves.csv", encoding="utf-8", newline="") as f:
        return {"-".join(p for p in (r["name"], r["size"], r["stream"]) if p): r
                for r in csv.DictReader(f)}


def effect(res, ref, base):
    shared = [k for k in res if k in ref]
    off = [k for k in shared if any(f"{res[k]['h'][n]:.4f}" != ref[k][f"h{n}"] for n in range(7))]
    moved = max((abs(a - b) for k in shared for a, b in zip(res[k]["h"], base[k]["h"])),
                default=0.0)
    return shared, off, moved


def row(name, part, res, ref, base):
    shared, off, moved = effect(res, ref, base)
    orders = sorted({r["min_order"] for r in res.values()})
    d = [r["h2_h3"] for k, r in res.items() if k.endswith("-space")]
    zlb = res.get("ZL3b-B-space")
    return [name, part, len(shared), len(off), f"{moved:.6f}", " ".join(map(str, orders)),
            f"{min(d):.4f}", f"{max(d):.4f}", f"{zlb['h2_h3']:.6f}" if zlb else ""]


def main():
    rc.below_normal()
    repo, dl, rundir, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    ref = curves(repo)
    base_v = json.loads((rundir / "voynich.json").read_text(encoding="utf-8"))
    base_b = json.loads((rundir / "bible.json").read_text(encoding="utf-8"))
    rows = [["toggle", "set", "texts_in_curves_csv", "texts_off_at_4_decimals", "largest_move_bits",
             "min_orders", "h2_h3_space_min", "h2_h3_space_max", "zl3b_b_h2_h3"]]
    rows.append(row("reviewed", "voynich", base_v, ref, base_v))
    rows.append(row("reviewed", "bible", base_b, ref, base_b))
    for toggle in VOYNICH:
        o = rc.options(["--set", toggle])
        rows.append(row(toggle, "voynich", rc.voynich(dl, o), ref, base_v))
        print("done", toggle, flush=True)
    for toggle in BIBLE:
        o = rc.options(["--set", toggle])
        if toggle == "latin=keep":
            rc.LANGS, keep = ["Latin"], rc.LANGS
            res = rc.bible(dl, o)
            rc.LANGS = keep
        elif toggle == "markup=strip":
            changed = [lang for lang in rc.LANGS
                       if rc.bible_words(Path(dl) / "bible" / f"{lang}.xml", lang, o)
                       != rc.bible_words(Path(dl) / "bible" / f"{lang}.xml", lang, rc.OPTS)]
            if not changed:
                rows.append([toggle, "bible (no word changes)", 76, 0, "0.000000", "", "", "", ""])
                continue
            rc.LANGS, keep = changed, rc.LANGS
            res = rc.bible(dl, o)
            rc.LANGS = keep
        else:
            res = rc.bible(dl, o)
        rows.append(row(toggle, "bible", res, ref, base_b))
        save(out, rows)
        print("done", toggle, flush=True)
    save(out, rows)


def save(out, rows):
    with open(out, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main()
