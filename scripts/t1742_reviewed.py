"""T1742: recount of T153's census under the reviewed code's conventions (read after blind.csv was saved).

usage: python3 -B t1742_reviewed.py IVTFF_DIR OUT_JSON LOADER SCORER
  LOADER: del (letters inside {..} deleted, as logged) or keep (committed)
  SCORER: bound (every word scored by B's tables, as the logged code ran) or own (A by A, B by B)
Standard library only. Deterministic (no sets drive any order).
"""
import json
import math
import os
import re
import sys
from collections import Counter

LINE = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
PAGEH = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def read(path, lig):
    """locus -> list of (word, flag set); page -> language."""
    out, lang, order = {}, {}, []
    for raw in open(path, encoding='utf-8'):
        h = PAGEH.match(raw)
        if h:
            mm = re.search(r'\$L=(\w)', h[2])
            lang[h[1]] = mm[1] if mm else None
            continue
        m = LINE.match(raw)
        if not m:
            continue
        t = re.sub(r"<[^>]*>", lambda x: "." if x[0] == "<->" else "", m[4])
        parts = re.split(r"([.,])", t)
        ws = []
        for i in range(0, len(parts), 2):
            p = parts[i]
            left = parts[i - 1] if i else ""
            right = parts[i + 1] if i + 1 < len(parts) else ""
            c = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", p)
            c = re.sub(r"\{([^}]*)\}", r"\1" if lig == 'keep' else "", c)
            if not re.fullmatch(r"[a-z]+", c):
                continue
            fl = set()
            if "[" in p:
                fl.add("alt")
            if "{" in p:
                fl.add("lig")
            if "@" in p or "?" in p:
                fl.add("rare")
            if "," in (left, right):
                fl.add("space")
            ws.append((c, fl))
        key = (m[1], m[2])
        if key not in out:
            order.append(key)
        out[key] = ws
    return out, lang, order


def bigram(words):
    big, un = Counter(), Counter()
    for w in words:
        g = ("^",) + tuple(w) + ("$",)
        big.update(zip(g, g[1:]))
    for (a, b), n in big.items():
        un[a] += n
    V = len({x for w in words for x in w}) + 2

    def odd(w):
        g = ("^",) + tuple(w) + ("$",)
        return sum(-math.log2((big[(a, b)] + .5) / (un[a] + .5 * V)) for a, b in zip(g, g[1:])) / len(g[1:])
    return odd


def compute(ivtff, lig, scorer):
    """Tokens [word, key, lang, score, flags, line index, word index, page header dict]."""
    ZL, lang, order = read(os.path.join(ivtff, 'ZL3b-n.txt'), lig)
    IT, _, _ = read(os.path.join(ivtff, 'IT2a-n.txt'), lig)
    rows = []
    for key in order:
        if lang.get(key[0]) not in ('A', 'B') or not ZL[key]:
            continue
        rows.append((lang[key[0]], key, [tuple(TOK.findall(w)) for w, _ in ZL[key]]))
    heads = {}
    for raw in open(os.path.join(ivtff, 'ZL3b-n.txt'), encoding='utf-8'):
        h = PAGEH.match(raw)
        if h:
            heads[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
    tabs = {L: bigram([w for l, _, ws in rows if l == L for w in ws]) for L in 'AB'}
    toks = []
    li_of = {}
    for _, key, _ in rows:
        li_of.setdefault(key[0], []).append(key)
    li_of = {f: {k: i for i, k in enumerate(sorted(ks, key=lambda k: int(k[1])))} for f, ks in li_of.items()}
    for L, key, ws in rows:
        zw = ZL[key]
        iw = IT.get(key)
        odd = tabs['B'] if scorer == 'bound' else tabs[L]
        for wi, (g, (w, fl)) in enumerate(zip(ws, zw)):
            fl = set(fl)
            if iw is None or len(iw) != len(zw):
                fl.add("split")
            elif iw[wi][0] != w:
                fl.add("it_diff")
            toks.append([w, key, L, odd(g), fl, li_of[key[0]][key], wi, heads[key[0]]])
    mo = {L: sum(t[3] for t in toks if t[2] == L) / sum(1 for t in toks if t[2] == L) for L in 'AB'}
    for t in toks:
        t[3] = round(t[3] - mo[t[2]], 2)
    return toks


def main():
    ivtff, out, lig, scorer = sys.argv[1:5]
    toks = compute(ivtff, lig, scorer)
    cut = sorted(t[3] for t in toks)[int(.95 * len(toks))]
    odd_t = [t for t in toks if t[3] >= cut]
    rest = [t for t in toks if t[3] < cut]
    res = {'loader': lig, 'scorer': scorer, 'words': len(toks), 'cut': cut, 'n_odd': len(odd_t), 'n_rest': len(rest)}
    for f in ('alt', 'lig', 'rare', 'space', 'it_diff', 'split'):
        res[f] = [sum(f in t[4] for t in odd_t), len(odd_t), sum(f in t[4] for t in rest), len(rest)]
    res['any'] = [sum(bool(t[4]) for t in odd_t), len(odd_t), sum(bool(t[4]) for t in rest), len(rest)]
    # the report's own "any flag" counts every flag including the line-split one
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
    print(json.dumps(res, sort_keys=True))
    for f in ('alt', 'lig', 'rare', 'space', 'it_diff', 'split', 'any'):
        a, na, b, nb = res[f]
        print('%-8s %5.1f%% (%d/%d)  %5.1f%% (%d/%d)' % (f, 100 * a / na, a, na, 100 * b / nb, b, nb))
    print('words %d cut %+.2f' % (len(toks), cut))


if __name__ == '__main__':
    main()
