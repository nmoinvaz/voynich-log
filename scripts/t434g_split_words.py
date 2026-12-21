"""T434g: does the scribe split a word across a line break?

Scribe's process. Latin and vernacular scribes often ran out of room mid-word and finished the word on the next line.
T434a found the Voynich line break ignores the next word's length, and T434b that the last word is sized to the room.
Splitting is a third way to meet the margin: write as much of the word as fits and carry the rest. If the scribe did
it, the last word of line k joined to the first word of line k+1 would form an ordinary word more often than the same
last word joined to the first words of other lines of the page.

Statistic. Pairs: consecutive P0 lines of one paragraph, both clean, no drawing gap, at least two words each (T434a's
set). V = word types seen at least twice in mid-line positions (neither first nor last of a line) anywhere in the text.
hit(a, b) = 1 if a + b is in V and at least one of a, b is not in V (a cut leaves a fragment; two whole words that
also join into a word are what word-pair coupling gives, as in Timm's stream, which failed version 1's negative
control with every hit made of two words of V). Per page, E_p = sum over pairs of [hit(last_k, first_k+1) - mean over the page's other
pairs j of hit(last_k, first_j+1)]; E = sum E_p / number of pairs (pages with at least two pairs). 95% CI from 1,000 page
bootstraps. Also reported: the observed and shuffled hit rates.

Falsifier: E <= 0. Competing mechanism: the junction across the break (line k's last glyph steering line k+1's first)
could raise hits without any split; the fragment condition removes the coupling seen in Timm, and T116/T188 found
little coupling across Voynich line breaks. Version 1's E (any join, both parts words allowed) is still printed.

Second competing mechanism: Voynich word division is unstable inside lines too (uncertain spaces, words written
with an inner space). If line breaks split words only as often as spaces do, the break is behaving like a space.
Secondary statistic: E_in, the same excess for adjacent pairs inside lines (both words neither first nor last; the
shuffle joins the same a to the page's other such b), and D = E - E_in from paired page bootstraps.

Controls (run first). Positive: the Voynich with planted splits. With probability p per pair, a word of V with at least
four glyphs, drawn from the page's mid-line tokens, is cut at a random inner glyph boundary leaving at least two glyphs on
each side; its head replaces line k's last word and its tail line k+1's first word. p = .10 must give E CI lower > 0;
p = .03 gives the calibration E_03. Negative: Naibbe and Timm words greedy-poured into the Voynich line slots (T434a's
pour): no false positive, E CI lower <= 0 (version 2 asked the CI to include 0, which a statistic with no hits at
all can miss by rounding; it did for Naibbe with 0 hits).

Decision rule (fixed before any Voynich number). Supported (some breaks split a word) if E CI lower > 0 in both ZL and
IT2a. Refuted (fewer than about 3 in 100 breaks split a word) if E CI upper < E_03 in both. Otherwise undecided.
When supported, D says whether breaks split words more often than spaces do (D CI lower > 0) or not.
Specificity: Timm's own full lines (T434t's set) scored the same way.

Usage: t434g_split_words.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

NBOOT, SEED = 1000, 4347


def vocab(lines):
    c = collections.Counter(w for ws in lines for w in ws[1:-1])
    return {w for w, n in c.items() if n >= 2}, c


def pair_list(words, pages, idx):
    return [(pages[i], words[i][-1], words[i + 1][0]) for i in idx if len(words[i]) >= 2 and len(words[i + 1]) >= 2]


def hit(a, b, V): return (a + b) in V and (a not in V or b not in V)


def any_hit(a, b, V): return (a + b) in V


def page_sums(pairs, V, h):
    by = collections.defaultdict(list)
    for p, a, b in pairs: by[p].append((a, b))
    out = {}
    for p, ps in by.items():
        if len(ps) < 2: continue
        firsts = [b for _, b in ps]; obs = shuf = 0.0
        for k, (a, b) in enumerate(ps):
            o = h(a, b, V); s = sum(h(a, firsts[j], V) for j in range(len(ps)) if j != k) / (len(ps) - 1)
            obs += o; shuf += s
        out[p] = (len(ps), obs, shuf)
    return out


def estat(pairs, V, rnd, h=hit):
    ps = page_sums(pairs, V, h); keys = sorted(ps)
    def e(ks):
        n = sum(ps[k][0] for k in ks); return sum(ps[k][1] - ps[k][2] for k in ks) / n
    bs = sorted(e([keys[rnd.randrange(len(keys))] for _ in keys]) for _ in range(NBOOT))
    n = sum(ps[k][0] for k in keys)
    return dict(n=n, pages=len(keys), E=e(keys), lo=bs[25], hi=bs[974], obs=sum(ps[k][1] for k in keys) / n,
                shuf=sum(ps[k][2] for k in keys) / n, v1=estat(pairs, V, rnd, any_hit) if h is hit else None)


def inside(L, V, rnd):
    """Break excess E and inside-line excess E_in per page, with a paired page bootstrap of D = E - E_in."""
    idx = A.eligible(L); pages = [l["page"] for l in L]; words = [l["words"] for l in L]
    br = page_sums(pair_list(words, pages, idx), V, hit)
    by = collections.defaultdict(list)
    for l in L:
        if l["clean"] and l["ltype"] == "P0" and not l["gap"]:
            ws = l["words"]; by[l["page"]] += [(ws[i], ws[i + 1]) for i in range(1, len(ws) - 2)]
    ins = {}
    for p, ps in by.items():
        if len(ps) < 2: continue
        bs = collections.Counter(b for _, b in ps); n = len(ps); obs = shuf = 0.0
        for a, b in ps:
            obs += hit(a, b, V); shuf += (sum(c * hit(a, x, V) for x, c in bs.items()) - hit(a, b, V)) / (n - 1)
        ins[p] = (n, obs, shuf)
    keys = sorted(set(br) & set(ins))
    def ev(t, ks): return sum(t[k][1] - t[k][2] for k in ks) / sum(t[k][0] for k in ks)
    out = dict(E=ev(br, keys), E_in=ev(ins, keys), n_in=sum(ins[k][0] for k in keys),
               obs_in=sum(ins[k][1] for k in keys) / sum(ins[k][0] for k in keys), shuf_in=sum(ins[k][2] for k in keys) / sum(ins[k][0] for k in keys))
    out["D"] = out["E"] - out["E_in"]; bd, bi = [], []
    for _ in range(NBOOT):
        ks = [keys[rnd.randrange(len(keys))] for _ in keys]; ei = ev(ins, ks); bd.append(ev(br, ks) - ei); bi.append(ei)
    bd.sort(); bi.sort(); out.update(lo=bd[25], hi=bd[974], lo_in=bi[25], hi_in=bi[974])
    return out


def plant(words, pages, idx, V, rate, rnd):
    w2 = [list(ws) for ws in words]
    mid = collections.defaultdict(list)
    for p, ws in zip(pages, words):
        for w in ws[1:-1]:
            if w in V and len(C.G1.findall(w)) >= 4: mid[p].append(w)
    for i in idx:
        if rnd.random() >= rate or not mid[pages[i]]: continue
        g = C.G1.findall(rnd.choice(mid[pages[i]])); cut = rnd.randint(2, len(g) - 2)
        w2[i][-1], w2[i + 1][0] = "".join(g[:cut]), "".join(g[cut:])
    return w2


def fmt(r):
    v1 = r["v1"]
    return (f"| {r['pages']} | {r['n']} | {r['obs']:.3f} | {r['shuf']:.3f} | {r['E']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) | "
            f"{v1['E']:+.3f} ({v1['lo']:+.3f} to {v1['hi']:+.3f}) |")


HDR = ["| Text | Pages | Pairs | Fragment-hit rate | Shuffled | E (95% CI) | Version 1 E, any join (95% CI) |", "|---|---:|---:|---:|---:|---|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434g: does the scribe split a word across a line break?\n",
          "Hit = last word of line k + first word of line k+1 is a word seen twice mid-line (V), and at least one of the two is not in V. Shuffled = the same last word joined to the "
          "first words of the page's other pairs. E = hit rate minus shuffled rate; 95% CIs from 1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); idx = A.eligible(L); pages = [l["page"] for l in L]; words = [l["words"] for l in L]
        V, cnt = vocab([l["words"] for l in L if l["clean"]]); rnd = random.Random(SEED)
        md += [f"### {v}\n"] + HDR; rows = {}
        for p in (.10, .03):
            w2 = plant(words, pages, idx, V, p, random.Random(SEED)); r = estat(pair_list(w2, pages, idx), V, rnd)
            rows[p] = r; md.append(f"| Voynich with splits planted at p = {p:.2f} " + fmt(r))
        for name, st in (("Naibbe", T.naibbe_words(repo)), ("Timm", T.timm_words(repo))):
            pl = A.pour(L, st, random.Random(SEED), "greedy"); Vp, _ = vocab(pl)
            r = estat(pair_list(pl, pages, idx), Vp, rnd); rows[name] = r; md.append(f"| {name} greedy-poured " + fmt(r))
        ok = rows[.10]["lo"] > 0 and all(rows[k]["lo"] <= 0 for k in ("Naibbe", "Timm"))
        res[(v, "ctrl")] = ok; res[(v, "E03")] = rows[.03]["E"]
        md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}. Calibration E_03 = {rows[.03]['E']:+.3f}.\n")
        if phase == "controls" or not ok: continue
        pr = pair_list(words, pages, idx); r = estat(pr, V, rnd); res[(v, "V")] = r
        md += HDR + [f"| Voynich {v} " + fmt(r)]
        d = inside(L, V, random.Random(SEED)); res[(v, "D")] = d
        for lay in ("A", "B"):
            ix = [i for i in idx if L[i]["lang"] == lay]; md.append(f"| Voynich {v}, {lay} " + fmt(estat(pair_list(words, pages, ix), V, rnd)))
        hits = [(a, b) for _, a, b in pr if hit(a, b, V)]
        md += ["", f"Hits ({len(hits)}), commonest: " + ", ".join(f"{a}+{b}={a + b}" for (a, b), _ in collections.Counter(hits).most_common(10)) + ".",
               f"Hit fragments seen as standalone mid-line words: last word {sum(cnt[a] > 0 for a, _ in hits) / max(1, len(hits)):.2f}, "
               f"first word {sum(cnt[b] > 0 for _, b in hits) / max(1, len(hits)):.2f}; all pairs {sum(cnt[a] > 0 for _, a, _ in pr) / len(pr):.2f} / "
               f"{sum(cnt[b] > 0 for _, _, b in pr) / len(pr):.2f}.",
               f"Inside lines ({d['n_in']} adjacent mid-line pairs): fragment-hit rate {d['obs_in']:.3f}, shuffled {d['shuf_in']:.3f}, "
               f"E_in {d['E_in']:+.3f} ({d['lo_in']:+.3f} to {d['hi_in']:+.3f}). D = E - E_in {d['D']:+.3f} ({d['lo']:+.3f} to {d['hi']:+.3f}).", ""]
    if phase != "controls":
        tl = T.timm_lines(repo); n = len(tl); tp = [i // 29 for i in range(n)]; full = [bool(l) and len(" ".join(l)) >= 53 for l in tl]
        tix = [i for i in range(n - 1) if tp[i] == tp[i + 1] and full[i] and len(tl[i]) >= 2 and len(tl[i + 1]) >= 2]
        Vt, _ = vocab(tl); r = estat(pair_list(tl, tp, tix), Vt, random.Random(SEED))
        md += ["### Specificity: Timm's own full lines\n"] + HDR + ["| Timm own lines " + fmt(r), ""]
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            Vs = [res[(v, "V")] for v in ("ZL", "IT2a")]
            if all(x["lo"] > 0 for x in Vs):
                Ds = [res[(v, "D")] for v in ("ZL", "IT2a")]
                verdict = "supported: some line breaks split a word" + (
                    ", more often than spaces do" if all(x["lo"] > 0 for x in Ds) else
                    ", no more often than spaces inside lines do" if all(x["lo"] <= 0 for x in Ds) else "; ZL and IT2a differ on spaces")
            elif all(res[(v, "V")]["hi"] < res[(v, "E03")] for v in ("ZL", "IT2a")): verdict = "refuted: fewer than about 3 in 100 breaks split a word"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434g_controls.md" if phase == "controls" else "t434g.md")).write_text("\n".join(md)); print("\n".join(md))
