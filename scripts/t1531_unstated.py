"""T1531: effect of each unstated step, one at a time, by putting the blind pass's reading back.

Usage: t1531_unstated.py IVTFF_DIR OUT.json
"""
import importlib.util
import inspect
import json
import sys
from pathlib import Path


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# each entry: (function, code under the reviewed convention, blind reading)
SWAPS = {
    "currier_pages_only": [("parse", "if words and m[1] in lang:", "if words:")],
    "locus_at_starts_paragraph": [("parse", 'or m[2] == "@"', "")],
    "drop_words_with_other_marks": [("parse", 're.fullmatch(r"[a-z]+", x)', "x")],
    "drawing_mark_tilde_joins": [("parse", 'replace("<->", ".|.")', 'replace("<->", ".|.").replace("<~>", ".")')],
    "offsets_count_spaces": [("offsets", "B.glyphs(w) + 1", "B.glyphs(w)")],
    "start_past_upper_line_takes_last_word": [
        ("units", 'out.append({', 'if offsets(b["words"])[0][low] < offsets(a["words"])[1]: out.append({'),
        ("reference", "if j:", "if j and low[j] < offsets(a['words'])[1]:")],
    "midline_parity_of_file_line": [("parse", '"number": len(out)', '"number": sum(x["page"] == m[1] for x in out) + 1')],
    "midline_fifth_by_glyph_offset": [("reference", "5 * low[j] // max(length, 1)", 'j * 5 // len(b["words"])')],
}


def measure(judged, folder):
    out = {}
    for name in ("ZL3b", "IT2a"):
        lines = judged.parse(f"{folder}/{name}-n.txt")
        rows = judged.units(lines)
        ref = judged.reference(lines, {r["page"] for r in rows})
        out[name] = {"units": len(rows), "pages": len({r["page"] for r in rows})}
        for key, rs, k in (("above", rows, "above"), ("open", rows, "open"), ("ref", ref, "ref")):
            strata = judged.B.group(rs, k)
            out[name][key] = [sum(judged.B.count(u, l, judged.PAIRS) for u, l in strata),
                              round(sum(judged.B.expect(u, l, judged.PAIRS) for u, l in strata), 1)]
        out[name]["ref_strata"] = len(judged.B.group(ref, "ref"))
    return out


def main(folder, out):
    result = {"reviewed_convention": measure(load("t1531_judged"), folder)}
    for step, swaps in SWAPS.items():
        judged = load("t1531_judged")
        for fn, old, new in swaps:
            code = inspect.getsource(getattr(judged, fn))
            if code.count(old) != 1:
                raise ValueError(f"{step}: swap text not found once")
            exec(code.replace(old, new), judged.__dict__)
        result[step] = measure(judged, folder)
    with open(out, "w") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    for k, v in result.items():
        print(k, v["ZL3b"], "\n     IT2a", v["IT2a"])


if __name__ == "__main__":
    main(*sys.argv[1:])
