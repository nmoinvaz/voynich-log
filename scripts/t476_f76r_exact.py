"""T476 exploratory: f76r column (L=7) scored against all 5040 orders, since 1,000 draws cannot reach p < .001.
Usage: python3 -I -B t476_f76r_exact.py REPO BIBLES WORK DL OUT"""
import itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t476_key_order as T

pages = T.read_zl(); ents = T.build_orders(pages)["f76r column"]; g2i = T.glyph_map(ents); L = len(ents)
out = {}
for lang in "AB":
    cells, n = T.cells_of(T.eval_lines(pages, lang, {"f76r"}), g2i)
    hk = T.H_of(cells, list(range(L)), L, False)
    allh = [T.H_of(cells, list(r), L, False) for r in itertools.permutations(range(L))]
    ties = sum(abs(h - hk) < 1e-12 for h in allh)
    out[lang] = {"H": hk, "pairs": sum(cells.values()), "all_pairs": n, "orders": len(allh), "tied_with_key": ties,
                 "exact_p_le": sum(h <= hk + 1e-12 for h in allh) / len(allh), "min_H": min(allh), "mean_H": sum(allh) / len(allh)}
    print(lang, out[lang])
Path(sys.argv[5], "f76r_exact.json").write_text(json.dumps(out, indent=1))
