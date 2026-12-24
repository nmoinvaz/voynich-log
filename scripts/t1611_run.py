"""T1611: does the longer of two one-unit twins sit further left in a paragraph line?

Usage: t1611_run.py STAGE DL OUT   (STAGE: twins | null | control | score)
Rule and choices: results/t1611/plan.md. Python standard library only.
"""
import csv, json, math, random, re, sys
from collections import Counter
from pathlib import Path
from statistics import median

SEED = 1611
NSHUF = 1000
MIN_TOK = 30
PLANT_D = 0.03
MIN_PAIRS = 15
CORPORA = {"it2a": "IT2a-n.txt", "zl3b": "ZL3b-n.txt"}
GAL = ("cth", "ckh", "cph", "cfh")
DIG = ("ch", "sh")


def units(w):
    out, i = [], 0
    while i < len(w):
        if w[i:i + 3] in GAL:
            out.append(w[i:i + 3]); i += 3
        elif w[i:i + 2] in DIG:
            out.append(w[i:i + 2]); i += 2
        else:
            out.append(w[i]); i += 1
    return out


def load(path):
    """Kept paragraph lines: list of (language, [words])."""
    lang, lines = {}, []
    for raw in open(path, encoding="utf-8"):
        if raw.startswith("#"):
            continue
        h = re.match(r"<(f\d+[rv]\d?)>\s", raw)
        if h:
            m = re.search(r"\$L=(\S)", raw)
            lang[h[1]] = m[1] if m else "?"
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+])P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = m[4].replace("<->", ".").replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        words = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if len(words) >= 4:
            lg = lang.get(m[1], "?")
            lines.append((lg if lg in "AB" else "O", words))
    return lines


def mid_counts(lines):
    c = Counter()
    for _, w in lines:
        c.update(w[1:-1])
    return c


def find_twins(counts):
    cand = {w for w, n in counts.items() if n >= MIN_TOK}
    kept, dropped = [], []
    for wp in sorted(cand):
        up = units(wp)
        expl = {}
        for i in range(len(up)):
            lst = up[:i] + up[i + 1:]
            if not lst:
                continue
            s = "".join(lst)
            if s in cand and units(s) == lst:
                expl.setdefault(s, []).append((i, up[i]))
        for w in sorted(expl):
            e = expl[w]
            row = dict(w=w, w_plus=wp, n_w=counts[w], n_wplus=counts[wp], unit=e[0][1], index=e[0][0],
                       place="initial" if e[0][0] == 0 else "final" if e[0][0] == len(up) - 1 else "medial")
            if all(u == "q" and i == 0 for i, u in e):
                dropped.append(row)
            else:
                kept.append(row)
    return kept, dropped


FIELDS = ["w", "w_plus", "n_w", "n_wplus", "unit", "index", "place"]


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, FIELDS, lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)


def read_csv(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    for r in rows:
        r["n_w"], r["n_wplus"], r["index"] = int(r["n_w"]), int(r["n_wplus"]), int(r["index"])
    return rows


class Model:
    """Per-type structure over the pair types; lines stored as mid-line type ids per language group."""

    def __init__(self, lines, pairs):
        self.pairs = pairs
        self.types = sorted({r["w"] for r in pairs} | {r["w_plus"] for r in pairs})
        self.tid = {t: i for i, t in enumerate(self.types)}
        nt = len(self.types)
        self.nt = nt
        self.pw = [self.tid[r["w"]] for r in pairs]
        self.pl = [self.tid[r["w_plus"]] for r in pairs]
        self.groups = [[], [], []]
        self.N = [[0] * nt for _ in range(3)]
        es, en = [0.0] * nt, [0] * nt
        for lg, w in lines:
            g = "ABO".index(lg)
            n = len(w)
            mids = [self.tid.get(x, -1) for x in w[1:-1]]
            self.groups[g].append((mids, n))
            m = n - 2
            for t in mids:
                if t >= 0:
                    self.N[g][t] += 1
                    es[t] += (m - 1) / m / (n - 1)
                    en[t] += 1
        self.p = [min(1.0, PLANT_D / (es[t] / en[t])) if en[t] else 0.0 for t in range(nt)]
        parent = list(range(nt))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for a, b in zip(self.pw, self.pl):
            parent[find(a)] = find(b)
        ln = [len(units(t)) for t in self.types]
        mn = {}
        for t in range(nt):
            r = find(t)
            mn[r] = min(mn.get(r, 99), ln[t])
        self.level = [ln[t] - mn[find(t)] for t in range(nt)]
        self.hmax = max(self.level)

    def sums(self, rng=None, plant=False, copy=True):
        """Per-group sums of r by type: observed order if rng is None, else a within-line shuffle."""
        S = [[0.0] * self.nt for _ in range(3)]
        level, p, hmax = self.level, self.p, self.hmax
        for g in range(3):
            Sg = S[g]
            for mids, n in self.groups[g]:
                if rng is not None:
                    if copy:
                        mids = list(mids)
                    rng.shuffle(mids)
                    if plant:
                        m = len(mids)
                        for a in range(hmax):
                            for j in range(1, m):
                                t = mids[j]
                                if t >= 0 and level[t] > a and rng.random() < p[t]:
                                    mids[j], mids[j - 1] = mids[j - 1], mids[j]
                inv = 1.0 / (n - 1)
                j = 1
                for t in mids:
                    if t >= 0:
                        Sg[t] += j * inv
                    j += 1
        return S

    def dvec(self, S, sel):
        """Per-pair (d, weight) or None for pair types missing in the selected groups."""
        out = []
        for a, b in zip(self.pw, self.pl):
            na = sum(self.N[g][a] for g in sel)
            nb = sum(self.N[g][b] for g in sel)
            if na == 0 or nb == 0:
                out.append(None)
                continue
            ra = sum(S[g][a] for g in sel) / na
            rb = sum(S[g][b] for g in sel) / nb
            out.append((ra - rb, na + nb))
        return out


SELS = {"all": (0, 1, 2), "A": (0,), "B": (1,)}


def cd(dv, idx=None):
    items = [x for k, x in enumerate(dv) if x is not None and (idx is None or k in idx)]
    if not items:
        return None, None, 0
    c = sum(1 for d, _ in items if d > 0)
    wsum = sum(w for _, w in items)
    return c, sum(d * w for d, w in items) / wsum, len(items)


def q99(v):
    return sorted(v)[989]


def med(v):
    s = sorted(v)
    return (s[499] + s[500]) / 2


def rnd(x, k=9):
    return None if x is None else round(x, k)


def stat_pack(vals):
    v = [x for x in vals if x is not None]
    return {"q99": rnd(q99(v)), "median": rnd(med(v))} if len(v) == NSHUF else None


def paths(dl, out, name):
    return Path(dl) / "ivtff" / CORPORA[name], Path(out)


def setup(name, dl, out):
    src, o = paths(dl, out, name)
    lines = load(src)
    pairs = read_csv(o / ("twins.csv" if name == "it2a" else "twins_zl3b.csv"))
    return lines, pairs, Model(lines, pairs), o


def stage_twins(dl, out):
    for name, fn, dn in (("it2a", "twins.csv", "twins_dropped.csv"), ("zl3b", "twins_zl3b.csv", "twins_dropped_zl3b.csv")):
        src, o = paths(dl, out, name)
        lines = load(src)
        c = mid_counts(lines)
        kept, dropped = find_twins(c)
        write_csv(o / fn, kept)
        write_csv(o / dn, dropped)
        print(name, "lines", len(lines), "mid tokens", sum(c.values()), "types>=30", sum(1 for n in c.values() if n >= MIN_TOK),
              "pairs", len(kept), "dropped initial-q", len(dropped))


def unit_groups(pairs):
    g = {}
    for k, r in enumerate(pairs):
        g.setdefault(r["unit"], set()).add(k)
    return g


def stage_null(dl, out):
    for name in CORPORA:
        lines, pairs, M, o = setup(name, dl, out)
        rng = random.Random(SEED)
        ug = unit_groups(pairs)
        K = len(pairs)
        series = {g: {"C": [], "D": []} for g in SELS}
        useries = {u: {"C": [], "D": []} for u in ug}
        s1, s2 = [0.0] * K, [0.0] * K
        S = None
        base = M
        # shuffle in place, chained from the file order
        for it in range(NSHUF):
            S = base.sums(rng, copy=False)
            for g, sel in SELS.items():
                dv = base.dvec(S, sel)
                c, d, _ = cd(dv)
                series[g]["C"].append(c)
                series[g]["D"].append(d)
                if g == "all":
                    for k, x in enumerate(dv):
                        s1[k] += x[0]
                        s2[k] += x[0] ** 2
                    for u, idx in ug.items():
                        cu, du, _ = cd(dv, idx)
                        useries[u]["C"].append(cu)
                        useries[u]["D"].append(du)
        sd = [math.sqrt(max(s2[k] / NSHUF - (s1[k] / NSHUF) ** 2, 0.0)) for k in range(K)]
        phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
        expC = sum(phi(PLANT_D / s) for s in sd)
        res = {"corpus": name, "pairs": K, "seed": SEED, "shuffles": NSHUF,
               "groups": {g: {"C": stat_pack(series[g]["C"]), "D": stat_pack(series[g]["D"])} for g in SELS},
               "units": {u: {"n": len(ug[u]), "C": stat_pack(useries[u]["C"]), "D": stat_pack(useries[u]["D"])} for u in sorted(ug)},
               "pair_sd": [rnd(s) for s in sd],
               "levels": {"max": M.hmax, "p_min": rnd(min(M.p[t] for t in range(M.nt) if M.level[t])) if M.hmax else None,
                          "p_max": rnd(max(M.p[t] for t in range(M.nt) if M.level[t])) if M.hmax else None},
               "power": {"planted_D_nominal": PLANT_D, "q99_D": rnd(q99(series["all"]["D"])),
                         "margin_D": rnd(PLANT_D - q99(series["all"]["D"])),
                         "ratio_D": rnd(PLANT_D / q99(series["all"]["D"])),
                         "q99_C": q99(series["all"]["C"]), "expected_planted_C": rnd(expC, 3),
                         "margin_C": rnd(expC - q99(series["all"]["C"]), 3)},
               "null_all": {"C": series["all"]["C"], "D": [rnd(x) for x in series["all"]["D"]]}}
        (o / f"null_{name}.json").write_text(json.dumps(res, sort_keys=True, indent=1) + "\n")
        print(name, json.dumps({k: res[k] for k in ("pairs", "levels", "power")}, sort_keys=True))
        print(name, "null all", res["groups"]["all"])


def passes(dv, nul):
    c, d, _ = cd(dv)
    return c > nul["groups"]["all"]["C"]["q99"] and d > nul["groups"]["all"]["D"]["q99"], c, d


def stage_control(dl, out):
    for name in CORPORA:
        lines, pairs, M, o = setup(name, dl, out)
        nul = json.loads((o / f"null_{name}.json").read_text())
        rows = {}
        for kind, base in (("planted", SEED * 1000), ("unplanted", SEED * 1000 + 100)):
            res = []
            for i in range(20):
                rng = random.Random(base + i)
                S = M.sums(rng, plant=(kind == "planted"))
                ok, c, d = passes(M.dvec(S, SELS["all"]), nul)
                res.append({"copy": i, "C": c, "D": rnd(d), "pass": ok})
            rows[kind] = res
        pp = sum(r["pass"] for r in rows["planted"])
        up = sum(r["pass"] for r in rows["unplanted"])
        verdict = "pass" if pp >= 18 and up <= 1 else "control-failed"
        res = {"corpus": name, "planted_pass": pp, "unplanted_pass": up, "verdict": verdict,
               "mean_D_planted": rnd(sum(r["D"] for r in rows["planted"]) / 20),
               "mean_C_planted": rnd(sum(r["C"] for r in rows["planted"]) / 20, 3),
               "mean_D_unplanted": rnd(sum(r["D"] for r in rows["unplanted"]) / 20),
               "mean_C_unplanted": rnd(sum(r["C"] for r in rows["unplanted"]) / 20, 3),
               "null_q99_D": nul["groups"]["all"]["D"]["q99"], "null_q99_C": nul["groups"]["all"]["C"]["q99"],
               "copies": rows}
        (o / f"control_{name}.json").write_text(json.dumps(res, sort_keys=True, indent=1) + "\n")
        print(name, {k: v for k, v in res.items() if k != "copies"})


def stage_score(dl, out):
    o = Path(out)
    ctl = json.loads((o / "control_it2a.json").read_text())
    ctlz = json.loads((o / "control_zl3b.json").read_text())
    summary = {}
    for name in CORPORA:
        lines, pairs, M, _ = setup(name, dl, out)
        nul = json.loads((o / f"null_{name}.json").read_text())
        npairs = len(pairs)
        entry = {"corpus": name, "pairs": npairs, "control": (ctl if name == "it2a" else ctlz)["verdict"]}
        if name == "it2a":
            if npairs < MIN_PAIRS:
                entry["verdict"] = "undecided"
            elif ctl["verdict"] != "pass":
                entry["verdict"] = "control-failed"
        if "verdict" in entry:
            summary[name] = entry
            continue
        if ctl["verdict"] != "pass":
            entry["verdict"] = "not scored (IT2a control did not pass)"
            summary[name] = entry
            continue
        S = M.sums()
        ug = unit_groups(pairs)
        entry["groups"] = {}
        for g, sel in SELS.items():
            dv = M.dvec(S, sel)
            c, d, n = cd(dv)
            ng = nul["groups"][g]
            entry["groups"][g] = {"pairs": n, "C": c, "D": rnd(d),
                                  "C_q99": ng["C"]["q99"], "C_median": ng["C"]["median"],
                                  "D_q99": ng["D"]["q99"], "D_median": ng["D"]["median"]}
            if g == "all":
                dall = dv
        entry["units"] = {}
        for u, idx in sorted(ug.items()):
            c, d, n = cd(dall, idx)
            nu = nul["units"][u]
            entry["units"][u] = {"pairs": n, "C": c, "D": rnd(d), "D_q99": nu["D"]["q99"] if nu["D"] else None,
                                 "D_median": nu["D"]["median"] if nu["D"] else None}
        a = entry["groups"]["all"]
        sup = a["C"] > a["C_q99"] and a["D"] > a["D_q99"]
        ref = a["C"] <= a["C_median"]
        entry["verdict"] = "supported" if sup else "refuted" if ref else "mixed"
        entry["C_exceeds_q99"], entry["D_exceeds_q99"], entry["C_at_or_below_median"] = a["C"] > a["C_q99"], a["D"] > a["D_q99"], ref
        summary[name] = entry
        with open(o / f"pairs_{name}.csv", "w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f, lineterminator="\n")
            wr.writerow(["w", "w_plus", "n_w", "n_wplus", "unit", "place", "mean_r_w", "mean_r_wplus", "d"])
            for r, (a_, b_, x) in zip(pairs, zip(M.pw, M.pl, dall)):
                na, nb = sum(M.N[g][a_] for g in range(3)), sum(M.N[g][b_] for g in range(3))
                ra, rb = sum(S[g][a_] for g in range(3)) / na, sum(S[g][b_] for g in range(3)) / nb
                wr.writerow([r["w"], r["w_plus"], na, nb, r["unit"], r["place"], f"{ra:.4f}", f"{rb:.4f}", f"{ra - rb:+.4f}"])
    (o / "score.json").write_text(json.dumps(summary, sort_keys=True, indent=1) + "\n")
    print(json.dumps(summary, sort_keys=True, indent=1))


if __name__ == "__main__":
    stage, dl, out = sys.argv[1:4]
    {"twins": stage_twins, "null": stage_null, "control": stage_control, "score": stage_score}[stage](dl, out)
