"""T1154 gate: synthetic fixtures only, no ZL3b data. Usage: t1154_gate.py OUT_DIR"""
import os, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1154_layout as L


def H(panel, q, h=None, l=None, i="H"):
    t = f"$Q={q} $I={i}" + (f" $L={l}" if l else "") + (f" $H={h}" if h else "")
    return f"<{panel}>  <! {t}>"


def P(panel, kind="P"):
    return f"<{panel}.1,@{kind}0>      text.here"


def fixture():
    """Quire X leaves 1..8: leaves 3-6 missing except foldout leaf 5 with four panels? No: see cases."""
    ln = []
    # quire X: nominal leaves 1..8. Leaves 3,4 absent (missing middle pair 3/6 and 4/5 partly)
    ln += [H("f1r", "X", "1", "A"), P("f1r"), H("f1v", "X", "9", "A"), P("f1v", "L")]          # non-P discordant face f1v
    ln += [H("f2r", "X", "2", "B"), P("f2r"), H("f2v", "X", "2"), P("f2v")]                      # absent L on f2v
    ln += [H("f5r1", "X", "3", "B"), P("f5r1"), H("f5r2", "X", "3", "B"), P("f5r2"),
           H("f5v1", "X", "3", "B"), P("f5v1"), H("f5v2", "X", "3", "B"), P("f5v2")]             # foldout, mirror 4 (absent)
    ln += [H("f7r", "X", "2", "B"), P("f7r"), H("f7v", "X", "2", "B"), P("f7v")]                 # mirror of 2
    ln += [H("f8r", "X", "1", "A"), P("f8r"), H("f8v", "X", "1", "A", i="S"), P("f8v")]          # mirror of 1; bounds hold at 8
    # quire Y: same hand 3 with different language; outermost leaf has no P text
    ln += [H("f11r", "Y", "3", "A"), P("f11r", "L"), H("f12r", "Y", "3", "A"), P("f12r"),
           H("f13r", "Y", "3", "A"), P("f13r"), H("f14r", "Y", "4", "B"), P("f14r", "L")]
    ln += [H("f21r", "Z", "7", "A"), P("f21r"), H("f24r", "Z", "7", "A"), P("f24r"),
           H("f22r", "Z", "7"), P("f22r"), H("f23r", "Z", "7"), P("f23r")]                   # sheet 22/23 has no L at all
    return ln


def run(mut=None):
    panels, orphans = L.parse(fixture())
    kw = {}
    if mut == "mirror":
        kw["mirror"] = L.mirror_off_by_one
    if mut == "eligible_all":
        kw["eligible"] = L.eligible_all
    if mut == "fill_L":
        kw["fill_L"] = True
    if mut == "bounds_retained":
        kw["bounds"] = "retained"
    res = L.build(panels, ["X", "Y", "Z"], **kw)
    return panels, res


def cases(panels, res):
    """Each returns (name, ok)."""
    X, Y, Z = res["X"], res["Y"], res["Z"]
    out = []
    sh = {tuple(s["leaves"]): s for s in X["sheets"]}
    out.append(("missing middle pair: 4 nominal sheets, 2 with text", len(X["sheets"]) == 4 and len([s for s in X["sheets"] if s["pages"]]) == 3))
    out.append(("mirror lo+hi-leaf: pairs 1/8, 2/7, 3/6, 4/5", sorted(sh) == [(1, 8), (2, 7), (3, 6), (4, 5)]))
    out.append(("foldout: four f5 panels on one sheet with absent mirror", len(sh.get((4, 5), {"raw": []})["raw"]) == 4))
    out.append(("non-P discordant face: raw mixed, retained single", sh[(1, 8)]["hands_all_raw_disagree"] and not sh[(1, 8)]["hands_disagree"] and "f1v" not in sh[(1, 8)]["pages"]))
    out.append(("absent L stays unknown: f2v listed missing, lang set from f2r,f7r only", sh[(2, 7)]["missing_L"] == ["f2v"] and sh[(2, 7)]["lang"] == ["B"]))
    out.append(("absent L: partitions use only jointly tagged panels", L.partitions_agree(panels, X["retained"])[1] and "f2v" not in L.partitions_agree(panels, X["retained"])[1]))
    out.append(("bounds from all headers (Y: f11 first leaf has no P text yet defines lo)", Y["lo"] == 11 and Y["hi"] == 14))
    hl = L.hand_lang_map(panels, res)
    out.append(("same H changes language across quires: H3 is B in X, A in Y", hl["3"] == {"X": ["B"], "Y": ["A"]}))
    out.append(("hand string by lower leaf: X 123, Y 3, Z 77", L.hand_string(X) == "123" and L.hand_string(Y) == "3" and L.hand_string(Z) == "77"))
    zs = {tuple(s["leaves"]): s for s in Z["sheets"]}
    out.append(("absent L never filled from H: Z sheet 22/23 has empty language set", zs[(22, 23)]["lang"] == [] and zs[(21, 24)]["lang"] == ["A"]))
    return out


def main(out):
    log = []
    ok_all = True
    panels, res = run()
    base = cases(panels, res)
    for n, ok in base:
        log.append(f"{'PASS' if ok else 'FAIL'}  {n}"); ok_all &= ok
    # enumeration against multinomial
    for s in ["1211", "2211", "5121", "53", "13", "112233", "1112", "123456"]:
        a, b = L.enumerate_distinct(s), L.multinomial(s)
        ok = a == b
        log.append(f"{'PASS' if ok else 'FAIL'}  enumeration==multinomial {s}: {a} {b}"); ok_all &= ok
    ok = L.enumerate_distinct("1211") == 4 and L.enumerate_distinct("5121") == 12 and L.enumerate_distinct("2211") == 6
    log.append(f"{'PASS' if ok else 'FAIL'}  known counts 4, 6, 12"); ok_all &= ok
    # failing mutations: each must make at least one case fail
    for mut in ["mirror", "eligible_all", "fill_L", "bounds_retained"]:
        p2, r2 = run(mut)
        try:
            cs = cases(p2, r2)
            failed = [n for n, ok in cs if not ok]
        except Exception as e:
            failed = [f"exception {type(e).__name__}"]
        ok = bool(failed)
        log.append(f"{'PASS' if ok else 'FAIL'}  mutation {mut} is caught: {failed[:2]}"); ok_all &= ok
    log.append("GATE " + ("PASS" if ok_all else "FAIL"))
    Path(out).mkdir(parents=True, exist_ok=True)
    Path(out, "gate.log").write_text("\n".join(log) + "\n")
    print("\n".join(log))
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main(sys.argv[1])
