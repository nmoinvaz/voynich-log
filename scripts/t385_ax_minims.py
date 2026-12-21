"""T385a exploratory: how often do ZL and IT2a disagree on the i-run length of the same word? Lines whose word counts match are aligned word by word.
Descriptive, no rule. Usage: t385_ax_minims.py REPO BIBLES WORK DL OUT.md"""
import collections, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_common as C  # noqa: E402
from t385_a_lists import iword  # noqa: E402


def lines(path):
    H = C.headers(path); out = {}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        h = H.get(m[1], {}); ws = [tuple(C.vx.glyphs(x)) for x in C._clean(m[4]).split(".") if re.fullmatch(r"[a-z]+", x)]
        out[(m[1], m[2])] = (h.get("I"), h.get("L"), ws)
    return out


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); a, b = lines(C.path_of(repo, "ZL")), lines(C.path_of(repo, "IT2a"))
    st = collections.defaultdict(collections.Counter)
    for k in a.keys() & b.keys():
        (s, lg, x), (_, _, y) = a[k], b[k]
        if len(x) != len(y): continue
        g = f"{s}-{lg}"
        for u, v in zip(x, y):
            iu, iv = iword(u), iword(v)
            if not iu and not iv: continue
            st[g]["i-word in either"] += 1
            if iu and iv and iu[0] == iv[0] and iu[2] == iv[2]:
                st[g]["same stem and final"] += 1; st[g]["k differs"] += iu[1] != iv[1]
    md = ["# T385a exploratory: i-run length agreement between ZL and IT2a\n", "Paragraph lines with the same word count in both, aligned word by word.\n",
          "| Section | i-words (either) | Same stem and final | k differs | Share |", "|---|---:|---:|---:|---:|"]
    for g in sorted(st, key=lambda g: -st[g]["i-word in either"]):
        c = st[g]
        if c["i-word in either"] >= 100:
            md.append(f"| {g} | {c['i-word in either']:,} | {c['same stem and final']:,} | {c['k differs']} | {c['k differs'] / max(c['same stem and final'], 1):.3f} |")
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
