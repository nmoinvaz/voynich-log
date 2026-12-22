"""T568: each symbol's part of h2, T535 B verdict texts against Voynich B. Plan: results/t568/plan.md.
Usage: python3 -I -B -u t568_h2_parts.py REPO BIBLES WORK DL OUTDIR"""
import json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gates  # noqa: E402
import t509_deck_fresh as D9  # noqa: E402

U, N, SC = D9.U, D9.N, D9.SC
SEEDS, SHUF_SEED, STAB = range(610, 615), 568, range(1000, 1020)
TOL = 1e-9


def parts(chars):
    """Per symbol: p(c), H(next|c), part p*H, top three next symbols; plus the total (sum of parts)."""
    s = gates.stream(chars); first = Counter(s[:-1]); pair = defaultdict(Counter)
    for a, b in zip(s, s[1:]): pair[a][b] += 1
    n = len(s) - 1; out = {}
    for c, k in first.items():
        h = -sum(v / k * math.log2(v / k) for v in pair[c].values())
        out[c] = {"count": k, "p": k / n, "H": h, "part": k / n * h,
                  "next": [(b, v / k) for b, v in pair[c].most_common(3)]}
    return out, sum(v["part"] for v in out.values())


def shuffled(chars, seed):
    rnd = random.Random(seed); out = []
    for ln in chars:
        row = []
        for w in ln:
            w = list(w); rnd.shuffle(w); row.append(tuple(w))
        out.append(row)
    return out


def load_t535(seed):
    p = HERE.parent / "results" / "t535" / f"B_seed{seed}.lines.jsonl"
    return [[tuple("".join(w)) for w in json.loads(l)] for l in p.read_text().splitlines()]


if __name__ == "__main__":
    out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    U.mx.setup(Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve())
    voy = N.chars(N.flat(SC.structure("B")))
    texts = {f"T535 {s}": load_t535(s) for s in SEEDS}; texts["Voynich B"] = voy
    t535 = json.loads((HERE.parent / "results/t535/t535.json").read_text())["runs"]
    t564 = json.loads((HERE.parent / "results/t564/t564.json").read_text())["voynich"]["B"]["gates"]["h2c"]
    res = {"controls": {}, "texts": {}}; md = ["## T568 controls", ""]
    ok = True

    def say(*a):
        md.extend(a); (out / "controls.md").write_text("\n".join(md) + "\n"); print(*a, flush=True)

    for name, ch in texts.items():
        P, tot = parts(ch); h = gates.h2(ch)
        stored = t535[f"full|B|{name.split()[-1]}"]["gates"]["h2c"] if name.startswith("T535") else t564
        c1, c2 = abs(tot - h) <= TOL, abs(h - stored) <= TOL
        res["controls"][name] = {"sum": tot, "h2": h, "stored": stored, "sum_ok": c1, "stored_ok": c2}
        say(f"- {name}: parts sum {tot:.12f}, gates.h2 {h:.12f}, stored {stored:.12f}; sum {'ok' if c1 else 'FAIL'}, "
            f"stored {'ok' if c2 else 'FAIL'}")
        ok &= c1 and c2
        res["texts"][name] = {"h2": h, "tokens": sum(map(len, ch)), "parts": P}
    shuf = {}
    for name in ("T535 610", "Voynich B"):
        sh = shuffled(texts[name], SHUF_SEED); P, tot = parts(sh); h = gates.h2(sh)
        P0 = res["texts"][name]["parts"]
        same = (sorted(map(len, (w for ln in sh for w in ln))) == sorted(map(len, (w for ln in texts[name] for w in ln)))
                and all(abs(P[c]["p"] - P0[c]["p"]) < 1e-15 and P[c]["count"] == P0[c]["count"] for c in P0) and set(P) == set(P0))
        c1 = abs(tot - h) <= TOL
        st = [gates.h2(shuffled(texts[name], s)) for s in STAB]
        shuf[name] = {"parts": P, "h2": h, "sum_ok": c1, "same_counts": same,
                      "stab": {"mean": statistics.mean(st), "min": min(st), "max": max(st)}}
        say(f"- shuffled within word, {name}: parts sum {tot:.12f}, gates.h2 {h:.12f}, sum {'ok' if c1 else 'FAIL'}; "
            f"letter counts, p(c) and word lengths {'unchanged' if same else 'CHANGED'}; 20 more shuffles h2 mean "
            f"{shuf[name]['stab']['mean']:.4f}, range {min(st):.4f} to {max(st):.4f}")
        ok &= c1 and same
    res["shuffled"] = shuf; res["controls_ok"] = ok
    say("", f"Controls: {'passed' if ok else 'FAILED, Voynich not scored'}.")
    (out / "t568.json").write_text(json.dumps(res, indent=1) + "\n")
    if not ok: sys.exit("control-failed")
