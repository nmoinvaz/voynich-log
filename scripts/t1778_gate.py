"""T1778 gate: IT2a must match ZL3b glyph by glyph and Naibbe must not.
Usage: python3.14 -B -s scripts/t1778_gate.py"""
import concurrent.futures, hashlib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1768_lib as L  # noqa: E402
import t1774_stat as T  # noqa: E402
import t1778_stat as S  # noqa: E402

OUT = HERE.parent / "results/t1778"
NAIBBE = Path.home() / "Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt"


def naibbe():
    """As eva_text() of t1774_explore.py."""
    out = []
    for line in open(NAIBBE, encoding="utf-8", errors="replace"):
        if line.startswith("#"): continue
        ws = [tuple(T.EVA.findall(w)) for w in re.split(r"[\s.,]+", line.strip().lower()) if re.fullmatch(r"[a-z]+", w)]
        if ws: out.append(ws)
    return out


def score(lines): return {str(s): S.per_glyph(lines, s) for s in T.STAT_SEEDS}


def main():
    v = {k: [[tuple(w) for w in ln] for ln in x] for k, x in L.voynich().items()}
    texts = {"ZL A": v["ZL A"], "ZL B": v["ZL B"], "IT A": v["IT A"], "IT B": v["IT B"], "Naibbe": naibbe()}
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        runs = dict(zip(texts, pool.map(score, texts.values())))
    med = {n: S.median_of(list(r.values())) for n, r in runs.items()}
    pairs = [(f"IT2a {lg}", f"IT {lg}", f"ZL {lg}", "positive") for lg in "AB"]
    pairs += [(f"Naibbe, ZL3b {lg}", "Naibbe", f"ZL {lg}", "model") for lg in "AB"]
    pairs += [("ZL3b A against B (not deciding)", "ZL A", "ZL B", "model")]
    res = {}
    for name, x, ref, bar in pairs:
        r = S.compare(med[x], med[ref], S.BARS[bar])
        r["match_by_seed"] = {s: S.compare(runs[x][s], runs[ref][s], S.BARS[bar])["match"] for s in runs[x]}
        res[name] = r
    tests = {n: res[n]["match"] for n in ("IT2a A", "IT2a B")}
    tests |= {n: not res[n]["match"] for n in ("Naibbe, ZL3b A", "Naibbe, ZL3b B")}
    passed = all(tests.values())
    (OUT / "gate.json").write_text(json.dumps(dict(naibbe_sha256=hashlib.sha256(NAIBBE.read_bytes()).hexdigest(),
                                                   runs=runs, medians=med, compared=res, tests=tests, passed=passed), indent=1) + "\n")
    md = ["# T1778 gate", "", "| compared | shared | rho | J | J, own sets | matching seeds | verdict |", "|---|---:|---:|---:|---:|---:|---|"]
    for n, r in res.items():
        verdict = ("pass" if tests[n] else "FAIL") if n in tests else ("match" if r["match"] else "no match")
        rho = "-" if r["rho"] is None else f"{r['rho']:.2f}"
        md.append(f"| {n} | {r['shared']} | {rho} | {r['J']:.2f} | {r['J_own_sets']:.2f} | "
                  f"{sum(r['match_by_seed'].values())} of 5 | {verdict} |")
    md += ["", f"Gate: {'passed' if passed else 'FAILED'}."]
    (OUT / "gate.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
