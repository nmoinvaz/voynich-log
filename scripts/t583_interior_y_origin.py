"""T583: which table spellings put y inside T535's words. Plan: results/t583/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t583_interior_y_origin.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as T  # noqa: E402

C, K, M, N, U, F, P, S22, SC = T.C, T.K, T.M, T.N, T.U, T.C.F, T.C.P, T.S22, T.SC
SEEDS = range(610, 615)
REC = {"units": None, "log": []}


FINALS = "ynrls"


def spelling(u, s):
    """(cut positions in characters, altered, table spelling) of the entries that write unit u as string s on the desk.
    altered: the scribe changed the last glyph to another of y n r l s (t466 Modifying), so s differs from the entry there."""
    G = N.G
    for alt in (False, True):
        cuts, orig = set(), None
        if len(u) == 1:
            for t in N.TABLES:
                e = G[f"unigram_{t}_{u}"]
                if (e == s) if not alt else (e[:-1] == s[:-1] and e[-1] != s[-1] and e[-1] in FINALS and s[-1] in FINALS):
                    cuts.add(None); orig = orig or e
        else:
            for t in N.TABLES:
                p = G[f"prefix_{t}_{u[0]}"]
                if not s.startswith(p): continue
                for t2 in N.TABLES:
                    e = p + G[f"suffix_{t2}_{u[1]}"]
                    if (e == s) if not alt else (len(e) == len(s) and e[:-1] == s[:-1] and e[-1] != s[-1] and e[-1] in FINALS and s[-1] in FINALS):
                        cuts.add(len(p)); orig = orig or e
        if cuts: return cuts, alt, orig
    return set(), False, s


class Rec(collections.deque):
    """The scribe's page memory, which also notes each finished word with the unit it spells."""
    def append(self, x):
        i = len(REC["log"]); u = REC["units"][i]; s = "".join(x)
        REC["log"].append((u, s, *spelling(u, s)))
        super().append(x)


def place(units, q, seed, f):
    REC["units"], REC["log"] = units, []
    old = P.collections
    P.collections = types.SimpleNamespace(deque=Rec)
    try: return ORIG(units, q, seed, f)
    finally: P.collections = old


def label(ws, log):
    """Per interior y: origin, entry (kind, string), whether the word is fused. Plus entry uses and tiling checks."""
    out, uses, j, ok = [], collections.Counter(), 0, True
    for w in ws:
        s, segs, pos = "".join(w), [], 0
        while pos < len(s):
            if j >= len(log): return None
            u, us, cuts, alt, orig = log[j]; j += 1
            if not s.startswith(us, pos): return None
            segs.append((pos, pos + len(us), u, orig, cuts, alt)); pos += len(us)
        for a, b, u, us, cuts, alt in segs:
            uses["#alt", "all"] += alt
            if len(u) == 2: uses["#pair", "units"] += 1; uses["#pair", "none" if not cuts else "one" if len(cuts) == 1 else "several"] += 1
            if len(u) == 1 and cuts: uses["unigram", us] += 1
            elif len(cuts) == 1: c, = cuts; uses["prefix", us[:c]] += 1; uses["suffix", us[c:]] += 1
            else: uses["unmatched", us] += 1
        for p in range(1, len(s) - 1):
            if s[p] != "y": continue
            a, b, u, us, cuts, alt = next(g for g in segs if g[0] <= p < g[1])
            known = len(cuts) == 1; cut = next(iter(cuts)) if known else None
            fused = len(segs) > 1
            if p == b - 1 and b < len(s):
                kind = "unigram" if len(u) == 1 else "suffix" if known else "unmatched"
                ent = (kind, us if len(u) == 1 or not known else us[cut:])
                out.append(("join", ent, fused, u, alt))
            elif len(u) == 2 and known and p == a + cut - 1:
                out.append(("seam", ("prefix", us[:cut]), fused, u, alt))
            elif len(u) == 1 and known:
                out.append(("other", ("unigram", us), fused, u, alt))
            elif known:
                ent = ("prefix", us[:cut]) if p - a < cut else ("suffix", us[cut:])
                out.append(("other", ent, fused, u, alt))
            else:
                out.append(("unmatched", ("unmatched", us), fused, u, alt))
    return {"labels": out, "uses": uses, "used": j, "words": len(ws)}


def stored(path):
    return [["".join(w) for w in json.loads(l)] for l in Path(path).read_text().splitlines()]


def interior_y(lines): return sum(1 for ln in lines for w in ln for c in w[1:-1] if c == "y")


def job(seed):
    (X, _), _ = T.generate(("full", "B", seed))
    dump, lay = F.dump(X), S22.layout(X)
    R = HERE.parent / "results/t535"
    same = [dump == (R / f"B_seed{seed}.lines.jsonl").read_text(), lay == (R / f"B_seed{seed}.layout.json").read_text()]
    ws = [w for pg in X for para in pg for ln in para for w in ln]
    r = label(ws, REC["log"]) if all(same) else None
    st = interior_y(stored(R / f"B_seed{seed}.lines.jsonl"))
    return seed, {"same": same, "stored_interior_y": st, "tiled": r is not None and r["used"] == len(REC["log"]) if r else False,
                  "r": r, "units": len(REC["log"])}


def lead(lines, first="y", minlen=1):
    ws = [w for ln in lines for w in ln]; ys = [w for w in ws if w[0] == first and len(w) >= minlen]
    opens = [ln[0] for ln in lines if ln]
    n = sum(1 for w in opens if w[0] == first and len(w) >= minlen)
    return {"words": len(ws), "lines": len(opens), "y_words": len(ys), "y_open": n,
            "y_share_open": n / len(ys) if ys else None, "all_open": len(opens) / len(ws)}


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    import t459_hands  # noqa: E402
    t459_hands.page_info.__defaults__ = (Path(sys.argv[1]).resolve() / "voynich_20261028/data/ZL3b-n.txt",)
    C.setup(); K.T8.edits = K.edits; ORIG = F.place; F.place = place
    md, res = ["## T583 controls", ""], {"seeds": {}}

    def say(*a):
        md.extend(a); (out / "controls.md").write_text("\n".join(md) + "\n"); print(*a, flush=True)

    with multiprocessing.get_context("fork").Pool(3) as pool:
        got = dict(pool.imap_unordered(job, SEEDS, 1))
    ok = True
    for s in SEEDS:
        g = got[s]; r = g["r"]
        c1 = all(g["same"]); c2 = g["tiled"]
        tot = len(r["labels"]) if r else None; c3 = r is not None and tot == g["stored_interior_y"]
        say(f"- B seed {s}: lines {'byte-identical' if g['same'][0] else 'DIFFER'}, layout {'byte-identical' if g['same'][1] else 'DIFFERS'}; "
            f"units tile the words exactly: {c2}; labeled interior y {tot}, stored {g['stored_interior_y']}: {'ok' if c3 else 'FAIL'}")
        ok &= c1 and c2 and c3
    say("", f"Controls: {'passed' if ok else 'FAILED, nothing scored'}.")
    res["controls_ok"] = ok
    if not ok: (out / "t583.json").write_text(json.dumps(res, indent=1) + "\n"); sys.exit("control-failed")

    ORIGINS = ("join", "seam", "other", "unmatched")
    pool_lab, pool_uses = [], collections.Counter()
    for s in SEEDS:
        r = got[s]["r"]; lab = r["labels"]
        res["seeds"][s] = {"interior_y": len(lab), "units": got[s]["units"], "words": r["words"],
                           "origin": {o: sum(1 for x in lab if x[0] == o) for o in ORIGINS},
                           "fused_word": sum(1 for x in lab if x[2]),
                           "other_kind": dict(collections.Counter(x[1][0] for x in lab if x[0] == "other"))}
        pool_lab += lab; pool_uses.update(r["uses"])
    tot = len(pool_lab)
    res["pooled"] = {"interior_y": tot, "origin": {o: sum(1 for x in pool_lab if x[0] == o) for o in ORIGINS},
                     "fused_word": sum(1 for x in pool_lab if x[2]),
                     "origin_by_fused": {f"{o}|{'fused' if f else 'single'}": sum(1 for x in pool_lab if x[0] == o and x[2] == f) for o in ORIGINS for f in (False, True)},
                     "other_kind": dict(collections.Counter(x[1][0] for x in pool_lab if x[0] == "other")),
                     "join_y_made_by_last_glyph_change": sum(1 for x in pool_lab if x[0] == "join" and x[4]),
                     "units_with_last_glyph_changed": pool_uses["#alt", "all"]}
    base = {r: {v for c, v in M.BASE.items() if c.split("_")[0] == r} for r in ("unigram", "prefix", "suffix")}
    rev = lambda x: x[1][0] in base and x[1][1] not in base[x[1][0]]
    res["pooled"]["exploratory_entry_not_in_base_table"] = {o: sum(1 for x in pool_lab if x[0] == o and rev(x)) for o in ORIGINS}
    top = collections.Counter((x[1], x[0]) for x in pool_lab); byent = collections.Counter(x[1] for x in pool_lab)
    res["top10"] = []
    for ent, n in byent.most_common(10):
        res["top10"].append({"kind": ent[0], "entry": ent[1], "interior_y": n, "share": n / tot, "uses": pool_uses[ent],
                             "origins": {o: top[(ent, o)] for o in ORIGINS if top[(ent, o)]}})
    res["top10_cum_share"] = sum(t["share"] for t in res["top10"])
    res["top25_cum_share"] = sum(n for _, n in byent.most_common(25)) / tot
    res["entries_with_interior_y"] = len(byent)

    pc = {k: pool_uses["#pair", k] for k in ("units", "none", "one", "several")}
    res["pair_units"] = pc
    res["voynich_B_interior_y"] = json.loads((HERE.parent / "results/t573/t573.json").read_text())["texts"]["Voynich B"]["y_position"]["interior"]
    R = HERE.parent / "results/t535"
    res["line_start"] = {}
    for L in "BA":
        for s in SEEDS:
            lines = stored(R / f"{L}_seed{s}.lines.jsonl")
            res["line_start"][f"T535 {L} {s}"] = {"all": lead(lines), "len2": lead(lines, minlen=2)}
    for L in "BA":
        lines = [["".join(w) for w in ln] for pg in SC.structure(L) for para in pg for ln in para]
        res["line_start"][f"Voynich {L}"] = {"all": lead(lines), "len2": lead(lines, minlen=2)}
    (out / "t583.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    pl, vy, n = res["pooled"], res["voynich_B_interior_y"], len(SEEDS)
    t = ["# T583 interior y by origin, T535 B seeds 610-614", "", f"Controls passed ({out / 'controls.md'}). Words per text 22,996; interior y = a y that is not the first or last character of a written word.", "",
         "| Seed | Interior y | Join | Seam | Other: prefix | Other: suffix | Unmatched | In fused words |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for s_, x in res["seeds"].items():
        t.append(f"| {s_} | {x['interior_y']} | {x['origin']['join']} | {x['origin']['seam']} | {x['other_kind'].get('prefix', 0)} | {x['other_kind'].get('suffix', 0)} | {x['origin']['unmatched']} | {x['fused_word']} |")
    o = pl["origin"]
    t += [f"| pooled | {pl['interior_y']} | {o['join']} | {o['seam']} | {pl['other_kind'].get('prefix', 0)} | {pl['other_kind'].get('suffix', 0)} | {o['unmatched']} | {pl['fused_word']} |", "",
          "Shares of interior y (pooled): " + ", ".join(f"{k} {v / pl['interior_y']:.1%}" for k, v in o.items()) + ".", "",
          f"Pair units: {pc['units']} written; exactly one entry split {pc['one']}, none {pc['none']}, several {pc['several']} ({(pc['none'] + pc['several']) / pc['units']:.2%} unmatched).", "",
          f"Join y written by the scribe's last-glyph change (m .25) rather than by the table entry: {pl['join_y_made_by_last_glyph_change']} of {o['join']}. Units with the last glyph changed: {pl['units_with_last_glyph_changed']} of {sum(x['units'] for x in res['seeds'].values())}.", "",
          "Exploratory: interior y in an entry that is not in the base table (made by a quire revision), by origin: " + ", ".join(f"{k} {v}" for k, v in pl["exploratory_entry_not_in_base_table"].items()) + ".", "",
          f"Interior y per text, mean of five: {pl['interior_y'] / n:.0f}; Voynich B (T573): {vy}. Ratio {pl['interior_y'] / n / vy:.1f}. Without the join origin: {(pl['interior_y'] - o['join']) / n:.0f} ({(pl['interior_y'] - o['join']) / n / vy:.1f}). Join alone: {o['join'] / n:.0f} ({o['join'] / n / vy:.1f}).", "",
          "## Ten table spellings with most interior y (pooled)", "", "| Entry | Kind | Interior y | Share | Uses | Origin |", "|---|---|---:|---:|---:|---|"]
    for e in res["top10"]: t.append(f"| {e['entry']} | {e['kind']} | {e['interior_y']} | {e['share']:.1%} | {e['uses']} | {', '.join(f'{k} {v}' for k, v in e['origins'].items())} |")
    t += ["", f"Top 10 hold {res['top10_cum_share']:.1%} of interior y, top 25 {res['top25_cum_share']:.1%}, of {res['entries_with_interior_y']} entries with any.", "",
          "## Share of y-initial words that open a line", "", "| Text | y-initial words | open a line | Share | Share, length 2+ | All words opening a line |", "|---|---:|---:|---:|---:|---:|"]
    for k, v in res["line_start"].items():
        a, b = v["all"], v["len2"]; t.append(f"| {k} | {a['y_words']} | {a['y_open']} | {a['y_share_open']:.1%} | {b['y_share_open']:.1%} | {a['all_open']:.1%} |")
    (out / "t583.md").write_text("\n".join(t) + "\n")
    print("scored", flush=True)
