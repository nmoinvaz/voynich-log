"""T811 map check: the file served to the jobs gives T742's values. Plan: results/t811/plan.md.

Usage: t811_mapcheck.py REPO BIBLES SCRIPTS DL OUTDIR
FG2a decides (exit 1 on any difference). CD2a is checked the same way and reported.
"""
import hashlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import t742_pairs as P  # noqa: E402
import t811_run as W  # noqa: E402

SERVED = "served"
T742 = HERE.parent / "results/t742"
GLYPH_OF, READ, TABLE_JSON = P.glyph_of, P.read_records, P.table_json


def first_unit(units, table):
    """T742's opener rule on the served file: only the first unit of a token must be readable."""
    if table != SERVED:
        return GLYPH_OF(units, table)
    head = units[0].split("?")[0]
    return P.vx.glyphs(head)[0] if head else None


P.glyph_of = first_unit
P.read_records = lambda path, key: READ(path, None if key == SERVED else key)
P.table_json = lambda dl: dict(TABLE_JSON(dl), **{SERVED: SERVED})


def totals(margin):
    by = P.B.strata(margin)
    tab = P.T.pair_tab(by, P.SEVEN)
    return dict(rows=sum(len(a) for a, _ in by.values()), pages=len(by), total=P.B.total(by), expected=sum(P.B.expected(by)),
                counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab])


def openers(recs, table):
    lines = skipped = none = 0
    classes = Counter()
    for r in recs:
        if not r["toks"] or not r["lang"]:
            continue
        lines += 1
        kept = [ev for ev in r["events"] if ev != "G" and P.glyph_of(ev, table) is not None]
        if not kept:
            none += 1
            continue
        skipped += kept[0] is not r["toks"][0]
        classes[P.class12(P.glyph_of(kept[0], table))] += 1
    return dict(lines=lines, first_token_skipped=skipped, no_opener=none, classes=dict(sorted(classes.items())))


def check(dl, name, served):
    pre = json.loads((T742 / "pre.json").read_text())
    score = json.loads((T742 / "score.json").read_text())["readings"][name]
    ini = pre["initial"][name]
    want_classes = Counter()
    for u in ini["units"]:
        want_classes[u["cls"]] += u["count"]
    recs = READ(served, None)
    got_margin = P.split_rows(recs, SERVED)[1]
    native = totals(P.rows_for(dl, name)[1])
    mine = totals(got_margin)
    rows = [(f"seven pairs: {k}", score[k], native[k], mine[k]) for k in mine]
    old = P.READINGS[name]
    P.READINGS[name] = (str(served), SERVED)
    aligned = P.aligned(dl, name)
    P.READINGS[name] = old
    want = pre["map_check"][name]
    native_aligned = P.aligned(dl, name)
    rows += [(f"map check: {k}", want[k], native_aligned[k], aligned[k]) for k in ("aligned", "unmapped", "agree8", "agree12", "confusion")]
    got = openers(recs, SERVED)
    expect = dict(lines=ini["lines"], first_token_skipped=ini["first_token_skipped"], no_opener=ini["no_opener"],
                  classes=dict(sorted(want_classes.items())))
    rows += [(f"openers: {k}", expect[k], None, got[k]) for k in got]
    loaders = totals(P.split_rows(recs, None)[1])
    toks = [t[0] for r in recs for t in r["toks"]]
    return dict(rows=[dict(value=v, t742=w, native=n, served=s, same=w == s and n in (None, w)) for v, w, n, s in rows],
                loaders=loaders, tokens=len(toks), unreadable=sum("?" in t for t in toks))


def show(value):
    if isinstance(value, list):
        return ", ".join(f"{x:.1f}" if isinstance(x, float) else str(x) for x in value)
    if isinstance(value, dict):
        return f"{len(value)} cells, sum {sum(value.values())}"
    return "-" if value is None else f"{value:.4f}" if isinstance(value, float) else str(value)


def main():
    dl, out = Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    md = ["# T811 map check: the served files against T742's values\n"]
    with tempfile.TemporaryDirectory() as tmp:
        for key, name in (("FG", "FG2a"), ("CD", "CD2a")):
            digests = []
            for i in (1, 2):
                served = Path(tmp) / f"{key}-{i}.txt"
                gaps = W.serve(key)(dl, served)
                digests.append(hashlib.sha256(served.read_bytes()).hexdigest())
            r = check(dl, name, served)
            r.update(gap_flags=gaps, sha256=digests[0], rebuilt_same=digests[0] == digests[1])
            r["passed"] = all(x["same"] for x in r["rows"]) and r["rebuilt_same"]
            res[name] = r
            md += [f"## {name}: {'pass' if r['passed'] else 'FAIL'}{'' if name == 'FG2a' else ' (beside only)'}\n",
                   "| Value | T742 | Native file, T742's reader | Served file | Same |", "|---|---|---|---|---|"]
            md += [f"| {x['value']} | {show(x['t742'])} | {show(x['native'])} | {show(x['served'])} | {'yes' if x['same'] else 'NO'} |" for x in r["rows"]]
            lo = r["loaders"]
            md += ["", f"Served file sha256 `{r['sha256']}`, the same on a second build: {r['rebuilt_same']}. Gap flags added: {gaps}.",
                   f"The loaders drop any word with an unreadable unit ({r['unreadable']:,} of {r['tokens']:,}). Read that way, the seven-pair "
                   f"total is {lo['total']} against {lo['expected']:.1f} over {lo['rows']:,} rows. This is not part of the check.\n"]
    (out / "mapcheck.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / "mapcheck.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    sys.exit(0 if res["FG2a"]["passed"] else 1)


if __name__ == "__main__":
    main()
