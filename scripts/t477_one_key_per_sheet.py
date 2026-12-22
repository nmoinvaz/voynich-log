"""T477: one glyph key per sheet? Re-keying search between sheets vs between the two leaves of one sheet.
Plan and rule: results/t477/plan.md (fixed before scoring).
Usage: t477_one_key_per_sheet.py REPO BIBLES WORK DL OUT_DIR VARIANT [many]
VARIANT: voy_planted (control, Voynich text, planted only) | latin | italian (controls, unplanted and planted) | voynich (scored)
'many' adds many-to-one moves (exploratory)."""
import json, random, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t386_common import bible_words  # noqa: E402
from t386_two_keys import Search  # noqa: E402
import t386_two_keys  # noqa: E402

MING, MAXPARTNERS, FIRST, SECOND, WORKERS = 10, 6, "abcdef", "uvwxyz", 4
t386_two_keys.MING = MING
t386_two_keys.NRAND = 2
G = {}


def headers(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if m: out[m[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", m[2]))
    return out


def sheets(H, text):
    """{(quire, bifolio): {'stratum': (sec, hand), 'a': tokens, 'b': tokens}} for eligible sheets."""
    g = defaultdict(list)
    for pg, h in H.items():
        if "Q" in h and "B" in h: g[(h["Q"], h["B"])].append((pg, h))
    out = {}
    for k, v in g.items():
        hs, ss = {h.get("H") for _, h in v}, {h.get("I") for _, h in v}
        if len(v) != 4 or len(hs) != 1 or len(ss) != 1 or None in hs | ss or "@" in hs: continue
        if any(not text.get(pg) for pg, _ in v): continue
        a = [w for pg, h in v if h["F"] in FIRST for w in text[pg]]
        b = [w for pg, h in v if h["F"] in SECOND for w in text[pg]]
        if a and b: out[k] = {"stratum": (ss.pop(), hs.pop()), "a": a, "b": b}
    strata = defaultdict(list)
    for k, s in out.items(): strata[s["stratum"]].append(k)
    return {k: s for k, s in out.items() if len(strata[s["stratum"]]) >= 3}


def load_text(repo, variant, bibles):
    text = defaultdict(list)
    for _, pg, words, *_ in zl_lines(repo): text[pg] += [tuple(w) for w in words]
    if variant in ("latin", "italian"):
        src = bible_words(bibles, "Latin" if variant == "latin" else "Italian"); it = iter(src)
        text = {pg: [tuple(next(it)) for _ in ws] for pg, ws in sorted(text.items(), key=lambda kv: (int(re.match(r"f(\d+)", kv[0])[1]), kv[0]))}
    return text


def rekey(words, perm): return [tuple(perm.get(g, g) for g in w) for w in words]


def planted_perm(variant, stratum, sheet, units):
    r = random.Random(f"perm|{variant}|{stratum}|{sheet}"); img = units[:]; r.shuffle(img); return dict(zip(units, img))


def gain(a, b, r, perm_only):
    ca, cb = Counter(a), Counter(b); s1 = Search(ca, cb); s2 = Search(cb, ca)
    idv = s1.score({}); best = max(s1.run(r, perm_only)[0], s2.run(r, perm_only)[0])
    return idv, max(best, idv)


def work(task):
    sheet, variant, planted_only, many = task; perm_only = not many
    S, sheets_, units, N = G["sheets"], G["sheets"], G["units"], G["N"]
    st = S[sheet]["stratum"]; mates = sorted(k for k in S if S[k]["stratum"] == st and k != sheet); n = N[st]
    r = random.Random(f"partners|{variant}|{sheet}")
    partners = mates if len(mates) <= MAXPARTNERS else sorted(r.sample(mates, MAXPARTNERS))
    P = {k: planted_perm(variant, st, k, units[st]) for k in [sheet] + partners}
    draw = lambda ws, rr: rr.sample(ws, n)
    out = {"sheet": sheet, "stratum": st, "n": n, "within": None, "within_pl": None, "between": [], "between_pl": []}
    rr = random.Random(f"within|{variant}|{sheet}"); a, b = draw(S[sheet]["a"], rr), draw(S[sheet]["b"], rr)
    rs = random.Random(f"search|within|{variant}|{sheet}")
    if not planted_only: out["within"] = gain(a, b, rs, perm_only)
    out["within_pl"] = gain(rekey(a, P[sheet]), rekey(b, P[sheet]), rs, perm_only)
    for t in partners:
        for o in (0, 1):
            x, y = ("a", "b") if o == 0 else ("b", "a")
            rr = random.Random(f"pair|{variant}|{sheet}|{t}|{o}"); xs, ys = draw(S[sheet][x], rr), draw(S[t][y], rr)
            rs = random.Random(f"search|pair|{variant}|{sheet}|{t}|{o}")
            ceil = Search(Counter(xs), Counter(ys)).score({})
            if not planted_only: out["between"].append(gain(xs, ys, rs, perm_only))
            idp, bp = gain(rekey(xs, P[sheet]), rekey(ys, P[t]), rs, perm_only)
            out["between_pl"].append((idp, bp, ceil))
    return out


def init(sh, un, nn): G["sheets"], G["units"], G["N"] = sh, un, nn


def mean(x): x = list(x); return sum(x) / len(x) if x else float("nan")


def summarize(res, planted_only):
    rows = []
    for o in res:
        within = o["within"][1] - o["within"][0] if o["within"] else None
        wpl = o["within_pl"][1] - o["within_pl"][0]
        bpl = mean(b - i for i, b, _ in o["between_pl"])
        g = mean((b - i) / (c - i) for i, b, c in o["between_pl"] if c - i > 1e-9)
        row = {"sheet": "".join(o["sheet"]), "stratum": "/".join(o["stratum"]), "n": o["n"], "within_pl": wpl, "between_pl": bpl,
               "delta_pl": bpl - wpl, "recovery": g, "recovered": g >= .5}
        if within is not None:
            bt = mean(b - i for i, b in o["between"]); row |= {"within": within, "between": bt, "delta": bt - within,
                                                              "between_id": mean(i for i, _ in o["between"]), "within_id": o["within"][0]}
        rows.append(row)
    return rows


def pooled(rows, rnd=None):
    by = defaultdict(list)
    for x in rows: by[x["stratum"]].append(x)
    num = den = 0.0
    for v in by.values():
        if rnd: v = [rnd.choice(v) for _ in v]
        num += sum(x["delta"] for x in v); den += sum(x["delta_pl"] for x in v)
    return num / den


def report(rows, variant, many):
    by = defaultdict(list)
    for x in rows: by[x["stratum"]].append(x)
    md = [f"## T477 {variant}{' (many-to-one, exploratory)' if many else ''}\n",
          f"Sheets: {len(rows)}; recovered (g >= .5): {sum(x['recovered'] for x in rows)} ({100 * mean(x['recovered'] for x in rows):.0f}%)\n",
          "| Stratum | Sheets | N per half | Delta planted | Recovery g (mean) | Recovered | " + ("Within gain | Between gain | Delta observed | r |" if "delta" in rows[0] else ""),
          "|---|---:|---:|---:|---:|---:|" + ("---:|---:|---:|---:|" if "delta" in rows[0] else "")]
    for st, v in by.items():
        line = f"| {st} | {len(v)} | {v[0]['n']} | {mean(x['delta_pl'] for x in v):.4f} | {mean(x['recovery'] for x in v):.2f} | {sum(x['recovered'] for x in v)}/{len(v)} |"
        if "delta" in v[0]:
            line += f" {mean(x['within'] for x in v):.4f} | {mean(x['between'] for x in v):.4f} | {mean(x['delta'] for x in v):.4f} | {mean(x['delta'] for x in v) / mean(x['delta_pl'] for x in v):.2f} |"
        md.append(line)
    out = {"rows": rows, "recovered_frac": mean(x["recovered"] for x in rows)}
    if "delta" in rows[0]:
        rnd = random.Random(477); r = pooled(rows); bs = sorted(pooled(rows, rnd) for _ in range(2000))
        out |= {"r": r, "ci": [bs[50], bs[1949]]}
        md.append(f"\nPooled r = {r:.3f}, 95% bootstrap interval [{bs[50]:.3f}, {bs[1949]:.3f}].")
    return "\n".join(md), out


if __name__ == "__main__":
    repo, bibles, outd, variant = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[5]), sys.argv[6]
    many = "many" in sys.argv[7:]; outd.mkdir(parents=True, exist_ok=True); vx.setup(repo, Path(sys.argv[4]))
    path = repo / "voynich_20261028/data/ZL3b-n.txt"; H = headers(path); text = load_text(repo, variant, bibles)
    sh = sheets(H, text); strata = defaultdict(list)
    for k, s in sh.items(): strata[s["stratum"]].append(k)
    units, N = {}, {}
    for st, ks in strata.items():
        c = Counter(g for k in ks for w in sh[k]["a"] + sh[k]["b"] for g in w); units[st] = sorted(g for g, n in c.items() if n >= MING)
        N[st] = min(len(sh[k][h]) for k in ks for h in "ab")
    print(variant, {"/".join(s): (len(k), N[s]) for s, k in strata.items()}, flush=True)
    planted_only = variant == "voy_planted"
    with Pool(WORKERS, initializer=init, initargs=(sh, units, N)) as p:
        res = p.map(work, [(k, variant, planted_only, many) for k in sorted(sh)], chunksize=1)
    rows = summarize(res, planted_only); md, js = report(rows, variant, many)
    tag = variant + ("_many" if many else "")
    (outd / f"{tag}.md").write_text(md + "\n"); json.dump({"rows": rows, **js}, open(outd / f"{tag}.json", "w")); print(md)
