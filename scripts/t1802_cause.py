"""Where check 2's unequal spans sit, by locus type, language and word count of the third reading."""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1802_consensus as t

readings, keys = t.load(Path(sys.argv[1]))
seen = Counter()
for key, (ltype, section, language) in keys:
    if not all(key in readings[n] for n in ("ZL", "IT")):
        continue
    a, b, c = (readings[n].get(key, ([],))[0] for n in t.NAMES)
    if len(a) != len(b) or [g for w in a for g in t.glyphs(w)] != [g for w in b for g in t.glyphs(w)]:
        continue
    changed = sum(x != y for x, y in zip(t.spans(a), t.spans(b)))
    group = (ltype[0], "AB" if language in "AB" else "none",
             "gc_equal_count" if len(c) == len(a) else "gc_other_count")
    for g in (group, (ltype[0], "all", "all"), ("all", "all", "all")):
        seen[g, "loci"] += 1
        seen[g, "affected"] += bool(changed)
        seen[g, "slots"] += len(a)
        seen[g, "unequal"] += changed
out = ["type,language,gc_count,loci,affected_loci,slots,unequal_slots,percent_equal"]
for g in sorted({g for g, _ in seen}):
    n, u = seen[g, "slots"], seen[g, "unequal"]
    out.append(",".join(map(str, (*g, seen[g, "loci"], seen[g, "affected"], n, u, f"{100*(n-u)/n:.3f}"))))
(t.ROOT / "results/t1802/check2_cause.csv").write_text("\n".join(out) + "\n")
print("\n".join(out))
