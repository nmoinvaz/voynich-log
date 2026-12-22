"""T534: word types that change spelling per quire under each revision arm. Plan: results/t534/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t534_spelling_change.py REPO BIBLES WORK DL OUTDIR"""
import collections, functools, json, math, multiprocessing, os, statistics, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t530_edge_revisions as P  # noqa: E402

M, SC = P.M, P.M.SC
ARMS, SEEDS, TOP = ("r0", "t522", "t530"), range(590, 595), 50
JOBS = [(a, L, s) for a in ARMS for L in "AB" for s in SEEDS]
REPO_RES = Path(__file__).resolve().parent.parent / "results"
TMP = Path(tempfile.mkdtemp(prefix="t534_"))


def key(j): return "|".join(map(str, j))


def gen(job):
    """Text, truth, per-quire tables and the drift of one text."""
    arm, L, seed = job
    r = P.put(arm, TMP)
    T, truth = M.text("revise", L, r, seed)
    ds, count = M.desks("revise", L, r, seed)
    M.R.use(M.DECK[L])
    w = dict(M.N.cipher.CARD_WEIGHTS[False])
    pages = [[[list(map(list, ln)) for ln in para] for para in pg] for pg in T]
    return job, {"dump": M.F.dump(T), "truth": truth, "tabs": [d.G for d in ds], "w": w, "quire": M.QUIRES[L],
                 "pages": pages, "drift": SC.drift(SC.equal_pages(T)), "count": dict(count), "shared": P.P.shared(ds)}


def tokens(g, units):
    """(quire, unit or None if fused, spelling) per token; asserts the truth strings are runs of units."""
    out, i, k = [], 0, 0
    for pi, pg in enumerate(g["pages"]):
        for para in pg:
            for ln in para:
                for w in ln:
                    t = g["truth"][k]; k += 1; j, n = i, 0
                    while n < len(t): n += len(units[j]); j += 1
                    assert "".join(units[i:j]) == t, (k, t)
                    out.append((g["quire"][pi], units[i] if j - i == 1 else None, "".join(w))); i = j
    assert k == len(g["truth"])
    return out


def rep(tab, w, u):
    """Spelling -> chance of drawing it for unit u, deck-weighted."""
    tot, out = sum(w.values()), collections.defaultdict(float)
    if len(u) == 1:
        for t, k in w.items(): out[tab[f"unigram_{t}_{u}"]] += k / tot
    else:
        for t, k in w.items():
            for t2, k2 in w.items(): out[tab[f"prefix_{t}_{u[0]}"] + tab[f"suffix_{t2}_{u[1]}"]] += k * k2 / tot / tot
    return dict(out)


def analyse(g, units):
    tabs, w, toks = g["tabs"], g["w"], tokens(g, units)
    nq = len(tabs)
    count = collections.Counter(u for _, u, _ in toks if u)
    top = {u for u, _ in count.most_common(TOP)}
    obs = collections.defaultdict(set)
    perq = collections.defaultdict(list)
    for q, u, s in toks:
        perq[q].append((u, s))
        if u: obs[q, u].add(s)
    R = {}

    def repq(q, u):
        if (q, u) not in R: R[q, u] = rep(tabs[q], w, u)
        return R[q, u]

    rows = []
    for q in range(1, nq):
        P0, C = tabs[q - 1], tabs[q]
        log = [(c, P0[c], C[c]) for c in C if C[c] != P0[c]]
        row = {"quire": q, "edits": len(log), "by_col": dict(collections.Counter(c.split("_")[0] for c, _, _ in log)),
               "log": log, "tokens": len(perq[q])}
        types = collections.Counter(u for u, _ in perq[q] if u)
        for ref, tag in ((q - 1, "prev"), (0, "base")):
            for sub, name in ((None, "all"), (top, "top")):
                us = [u for u in types if sub is None or u in sub]
                chg = tchg = new = 0
                exp = 0.0
                for u in us:
                    b = set(repq(ref, u))
                    if set(repq(q, u)) != b: chg += 1; tchg += types[u]
                    exp += types[u] * sum(p for s, p in repq(q, u).items() if s not in b)
                for u, s in perq[q]:
                    if u and (sub is None or u in sub) and s not in repq(ref, u) and s not in obs.get((ref, u), ()): new += 1
                row[f"{tag}_{name}"] = {"types": len(us), "types_changed": chg, "tokens": sum(types[u] for u in us),
                                        "tokens_changed": tchg, "expected_new": exp, "observed_new": new}
        rows.append(row)
    return {"quires": nq, "fused": sum(u is None for _, u, _ in toks) / len(toks), "rows": rows}


def mean_share(rows, tag, name, k, den="tokens"):
    return statistics.mean(r[f"{tag}_{name}"][k] / r[f"{tag}_{name}"][den] for r in rows)


def summary(a):
    rows = a["rows"]
    out = {"edits": sum(r["edits"] for r in rows), "fused": a["fused"]}
    for tag in ("prev", "base"):
        for name in ("all", "top"):
            out[f"{tag}_{name}_types"] = mean_share(rows, tag, name, "types_changed", "types")
            out[f"{tag}_{name}_tokens"] = mean_share(rows, tag, name, "tokens_changed")
            out[f"{tag}_{name}_expected"] = mean_share(rows, tag, name, "expected_new")
            out[f"{tag}_{name}_observed"] = mean_share(rows, tag, name, "observed_new")
    return out


def spearman(x, y):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    a, b = rank(x), rank(y); ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b)); den = math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
    return num / den if den else float("nan")


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    M.R.setup(); OUT = M.U.OUT; OUT.mkdir(parents=True, exist_ok=True)
    M.page_info = functools.partial(M.page_info, Path(sys.argv[4]) / "ivtff" / "ZL3b-n.txt")
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES: M.GRAMMAR[role] = set().union(*(M.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, M.T8.edits = True, P.edits
    UNITS = list(M.U.UNITS["Latin"])
    ref = json.loads((REPO_RES / "t530" / "t530.json").read_text())
    pool = multiprocessing.get_context("fork").Pool(3)
    G = {}
    for j, g in pool.imap_unordered(gen, JOBS, 1):
        G[j] = g; print("generated", j, g["drift"], file=sys.stderr, flush=True)
    md = ["## T534 controls", ""]
    res = {}

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    c1 = {key(j): g["dump"] == (REPO_RES / "t530" / f"{j[1]}_seed{j[2]}.lines.jsonl").read_text() for j, g in G.items() if j[0] == "t530"}
    c2 = {key(j): max(abs(g["drift"][0] - ref["runs"][key(j)]["t448"]["drift"][0]), abs(g["drift"][1] - ref["runs"][key(j)]["t448"]["drift"][1]))
          for j, g in G.items()}
    c3 = {key(j): sum(s != M.BASE[c] for c, s in g["tabs"][-1].items()) == ref["runs"][key(j)]["codes_changed"] for j, g in G.items() if j[0] != "r0"}
    A = {j: analyse(g, UNITS) for j, g in G.items()}
    c4 = {"r0_logs_empty": all(sum(r["edits"] for r in A[j]["rows"]) == 0 for j in JOBS if j[0] == "r0"),
          "t530_edges_kept": all(M.glyphs(o)[0] == M.glyphs(n)[0] and M.glyphs(o)[-1] == M.glyphs(n)[-1]
                                 for j in JOBS if j[0] == "t530" for r in A[j]["rows"] for _, o, n in r["log"]),
          "none_shared": all(g["shared"] == 0 for g in G.values())}
    c5 = {key(j): len(g["truth"]) == ref["runs"][key(j)]["gates"]["tokens"] for j, g in G.items()}
    ok = all(c1.values()) and max(c2.values()) < 1e-9 and all(c3.values()) and all(c4.values()) and all(c5.values())
    res["controls"] = {"t530_byte_identical": c1, "drift_max_abs_diff": max(c2.values()), "codes_changed_match": c3, "checks": c4, "tokens_match": c5, "pass": ok}
    say("### Controls", "", f"1. T530 texts byte-identical to results/t530: {sum(c1.values())}/{len(c1)}",
        f"2. Drift rho and p equal t530.json: max abs diff {max(c2.values()):.2e} over {len(c2)} texts",
        f"3. Entries changed in the last quire equal t530.json: {sum(c3.values())}/{len(c3)}",
        f"4. {c4}", f"5. Token counts equal t530.json: {sum(c5.values())}/{len(c5)}", "", f"Controls pass: {ok}")
    (OUT / "t534.json").write_text(json.dumps(res, indent=1) + "\n")
    if not ok: sys.exit("control-failed: nothing related to drift is scored")

    S = {j: summary(A[j]) for j in JOBS}
    for j in JOBS: S[j]["rho"], S[j]["p"] = G[j]["drift"]
    res["quires"] = {L: A["t530", L, 590]["quires"] for L in "AB"}
    res["runs"] = {key(j): {"summary": S[j], "count": G[j]["count"], "rows": A[j]["rows"]} for j in JOBS}
    (OUT / "edit_log.jsonl").write_text("".join(json.dumps({"run": key(j), "quire": r["quire"], "edits": r["log"]}) + "\n" for j in JOBS for r in A[j]["rows"]))
    for v in res["runs"].values():
        for r in v["rows"]: r.pop("log")

    MEAS = ["edits", "prev_top_expected", "prev_top_tokens", "prev_all_expected", "prev_all_tokens", "prev_all_observed", "prev_all_types",
            "base_top_expected", "base_all_expected"]
    corr = {}
    for L in "AB":
        for label, arms in (("revised", ("t522", "t530")), ("pooled", ARMS), ("t522", ("t522",)), ("t530", ("t530",))):
            js = [(a, L, s) for a in arms for s in SEEDS]
            corr[f"{L}|{label}"] = {m: spearman([S[j][m] for j in js], [S[j]["rho"] for j in js]) for m in MEAS}
    med = {f"{a}|{L}": {m: statistics.median(S[a, L, s][m] for s in SEEDS) for m in MEAS + ["rho"]} for a in ARMS for L in "AB"}
    ratio = {L: {m: med[f"t530|{L}"][m] / med[f"t522|{L}"][m] for m in MEAS + ["rho"]} for L in "AB"}
    res["correlations"], res["medians"], res["ratio_t530_over_t522"] = corr, med, ratio
    d = {L: corr[f"{L}|revised"]["prev_top_expected"] - corr[f"{L}|revised"]["edits"] for L in "AB"}
    closer = {L: abs(math.log(ratio[L]["prev_top_expected"] / ratio[L]["rho"])) < abs(math.log(ratio[L]["edits"] / ratio[L]["rho"])) for L in "AB"}
    res["rule"] = {"spearman_difference_token_minus_edits": d, "token_ratio_closer_to_rho_ratio": closer}
    res["verdict"] = "favored" if all(v >= .3 for v in d.values()) and all(closer.values()) else \
        "refuted" if all(v <= -.3 for v in d.values()) else "undecided"
    (OUT / "t534.json").write_text(json.dumps(res, indent=1) + "\n")
    print("verdict:", res["verdict"], d, closer)
