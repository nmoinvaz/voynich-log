"""Recount under the reviewed code's conventions, with one-step variants. Usage: t1438_reviewed.py OUTDIR"""
import csv, html, itertools, json, math, os, re, sys, unicodedata
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1438_recount import DL, LANGS, eigenvalues

N = 5500
BASE = dict(braces="delete", top=100, ctx=1000, win=3, share=True, metric="l2",
            bible2="30000", b2="last", cross="both", words="az", ab50="crossed")


def bible(name):
    raw = open(f"{DL}/bible/{name}.xml", encoding="utf-8").read()
    words, ends = [], []
    for attrs, seg in re.findall(r"<seg(\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()) + " ":
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append("".join(cur))
                m = re.search(r"id=['\"]([^'\"]+)", attrs)
                ends.append(m.group(1) if m else "")
                cur = []
        if len(words) >= 60000:
            break
    return words, ends


def voynich(braces, keep):
    lang, out = {}, {"A": [], "B": []}
    for raw in open(f"{DL}/ivtff/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in out:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}" if braces == "delete" else r"<[^>]*>|[{}]", "", t)
        out[lang[m[1]]] += [w for w in t.replace(",", ".").split(".")
                        if (re.fullmatch(r"[a-z]+", w) if keep == "az" else w and "?" not in w)]
    return out


def spectrum(words, o):
    top = [w for w, _ in Counter(words).most_common(o["top"])]
    ctx = [w for w, _ in Counter(words).most_common(o["ctx"])]
    ti = {w: i for i, w in enumerate(top)}
    ci = {w: i for i, w in enumerate(ctx)}
    m = [Counter() for _ in top]
    for i, w in enumerate(words):
        if w not in ti:
            continue
        for j in range(max(0, i - o["win"]), min(len(words), i + o["win"] + 1)):
            if j != i and words[j] in ci:
                m[ti[w]][ci[words[j]]] += 1
    rows = [sum(r.values()) for r in m]
    cols = Counter()
    for r in m:
        cols.update(r)
    tot = sum(rows)
    p = []
    for i, r in enumerate(m):
        v = {j: x for j, c in r.items() if (x := math.log((c / tot) / ((rows[i] / tot) * (cols[j] / tot)))) > 0}
        norm = math.sqrt(sum(x * x for x in v.values())) + 1e-12
        p.append({j: x / norm for j, x in v.items()})
    g = [[sum(x * b.get(j, 0.0) for j, x in a.items()) for b in p] for a in p]
    ev = eigenvalues(g)[::-1]
    s = sum(ev) if o["share"] else 1
    return [x / s for x in ev]


def dist(a, b, metric):
    d = [abs(x - y) for x, y in zip(a, b)]
    return math.sqrt(sum(x * x for x in d)) if metric == "l2" else sum(d) / len(d)


def compute(o, texts):
    s = {}
    for n in LANGS:
        w = texts[n][0]
        k = int(o["bible2"])
        s[n] = (spectrum(w[:N], o), spectrum(w[k:k + N], o))
    v = voynich(o["braces"], o["words"])
    s["A"] = (spectrum(v["A"][:N], o), spectrum(v["A"][N:2 * N], o))
    s["B"] = (spectrum(v["B"][:N], o), spectrum(v["B"][-N:] if o["b2"] == "last" else v["B"][N:2 * N], o))
    d = lambda a, b: dist(a, b, o["metric"])
    r = {f"same {n}": d(*s[n]) for n in s}
    for a, b in itertools.combinations(LANGS, 2):
        r[f"T044 {a}-{b}"] = d(s[a][0], s[b][0])
        x, y = d(s[a][0], s[b][1]), d(s[a][1], s[b][0])
        r[f"T050 {a}-{b}"] = (x + y) / 2 if o["cross"] == "both" else x
    ab = [d(x, y) for x in s["A"] for y in s["B"]]
    r["T044 AB mean"], r["T044 AB min"], r["T044 AB max"] = sum(ab) / 4, min(ab), max(ab)
    r["T050 AB mean"] = (ab[1] + ab[2]) / 2 if o["ab50"] == "crossed" else sum(ab) / 4
    for t, three in (("T044", LANGS[:3]), ("T050", LANGS)):
        r[f"{t} same max"] = max(r[f"same {n}"] for n in three)
        r[f"{t} cross min"] = min(r[f"{t} {a}-{b}"] for a, b in itertools.combinations(LANGS, 2))
        r[f"{t} control"] = "PASS" if r[f"{t} same max"] < r[f"{t} cross min"] else "FAIL"
    info = {"words A": len(v["A"]), "words B": len(v["B"])}
    return r, info


def targets():
    t = []
    pair = lambda s: s.replace(" / ", "-")
    for task, path in (("T044", "results/t044.md"), ("T050", "results/t050.md")):
        root = os.path.join(os.path.dirname(__file__), "..")
        for line in open(os.path.join(root, path), encoding="utf-8"):
            m = re.match(r"\| (.+?) \| ([\d.]+)(?: \(range ([\d.]+)-([\d.]+)\))? \|", line)
            if not m:
                continue
            name = m[1]
            if name.startswith("Voynich A vs B") or name == "Voynich A / B":
                t.append((f"{task} A vs B", f"{task} AB mean", m[2]))
                if m[3]:
                    t.append((f"{task} A vs B min", "T044 AB min", m[3]))
                    t.append((f"{task} A vs B max", "T044 AB max", m[4]))
            elif "same language" in name:
                n = (name.split()[1] if name.startswith("Voynich") else name.split()[0]).rstrip(",")
                t.append((f"{task} same {n}", f"same {n}", m[2]))
            else:
                n = pair(name.split(" (")[0])
                a, b = n.split("-")
                if LANGS.index(a) > LANGS.index(b):
                    a, b = b, a
                t.append((f"{task} {n}", f"{task} {a}-{b}", m[2]))
    t += [("T050 same max", "T050 same max", "0.0230"), ("T050 cross min", "T050 cross min", "0.0149")]
    t += [("F044 Latin halves", "same Latin", "0.023"), ("F044 Italian halves", "same Italian", "0.022"),
          ("F044 Finnish halves", "same Finnish", "0.017"), ("F044 Latin-Italian same passage", "T044 Latin-Italian", "0.008"),
          ("F044 A halves", "same A", "0.003"), ("F044 B halves", "same B", "0.004"), ("F044 A vs B", "T044 AB mean", "0.006"),
          ("F044 Bible halves low", "bible same min", "0.010"), ("F044 Bible halves high", "T050 same max", "0.023"),
          ("F045 same low", "bible same min", "0.010"), ("F045 same high", "T050 same max", "0.023"),
          ("F045 cross low", "T050 cross min", "0.015"), ("F045 cross high", "T050 cross max", "0.039"),
          ("F045 A/A", "same A", "0.003"), ("F045 B/B", "same B", "0.004"), ("F045 A/B", "T050 AB mean", "0.006"),
          ("F045 cross min Italian/German", "T050 Italian-German", "0.0149"), ("F045 same max Latin", "same Latin", "0.0230"),
          ("T044 control", "T044 control", "FAIL"), ("T050 control", "T050 control", "FAIL")]
    return t


def check(r):
    r = dict(r)
    r["bible same min"] = min(r[f"same {n}"] for n in LANGS)
    r["T050 cross max"] = max(v for k, v in r.items() if k.startswith("T050 ") and "-" in k)
    rows = []
    for name, key, want in targets():
        if want == "FAIL":
            got, tol = r[key], "equal"
        else:
            digits = len(want.split(".")[1])
            got, tol = f"{r[key]:.{digits}f}", f"exact at {digits} decimals"
        rows.append([name, want, got, tol, "yes", "pass" if got == want else "fail"])
    return rows


def main():
    out = sys.argv[1]
    texts = {n: bible(n) for n in LANGS}
    base, info = compute(BASE, texts)
    kept, kinfo = compute(dict(BASE, braces="keep"), texts)
    passages = {n: {f"words {a}-{a + N}": [texts[n][1][a], texts[n][1][a + N - 1]] for a in (0, 30000)} for n in LANGS}
    json.dump({"logged": base, "braces kept": kept, "counts": info, "counts braces kept": kinfo,
               "passages": passages}, open(f"{out}/reviewed.json", "w"), indent=1, sort_keys=True)
    with open(f"{out}/checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "target", "recount", "tolerance", "deciding", "pass", "braces_kept"])
        k = {row[0]: row[2] for row in check(kept)}
        w.writerows(row + [k[row[0]]] for row in check(base))
    variants = [("braces", "keep"), ("bible2", "5500"), ("b2", "contiguous"), ("cross", "one"), ("words", "no-?"), ("ab50", "all four"),
                ("top", 200), ("ctx", 100), ("win", 2), ("share", False), ("metric", "l1")]
    with open(f"{out}/variants.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "variant", "failing_rows", "rows", "T044_control", "T050_control"])
        for step, value in variants:
            r = compute(dict(BASE, **{step: value}), texts)[0]
            rows = check(r)
            w.writerow([step, value, sum(x[5] == "fail" for x in rows), len(rows), r["T044 control"], r["T050 control"]])


if __name__ == "__main__":
    main()
