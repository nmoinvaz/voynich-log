"""T124 under the reviewed code's conventions, with each unstated step toggled once."""
import argparse, collections, math, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1425_recount import entropy  # noqa: E402

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

LOGGED = dict(braces="delete", unit="glyph", tilde="join", odd="drop", pos="last-vs-rest",
              cap=12, count="all")


def lines(path, c):
    lang = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if c["tilde"] == "split":
            t = t.replace("<~>", ".")
        if c["braces"] == "delete":
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        words = [w for w in t.replace(",", ".").split(".") if w]
        if c["odd"] == "drop":
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            yield lang[m[1]], words


def measure(rows, c):
    length = len if c["unit"] == "eva" else lambda w: len(TOK.findall(re.sub(r"@\d+;", "a", w)))
    tab = [collections.Counter(), collections.Counter()]
    used = 0
    for words in rows:
        if len(words) < 3:
            continue
        used += 1
        for i, w in enumerate(words):
            if (i == 0 and c["pos"] == "last-vs-middle") or (c["odd"] == "keep" and "?" in w):
                continue
            tab[i == len(words) - 1][min(length(w), c["cap"])] += 1
    both = tab[0] + tab[1]
    n = sum(both.values())
    h = entropy(both.values())
    mi = h - sum(sum(t.values()) / n * entropy(t.values()) for t in tab)
    return {"lines": len(rows) if c["count"] == "all" else used, "used": used,
            "rest": sum(tab[0].values()), "last": sum(tab[1].values()),
            "H": h, "MI": mi, "share": 100 * mi / h}


TOGGLES = [("logged", {}), ("committed_loader", {"braces": "keep"}),
           ("eva_unit", {"unit": "eva"}), ("committed_eva", {"braces": "keep", "unit": "eva"}),
           ("tilde_splits", {"tilde": "split"}), ("odd_words_kept", {"odd": "keep"}),
           ("middle_only", {"pos": "last-vs-middle"}), ("no_cap", {"cap": 99}),
           ("count_used_lines", {"count": "used"})]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    a = ap.parse_args()
    print("variant,lang,lines,lines_3plus,rest,last,H_bits,MI_bits,share_pct")
    for name, change in TOGGLES:
        c = {**LOGGED, **change}
        data = list(lines(a.ivtff, c))
        for lang in "AB":
            r = measure([w for g, w in data if g == lang], c)
            print(f"{name},{lang},{r['lines']},{r['used']},{r['rest']},{r['last']},"
                  f"{r['H']:.6f},{r['MI']:.6f},{r['share']:.4f}")
