"""T573: where the cipher puts y, n and r inside words. Plan: results/t573/plan.md.
Usage: python3 -I -B -u t573_yn_r_inside.py REPO BIBLES WORK DL OUTDIR (results/t573)"""
import json, statistics, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t568_h2_parts as P  # noqa: E402
from t252_joins import joins  # noqa: E402  (T544 calls it as C.joins; t531_combined imports this same function)

U, N, SC = P.U, P.N, P.SC
GL, LENS, SEEDS, TOL = "ynrlm", range(2, 9), P.SEEDS, 1e-9
med = statistics.median


def words(chars):
    return [tuple(w) for ln in chars for w in ln]


def by_length(ws, g):
    """{length: [final, nonfinal]} for occurrences of g in words of that length."""
    out = {L: [0, 0] for L in LENS}; tot = [0, 0]
    for w in ws:
        for i, c in enumerate(w):
            if c != g: continue
            k = i == len(w) - 1; tot[not k] += 1
            if len(w) in out: out[len(w)][not k] += 1
    return out, tot


def split_pred(w, common):
    return any(w[:i] in common and w[i:] in common for i in range(1, len(w)))


def split2(w, common):
    """Exploratory: the same cut test, both parts at least two glyphs."""
    return any(w[:i] in common and w[i:] in common for i in range(2, len(w) - 1))


def nonfinal_y(ws):
    """Word types (as strings) with a y before the last position, with counts."""
    c = Counter(w for w in ws if "y" in w[:-1]); return c


def join_shares(ws, c):
    cnt = Counter(ws); common = {w for w, n in cnt.items() if n >= 5}
    tys = {w: split_pred(w, common) for w in c}
    types = sum(tys.values()) / len(tys); toks = sum(n for w, n in c.items() if tys[w]) / sum(c.values())
    t2 = {w: split2(w, common) for w in c}
    hap = [w for w in c if cnt[w] == 1]
    hs = sum(tys[w] for w in hap) / len(hap) if hap else float("nan")
    return {"types": len(c), "tokens": sum(c.values()), "type_share": types, "token_share": toks,
            "type_share2": sum(t2.values()) / len(t2), "token_share2": sum(n for w, n in c.items() if t2[w]) / sum(c.values()),
            "hapax_share2": sum(t2[w] for w in hap) / len(hap) if hap else float("nan"), "hapax_forms": len(hap), "hapax_share": hs, "joins_all_hapax": joins(ws)[1], "hapax_all": joins(ws)[0]}


def top20(ws, c):
    cnt = Counter(ws); common = {w for w, n in cnt.items() if n >= 5}
    return [("".join(w), n, split_pred(w, common), split2(w, common)) for w, n in c.most_common(20)]


if __name__ == "__main__":
    out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    U.mx.setup(Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve())
    voy = N.chars(N.flat(SC.structure("B")))
    texts = {f"T535 {s}": P.load_t535(s) for s in SEEDS}; texts["Voynich B"] = voy
    md, ok, res = ["## T573 controls", ""], True, {"controls": {}, "texts": {}}

    def say(*a):
        md.extend(a); (out / "controls.md").write_text("\n".join(md) + "\n"); print(*a, flush=True)

    t544 = json.loads((HERE.parent / "results/t544/t544.json").read_text())["voynich"]["B"]["split"]
    for name, ch in texts.items():
        ws = words(ch); parts, _ = P.parts(ch); flat = Counter(c for w in ws for c in w)
        row, c1ok, c2ok = {}, True, True
        for g in GL:
            bl, tot = by_length(ws, g)
            c1 = sum(tot) == flat[g] == parts[g]["count"] and sum(sum(v) for v in bl.values()) <= sum(tot)
            row[g] = {"by_length": {str(L): v for L, v in bl.items()}, "final": tot[0], "nonfinal": tot[1]}
            c1ok &= c1
        yfin = row["y"]["final"] / (row["y"]["final"] + row["y"]["nonfinal"]); t568y = dict(parts["y"]["next"])[" "]
        c2 = abs(yfin - t568y) <= TOL
        res["texts"][name] = {"glyphs": row, "tokens": len(ws), "y_after_space": yfin}
        say(f"- {name}: final+nonfinal = total = stream count = T568 count for y n r l m: {'ok' if c1ok else 'FAIL'}; "
            f"after-y space {yfin:.4%}, T568 {t568y:.4%}: {'ok' if c2 else 'FAIL'}")
        ok &= c1ok and c2
    ty = [res["texts"][f"T535 {s}"]["y_after_space"] for s in SEEDS]
    c3a = round(med(ty) * 100) == 77 and round(res["texts"]["Voynich B"]["y_after_space"] * 100) == 91
    say(f"- after-y space share, T535 median {med(ty):.2%}, Voynich B {res['texts']['Voynich B']['y_after_space']:.2%}; "
        f"rounded 77% and 91%: {'ok' if c3a else 'FAIL'}")
    vs = joins(SC.words(SC.structure("B")))[1]; c4 = abs(vs - t544) <= TOL
    say(f"- joins() on Voynich B {vs:.6f}, T544 stored {t544:.6f}: {'ok' if c4 else 'FAIL'}")
    ok &= c3a and c4
    res["controls_ok"] = ok
    say("", f"Controls: {'passed' if ok else 'FAILED, Voynich not scored'}.")
    (out / "t573.json").write_text(json.dumps(res, indent=1) + "\n")
    if not ok: sys.exit("control-failed")
    for name, ch in texts.items():
        ws = words(ch); c = nonfinal_y(ws)
        ci = Counter(w for w in ws if "y" in w[1:-1])
        nx = Counter(w[i + 1] for w in ws for i in range(len(w) - 1) if w[i] == "y")
        pos = {"initial": sum(w[0] == "y" and len(w) > 1 for w in ws),
               "interior": sum(w[i] == "y" for w in ws for i in range(1, len(w) - 1)),
               "final": sum(w[-1] == "y" for w in ws)}
        res["texts"][name].update(y_position=pos, top_interior=top20(ws, ci), interior_forms=[len(ci), sum(ci.values())], js=join_shares(ws, c), top=top20(ws, c), after_nonfinal_y=dict(nx.most_common(8)))
    pool = [w for s in SEEDS for w in words(texts[f"T535 {s}"])]; cp = nonfinal_y(pool)
    ipool = Counter(w for w in pool if "y" in w[1:-1])
    res["pooled"] = {"top_interior": top20(pool, ipool), "js": join_shares(pool, cp), "top": top20(pool, cp)}
    (out / "t573.json").write_text(json.dumps(res, indent=1) + "\n")
    print("scored", flush=True)
