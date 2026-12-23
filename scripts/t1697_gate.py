"""T1697 loader gate: tries the fixed variants against T1639's IT2a counts. Args: DL OUT."""
import sys, json
sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0] if "/" in sys.argv[0] else ".")
import t1697_lib as L

dl, out = sys.argv[1], sys.argv[2]
path = dl + "/ivtff/IT2a-n.txt"
variants = [("a", "sep", "@+"), ("b", "join", "@+"), ("c", "sep", "@+*="), ("c2", "join", "@+*=")]
res = []
for name, gap, loc in variants:
    lines, unk = L.load(path, gap, loc)
    nl, nt, bad = L.loader_gate(lines)
    res.append({"variant": name, "gap": gap, "locators": loc, "lines": nl, "tokens": nt,
                "unknown_tags": unk, "bad_words": bad,
                "pass": nl == L.TARGET_LINES and nt == L.TARGET_TOKENS and not bad})
    print(name, gap, loc, nl, nt, len(bad), bad[:6], unk)
json.dump(res, open(out + "/loader_gate.json", "w"), indent=1, sort_keys=True)
