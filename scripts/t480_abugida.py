"""T480 step 1: a blind base/mark split of symbols, on syllable-coded Latin and Italian and on the Voynich. Design: results/t480/plan.md.
Usage: t480_abugida.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t328_gap_junction import lines as ivtff_lines  # noqa: E402
from t391_vowel_placement import sukhotin  # noqa: E402

VOWELS, SEED = set("aeiouy"), 480
KMIN, KMAX, TMIN, TMAX, FLOOR = 3, 12, .20, .50, .002
CFLOOR, PURITY = .01, .90


def plain(lang):
    ws = ("".join(c for c in unicodedata.normalize("NFD", w) if "a" <= c <= "z") for w in vx.bible(lang))
    return [tuple(w) for w in ws if w]


def syllabify(w):
    """Signs as (type, letter): C consonant, M vowel mark, V independent vowel."""
    out, i = [], 0
    while i < len(w):
        if w[i] in VOWELS: out.append(("V", w[i])); i += 1; continue
        out.append(("C", w[i])); i += 1
        if i < len(w) and w[i] in VOWELS:
            if w[i] != "a": out.append(("M", w[i]))
            i += 1
    return tuple(out)


def encode(words):
    ws = [syllabify(w) for w in words]; signs = sorted({s for w in ws for s in w}); ids = list(range(len(signs)))
    random.Random(SEED).shuffle(ids); key = {s: f"g{i:02d}" for s, i in zip(signs, ids)}
    return [tuple(key[s] for s in w) for w in ws], {v: k for k, v in key.items()}


def counts(words):
    tot = collections.Counter(s for w in words for s in w)
    big = collections.Counter(p for w in words for p in zip(w, w[1:]))
    return tot, big, collections.Counter(w[0] for w in words)


def shares(words, M):
    tot, big, ini = counts(words); n = sum(tot[s] for s in M)
    return {"mm": sum(big[a, b] for a in M for b in M) / n, "initial": sum(ini[s] for s in M) / n, "tokens": n / sum(tot.values()),
            "starts": sum(w[0] in M for w in words) / len(words), "class": sorted(M)}


def best_split(words, with_initial):
    """Exact minimum over admissible mark classes of (mark-mark pairs [+ word-initial marks]) / mark tokens."""
    tot, big, ini = counts(words); N = sum(tot.values())
    syms = [s for s, v in tot.most_common() if v >= FLOOR * N]; n = len(syms); t = [tot[s] for s in syms]
    own = [big[s, s] + (ini[s] if with_initial else 0) for s in syms]
    both = [[big[a, b] + big[b, a] for b in syms] for a in syms]
    rest = [sum(t[i:]) for i in range(n + 1)]; lo, hi = TMIN * N, TMAX * N
    best = [1, 0, ()]  # violations, tokens, members
    M = []

    def walk(start, viol, tok):
        for j in range(start, n):
            if tok + rest[j] < lo: return
            tk = tok + t[j]
            if tk > hi: continue
            v = viol + own[j] + sum(both[i][j] for i in M)
            cap = min(hi, tk + rest[j + 1])
            if v * best[1] > best[0] * cap and best[1]: continue  # violations only grow, so no extension can tie the best
            M.append(j)
            if len(M) >= KMIN and tk >= lo:
                d = v * best[1] - best[0] * tk
                if not best[1] or d < 0 or (d == 0 and tk > best[1]): best[:] = [v, tk, tuple(M)]
            if len(M) < KMAX: walk(j + 1, v, tk)
            M.pop()

    walk(0, 0, 0)
    return {syms[i] for i in best[2]}


def analyse(words):
    V = sukhotin(words); tot = counts(words)[0]
    out = {"words": len(words), "tokens": sum(tot.values()), "types": len(tot),
           "S1": shares(words, best_split(words, False)), "S2": shares(words, best_split(words, True))}
    if V: out["sukhotin"] = shares(words, V)
    return out


def purity(words, M, truth):
    tot = counts(words)[0]; hit = sum(tot[s] for s in M if truth[s][0] == "M"); marks = sum(v for s, v in tot.items() if truth[s][0] == "M")
    return hit / sum(tot[s] for s in M), hit / marks


def pct(x): return f"{100 * x:.2f}%"


def row(name, split, r, names=None, extra=""):
    cl = " ".join(sorted(names[s][0] + ":" + names[s][1] for s in r["class"])) if names else " ".join(r["class"])
    return f"| {name} | {split} | {cl} | {pct(r['tokens'])} | {pct(r['mm'])} | {pct(r['initial'])} | {pct(r['starts'])} |{extra}"


HEAD = "| Text | Split | Mark class | Mark tokens | MM | Initial | Words starting with a mark |"
RULE = "|---|---|---|---:|---:|---:|---:|"

if __name__ == "__main__":
    repo, bib, dl, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    vx.setup(repo, dl); outd.mkdir(parents=True, exist_ok=True); res = {"control": {}, "negative": {}, "voynich": {}, "extra": {}}
    md = ["# T480 step 1: base and mark classes", "",
          "MM and Initial are shares of mark-class tokens. S1 minimizes MM; S2 minimizes MM + Initial. Controls use the first 60,000 words.", "",
          "## Positive control: syllable-coded Bibles", "", HEAD + " Purity | Recall |", RULE + "---:|---:|"]
    ok = True
    for lang in ("Latin", "Italian"):
        words, truth = encode(plain(lang))
        with open(outd / f"control_{lang.lower()}.lines.jsonl", "w") as f:
            for i in range(0, len(words), 10): f.write(json.dumps(words[i:i + 10], separators=(",", ":")) + "\n")
        r = analyse(words); M = {s for s, k in truth.items() if k[0] == "M"}; r["true"] = shares(words, M)
        md.append(row(lang, "true marks", r["true"], truth, " | |"))
        for k in ("S1", "S2", "sukhotin"):
            p, rc = purity(words, r[k]["class"], truth); r[k]["purity"], r[k]["recall"] = p, rc
            md.append(row(lang, k, r[k], truth, f" {pct(p)} | {pct(rc)} |"))
            if k != "sukhotin": ok &= p >= PURITY
        res["control"][lang] = r
    raw = max(res["control"][l][k]["mm"] for l in res["control"] for k in ("S1", "S2")); c = max(raw, CFLOOR)
    res.update(control_pass=ok, control_mm=raw, c=c)
    md += ["", f"Control: {'pass' if ok else 'FAIL'}. Control MM share {pct(raw)}; floored c = {pct(c)} (favored <= {pct(2 * c)}, refuted >= {pct(5 * c)})."]
    md += ["", "## Negative control: the same Bibles as plain letters", "", HEAD, RULE]
    for lang in ("Latin", "Italian"):
        r = res["negative"][lang] = analyse(plain(lang))
        md += [row(lang + " letters", k, r[k]) for k in ("S1", "S2", "sukhotin")]
    passes = lambda r: r["S2"]["mm"] <= 2 * c and r["S2"]["initial"] <= 2 * c
    verdict = "control-failed"
    if ok:
        V = {L: [tuple(w) for lg, _, ws, _, _ in zl_lines(repo) if lg == L for w in ws] for L in "AB"}
        md += ["", "## Voynich (ZL3b paragraph text)", "", HEAD, RULE]
        for L in "AB":
            r = res["voynich"][L] = analyse(V[L])
            md += [row("Voynich " + L, k, r[k]) for k in ("S1", "S2", "sukhotin")]
        fav = all(passes(res["voynich"][L]) for L in "AB")
        ref = all(res["voynich"][L]["S1"]["mm"] >= 5 * c for L in "AB")
        verdict = "favored" if fav else "refuted" if ref else "undecided"
        if fav and any(passes(r) for r in res["negative"].values()): verdict = "undecided"
        lit_f = all(res["voynich"][L]["S2"]["mm"] <= 2 * raw for L in "AB"); lit_r = all(res["voynich"][L]["S1"]["mm"] >= 5 * raw for L in "AB")
        res["literal"] = {"favored": lit_f, "refuted": lit_r}
        md += ["", f"Literal rule with the unfloored control share: favored {lit_f}, refuted {lit_r}."]
        join = lambda w: tuple(re.findall(r"e+|i+|cth|ckh|cph|cfh|ch|sh|[a-z]", "".join(w)))
        extra = {f"IT2a {L}": [tuple(w) for l in ivtff_lines(repo / "voynich_20261028/data/IT2a-n.txt") if l[0] == L for w in l[2]] for L in "AB"}
        extra.update({f"ZL {L}, e and i runs joined": [join(w) for w in V[L]] for L in "AB"})
        md += ["", "## Descriptive: other transcription, joined runs", "", HEAD, RULE]
        for name, ws in extra.items():
            r = res["extra"][name] = analyse(ws)
            md += [row(name, k, r[k]) for k in ("S1", "S2")]
    if ok:
        bad = lambda r: pct(r["S2"]["mm"] + r["S2"]["initial"])
        md += ["", "## Reading", "",
               "S1 alone is under the 2% line in A and B, but plain Italian and Latin letters are too: MM by itself does not pick out marks. "
               "The pre-fixed favored test also asks that marks not start words, and the Voynich fails it. The refuted line is on S1 MM, so it is not met either.",
               "", "Exploratory, chosen after seeing the scores: share of S2 mark tokens not directly after a base (MM + initial): "
               + ", ".join([f"{l} syllables {bad(res['control'][l])}" for l in ("Latin", "Italian")] + [f"{l} letters {bad(res['negative'][l])}" for l in ("Latin", "Italian")]
                           + [f"Voynich {L} {bad(res['voynich'][L])}" for L in "AB"]) + "."]
    res["verdict"] = verdict
    md += ["", f"Verdict: {verdict}."]
    (outd / "t480.json").write_text(json.dumps(res, indent=1) + "\n"); (outd / "t480.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
