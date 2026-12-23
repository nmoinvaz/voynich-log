"""Effect of each unstated step, one change at a time from the reviewed convention."""
import html, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1449_recount as r  # noqa: E402


def info(paras, least):
    padded = paras
    if least < 3:
        # short lines still carry no middle word, so count them directly
        from collections import Counter
        joint = [Counter(), Counter()]
        for p in padded:
            for l in p:
                for i, w in enumerate(l):
                    place = 0 if i == 0 else 2 if i == len(l) - 1 else 1
                    joint[0][place, w[0]] += 1
                    joint[1][place, w[-1]] += 1
        out = []
        for j in joint:
            a, b = Counter(), Counter()
            for (x, y), v in j.items():
                a[x] += v
                b[y] += v
            out.append(100 * (r.entropy(a) + r.entropy(b) - r.entropy(j)) / r.entropy(b))
        return out
    return [100 * x for x in r.edge_info(paras)]


def unfolded():
    notices = {}
    for row in r.VERS.read_text(encoding="utf-8").splitlines()[1:]:
        c = row.split("\t")
        notices.setdefault(c[0], []).append(re.findall(r"[^\W\d_]+", c[-1].lower()))
    return list(notices.values())


def replay(pages):
    x = r.refrain(pages, 0)
    return {k: round(x[k], 3) for k in ("real", "mean", "ratio", "p", "pages", "lines")}


def page30(lines):
    return [lines[i:i + 30] for i in range(0, len(lines), 30)]


def main():
    m, u = r.macer(), unfolded()
    out = {"macer as reviewed": info(m, 3), "macer all line lengths": info(m, 1),
           "macer without j/v folding": info(u, 3),
           "macer words": [sum(len(l) for p in x for l in p) for x in (m, u)]}
    h = r.hymns()
    t = r.HYMNS.read_text(encoding="latin-1")
    body = t[t.index("<A name=Veni>") - 20:t.rindex("<CENTER><TABLE")]
    body = re.sub(r"(?is)<font size=5>.*?</font>|<i>.*?</i>", "\n", body)
    body = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)<br\s*/?>", "\n", body)))
    verse = [w for w in map(r.words_of, body.splitlines()) if 2 <= len(w) <= 10]
    out["hymn lines, all and verse only"] = [len(h), len(verse)]
    out["hymns as reviewed"] = replay(page30(h))
    out["hymns verse lines only"] = replay(page30(verse))
    v, c = r.voynich(True), r.voynich(False)
    for k in "AB":
        out[f"{k} as reviewed"] = replay(v[k])
        out[f"{k} committed reader"] = replay(c[k])
    near = r.near
    r.near = lambda pages: sum(
        len(a & b) / len(a | b) >= 0.5
        for p in pages for s in [[set(l) for l in p]] for i, a in enumerate(s) for b in s[i + 1:])
    out["hymns all line lengths"] = replay(page30(h))
    for k in "AB":
        out[f"{k} all line lengths"] = replay(v[k])
    r.near = near
    json.dump(out, sys.stdout, indent=1)
    print()


main()
