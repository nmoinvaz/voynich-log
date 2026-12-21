"""T442b: EVA tables for the native alphabets (GC v101, FG FSG, CD Currier), word agreement, and a which-side check of
independence from ZL and IT2a.

The archive holds no v101, FSG or Currier to EVA table, and the acquisition plan lists none, so each table is learned
from the transcriptions themselves. Units: one character, or one '@nnn;' code; for FSG the gallows + Z pairs (DZ HZ PZ
FZ, the bench gallows) are one unit, since Z alone never stands for a glyph there (checked below). Word pairs: paragraph
loci that the native file and the reference share with the same token count, the native token free of '?' and '@'
codes, the reference token plain a-z. Model: each unit writes an EVA string of 0-4 characters, monotone, learned by
EM (10 rounds from uniform, 15,000 sampled pairs). A unit gets its most likely string if it was seen >= 10 times and
that string holds >= .5 of its expected count; every other unit, every '@' code and '?' become '?' (unreadable), so
loaders drop the token as they drop ZL's rare glyphs. Tables are learned three ways: on ZL, on IT2a, and on both
pooled; the pooled table is the one later scripts use.

Agreement (word identity, case folded): on the same-count lines, and on all common lines by word alignment
(difflib matches / mean token count). Each native file is rendered with the table learned on the other reference
when compared with ZL or IT2a, so a table never scores against the text it was fit to.
Which side: at word positions where ZL, IT2a and the native file have the same token count and ZL and IT2a differ,
the share of positions where the native word equals ZL's, IT2a's, or neither. A file copied from ZL sides with ZL.
Usage: t442b_map.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, difflib, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t442_ivtff as V  # noqa: E402
import t442a_survey as S  # noqa: E402

NATIVE = {"GC": "GC2a-n.txt", "FG": "FG2a-n.txt", "CD": "CD2a-n.txt"}
REFS = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
MAXP, NIT, NPAIR, MINC, MINSHARE, SEED = 4, 10, 15000, 10, .5, 4420
DIGRAPHS = {"FG": {"DZ", "HZ", "PZ", "FZ"}}
EMPTY_W = .05


def units(name, toks):
    if name not in DIGRAPHS: return toks
    out = []
    for t in toks:
        u = []
        for c in t:
            if u and u[-1] + c in DIGRAPHS[name]: u[-1] += c
            else: u.append(c)
        out.append(tuple(u))
    return out


def load(dl, f, name=None):
    meta, loci = V.read(dl / "ivtff" / f)
    for l in loci: l["toks"] = units(name, l["toks"]) if name else l["toks"]
    return meta, S.ploci(loci)


def evaword(t):
    w = "".join(t).lower(); return w if re.fullmatch(r"[a-z]+", w) else None


def pairs(X, R):
    out = []
    for k in sorted(set(X) & set(R)):
        a, b = X[k]["toks"], R[k]["toks"]
        if len(a) != len(b): continue
        for x, y in zip(a, b):
            e = evaword(y)
            if e and "?" not in x and not any(u.startswith("@") for u in x) and len(e) <= MAXP * len(x): out.append((x, e))
    return out


def em(P0):
    P = None
    for _ in range(NIT):
        C = collections.defaultdict(collections.Counter)
        for xs, e in P0:
            n, m = len(xs), len(e)
            pr = (lambda u, s: (EMPTY_W if not s else 1.0)) if P is None else (lambda u, s: P[u].get(s, 1e-7))
            a = [[0.0] * (m + 1) for _ in range(n + 1)]; a[0][0] = 1.0
            for i in range(1, n + 1):
                u = xs[i - 1]
                for j in range(m + 1):
                    s = 0.0
                    for k in range(min(MAXP, j) + 1):
                        if a[i - 1][j - k]: s += a[i - 1][j - k] * pr(u, e[j - k:j])
                    a[i][j] = s
            Z = a[n][m]
            if Z <= 0: continue
            b = [[0.0] * (m + 1) for _ in range(n + 1)]; b[n][m] = 1.0
            for i in range(n, 0, -1):
                u = xs[i - 1]
                for j in range(m, -1, -1):
                    if not b[i][j]: continue
                    for k in range(min(MAXP, j) + 1):
                        if a[i - 1][j - k]:
                            p = pr(u, e[j - k:j]); C[u][e[j - k:j]] += a[i - 1][j - k] * p * b[i][j] / Z; b[i - 1][j - k] += p * b[i][j]
        P = {u: {s: v / sum(c.values()) for s, v in c.items()} for u, c in C.items()}
    return P, C


def table(C):
    T, rows = {}, []
    for u, c in sorted(C.items(), key=lambda x: -sum(x[1].values())):
        tot = sum(c.values()); best, v = c.most_common(1)[0]; share = v / tot
        ok = tot >= MINC and share >= MINSHARE and not u.startswith("@") and u != "?"
        T[u] = best if ok else "?"; rows.append((u, tot, best, share, ok, c.most_common(3)))
    return T, rows


def rendered(X, T):
    return {k: dict(l, eva=[V.eva_word(t, T).lower() for t in l["toks"]]) for k, l in X.items()}


def agree(A, B, ka="eva", kb="eva"):
    n = m = 0; al = tot = 0.0
    for k in sorted(set(A) & set(B)):
        a, b = A[k][ka], B[k][kb]
        if len(a) == len(b):
            n += len(a); m += sum(x == y for x, y in zip(a, b))
        al += sum(bl.size for bl in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()); tot += (len(a) + len(b)) / 2
    return m / max(n, 1), n, al / max(tot, 1)


def sides(Z, I, X):
    c = collections.Counter()
    for k in sorted(set(Z) & set(I) & set(X)):
        a, b, x = Z[k]["eva"], I[k]["eva"], X[k]["eva"]
        if not (len(a) == len(b) == len(x)): continue
        for p, q, r in zip(a, b, x):
            if p != q: c["ZL" if r == p else "IT2a" if r == q else "neither"] += 1
    return c


if __name__ == "__main__":
    repo, dl, outd = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5]); outd.mkdir(parents=True, exist_ok=True)
    ref = {r: load(dl, f)[1] for r, f in REFS.items()}
    for r in ref: ref[r] = {k: dict(l, eva=["".join(t).lower() for t in l["toks"]]) for k, l in ref[r].items()}
    md = ["## T442b: EVA tables for v101, FSG and Currier, word agreement and which side\n",
          "Tables learned by EM alignment against ZL, IT2a and both pooled (method in the docstring). A unit maps to '?' unless seen >= 10 "
          "times with one EVA string holding >= .5 of its count. Agreement uses the table learned on the other reference.\n"]
    zi = agree(ref["ZL"], ref["IT2a"]); out_tables = {}
    md += ["### Word agreement\n", "| Pair | Word identity, same-count lines (tokens) | Aligned word share, all common lines |", "|---|---|---:|",
           f"| ZL vs IT2a | {zi[0]:.3f} ({zi[1]:,}) | {zi[2]:.3f} |"]
    body, side_rows = [], []
    for name, f in NATIVE.items():
        meta, X = load(dl, f, name)
        if name in DIGRAPHS:
            z = [(t[i - 1] if i else "") for l in load(dl, f)[1].values() for t in l["toks"] for i, c in enumerate(t) if c == "Z"]
            cz = collections.Counter(z); body.append(f"FSG 'Z' after D/H/P/F: {sum(cz[g] for g in 'DHPF')} of {len(z)} (others: {dict(cz.most_common(6))}).\n")
        T, rows = {}, {}
        for r in ("ZL", "IT2a", "pooled"):
            P0 = pairs(X, ref["ZL"]) + pairs(X, ref["IT2a"]) if r == "pooled" else pairs(X, ref[r])
            rnd = random.Random(SEED); P0 = rnd.sample(P0, min(NPAIR, len(P0)))
            _, C = em(P0); T[r], rows[r] = table(C); print(name, r, len(P0), file=sys.stderr, flush=True)
        out_tables[name] = T["pooled"]
        same = sum(T["ZL"].get(u) == T["IT2a"].get(u) == T["pooled"][u] for u in T["pooled"] if T["pooled"][u] != "?")
        mapped = sum(v != "?" for v in T["pooled"].values())
        RX = {r: rendered(X, T[r]) for r in ("ZL", "IT2a", "pooled")}
        a1, a2 = agree(RX["IT2a"], ref["ZL"]), agree(RX["ZL"], ref["IT2a"])
        md += [f"| {name} (IT2a table) vs ZL | {a1[0]:.3f} ({a1[1]:,}) | {a1[2]:.3f} |", f"| {name} (ZL table) vs IT2a | {a2[0]:.3f} ({a2[1]:,}) | {a2[2]:.3f} |"]
        for tname in ("pooled", "ZL", "IT2a"):
            s = sides(ref["ZL"], ref["IT2a"], RX[tname]); n = sum(s.values()) or 1
            side_rows.append(f"| {name} | {tname} | {n:,} | {s['ZL'] / n:.3f} | {s['IT2a'] / n:.3f} | {s['neither'] / n:.3f} |")
        toks = [t for l in X.values() for t in l["toks"]]; drop = sum(any(T["pooled"].get(u, "?") == "?" for u in t) for t in toks)
        body += [f"### {name} ({f}): {mapped} units mapped, {same} of them the same in all three tables; tokens made unreadable {drop:,} of {len(toks):,} ({drop / len(toks):.3f})\n",
                 "| Unit | Count (pooled, expected) | EVA (pooled) | Share | Mapped | ZL table | IT2a table | Next strings (pooled) |", "|---|---:|---|---:|---|---|---|---|"]
        for u, tot, best, share, ok, top in rows["pooled"]:
            nxt = ", ".join(f"{s or '(empty)'} {v / tot:.2f}" for s, v in top[1:])
            body.append(f"| `{u}` | {tot:,.0f} | {best or '(empty)'} | {share:.2f} | {'yes' if ok else 'no'} | {T['ZL'].get(u, '-') or '(empty)'} | {T['IT2a'].get(u, '-') or '(empty)'} | {nxt} |")
        body.append("")
    md += ["", "### Which side, where ZL and IT2a differ (same token count in all three)\n",
           "| File | Table | Positions | Equals ZL | Equals IT2a | Neither |", "|---|---|---:|---:|---:|---:|"] + side_rows + [""] + body
    (outd / "t442b_tables.json").write_text(json.dumps(out_tables, indent=1, sort_keys=True))
    (outd / "t442b_map.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
