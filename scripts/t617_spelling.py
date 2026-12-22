"""T617: T609's same-chapter arm under spelling variability (tables k, chart share q). Plan: results/t617/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t617_spelling.py REPO BIBLES WORK DL OUTDIR SLOTDL plan|poured|cell L K Q|score NAME..."""
import itertools, json, os, re, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t609_topical as A  # noqa: E402

A.SEEDS = SEEDS = range(1050, 1055)


def cell_name(L, k, q): return "A_default" if L == "A" else f"k{k}_q{round(q * 100)}"


def load(p): return json.loads(Path(p).read_text())
def save(p, x): Path(p).write_text(json.dumps(x, indent=1) + "\n")


def words_and_units():
    """Per eligible chapter, the cleaned words and the pieces T609 reads; both spell the same letters."""
    import t461_naibbe_state as N
    bibles = Path(sys.argv[2]).resolve()
    units = A.chapters(N, bibles)
    raw = (bibles / "Latin.xml").read_text(encoding="utf-8")
    text = {}
    for key, seg in re.findall(r"<seg id=['\"](b\.\w+\.\d+)\.\d+['\"][^>]*>(.*?)</seg>", raw, flags=re.S):
        text.setdefault(key, []).append(A.html.unescape(seg))
    words = []
    for verses in text.values():
        joined = " ".join(verses)
        if len(N.cipher.clean_line(joined)) >= A.MIN_CHAPTER:
            words.append([c for w in joined.split() if (c := N.cipher.clean_line(w))])
    assert len(words) == len(units) and all("".join(w) == "".join(u) for w, u in zip(words, units))
    return words, units


def cyclic_words(words, units, spelled, n_units):
    """(word, cipher spelling) for each word a leaf read, spelled by the units that overlap it."""
    spans, at = [], 0
    for n in range(n_units):
        u = units[n % len(units)]; spans.append((at, at + len(u), n)); at += len(u)
    out, start, i, first = [], 0, 0, 0
    while True:
        w = words[i % len(words)]; end = start + len(w)
        if end > at: return out
        while spans[first][1] <= start: first += 1
        over = list(itertools.takewhile(lambda s: s[0] < end, spans[first:]))
        if all(n in spelled for _, _, n in over): out.append((w, "".join(spelled[n] for _, _, n in over)))
        start, i = end, i + 1


def share(leaves, which=1):
    """Share of word tokens whose word (which=0) or spelling (which=1) is on the other leaf: partners, then other sheets."""
    sets = {k: {t[which] for t in v} for k, v in leaves.items()}
    hit, tot = [0, 0], [0, 0]
    for a, b in itertools.permutations(leaves, 2):
        j = int(a[0] != b[0])
        hit[j] += sum(t[which] in sets[b] for t in leaves[a]); tot[j] += len(leaves[a])
    return {"partner": hit[0] / tot[0], "random": hit[1] / tot[1]}


def plan(out):
    A.make_plan(out)


def cell(out, L, k, q):
    import t595_two_scribes as T95
    import t461_naibbe_state as N
    d = out / cell_name(L, k, q); d.mkdir(exist_ok=True)
    (d / "plan.json").write_text((out / "plan.json").read_text())
    records, feeds = {}, []
    init = A.Chapters.__init__
    A.Chapters.__init__ = lambda self, chapters: (init(self, chapters), feeds.append(self))[0]
    if L == "B":
        desk = T95.desk_b

        def desk_kq(folder):
            make, V, dump, layout = desk(folder)
            import t581_runon_less_lift as T81
            E, F = T81.R.E, T81.F
            k0, q0 = E.TABLES, F.Q["B"]
            assert (k0, q0) == (4, .7)
            word = N.Scribe.word
            current = [None]

            def spell(self, unit, last):
                s = word(self, unit, last)
                feed = current[0]
                if feed is not None and feed.last is not None:
                    leaf = feed.last[1]
                    records[current[1]].setdefault(leaf, {})[feed.at[leaf] - 1] = s
                return s

            N.Scribe.word = spell

            def run(arm, seed):
                grid = seed in SEEDS
                E.TABLES, F.Q["B"] = (k, q) if grid else (k0, q0)
                current[:] = [feeds[-1] if grid else None, seed]
                if grid: records[seed] = {}
                return make(arm, seed)

            return run, V, dump, layout

        T95.desk_b = desk_kq
    A.pair(d, L, ["chapter"])
    if L == "A": return
    words, units = words_and_units()
    shares = {}
    for seed, leaves in records.items():
        read = {leaf: cyclic_words(words[leaf[0]], units[leaf[0]], spelled, max(spelled) + 1) for leaf, spelled in leaves.items()}
        shares[seed] = {"spelling": share(read), "word": share(read, 0), "tokens": sum(map(len, read.values()))}
    save(d / "share.json", shares)
    print(cell_name(L, k, q), shares, flush=True)


def poured(out):
    import t554_sheet_revisions as V
    V.setup()
    import gates
    import t461_naibbe_state as N
    SC, T448 = V.SC, V.T448
    words, _ = words_and_units()
    P = load(out / "plan.json")
    d = out / "poured"; (d / "chapter").mkdir(parents=True, exist_ok=True)
    res = {}
    for L in "AB":
        sk = V.SK0[L]
        vm = SC.mean_len(SC.words(V.U.V[L]))
        sample = [w for c in words for w in c][:20000]
        scale = SC.mean_len(sample) / vm
        for seed in SEEDS:
            at, read, T = {}, {}, [None] * len(sk)
            for i in P[L]["order"][str(seed)]:
                leaf = tuple(P[L]["leaf"][i]); ch = words[leaf[0]]; n = sum(n for n, _ in sk[i]); s = at.get(leaf, 0)
                take = [ch[j % len(ch)] for j in range(s, s + n)]
                T[i] = SC.wrap_into([tuple(w) for w in take], [sk[i]], scale)[0]
                at[leaf] = s + n; read.setdefault(leaf, []).extend((w, w) for w in take)
            stem = d / "chapter" / f"{L}_seed{seed}"
            Path(f"{stem}.lines.jsonl").write_text(V.C.F.dump(T)); Path(f"{stem}.layout.json").write_text(V.S22.layout(T))
            lines = N.flat(T)
            res[f"{L}|{seed}"] = {"types": T448.measures(T, T448.SEED)["types"], "single": gates.singleton_share(lines),
                                  "edge": gates.edge_excess(lines), "share": share(read),
                                  "rereads": sum(n > len(words[leaf[0]]) for leaf, n in at.items())}
            save(d / "poured.json", res)
            print("poured", L, seed, res[f"{L}|{seed}"], flush=True)


def score(out, names):
    """Sheet statistics per cell. Section A is A_default's text of the same seed, or the poured A text."""
    import t554_sheet_revisions as V
    V.setup()
    path = out / "score.json"
    res = load(path) if path.exists() else {}
    if "voynich" not in res:
        x = V.sheet_stats({L: V.U.V[L] for L in "AB"})
        words = {}
        for L in "AB":
            for name, page in zip(V.PAGES[L], V.SC.page_words(V.U.V[L])):
                words.setdefault(V.key_of(name), []).extend(page)
        W = {k: words[k] for k in V.W303["keep"]}
        rows = V.analyse(W, V.W303["langs"], V.W303["pos"], V.W303["sh"],
                         V.D2({L: [W[k] for k in V.W303["keep"] if V.W303["langs"][k] == L] for L in "AB"}))
        xs = [r["x"] for r in rows if r["L"] == "B"]
        x.update(boot_B=V.boot(xs), sheets_B=len(xs))
        res["voynich"] = x
    for name in names:
        for s in SEEDS:
            a = "poured" if name == "poured" else "A_default"
            stems = {L: out / (a if L == "A" else name) / "chapter" / f"{L}_seed{s}" for L in "AB"}
            if not Path(f"{stems['B']}.lines.jsonl").exists(): continue
            x = res[f"{name}|{s}"] = V.sheet_stats({L: V.read(p) for L, p in stems.items()})
            print(name, s, f"B {x['partner_B']:+.2f} slope {x['slope_B']:+.3f} pooled {x['partner']:+.2f}", flush=True)
            save(path, res)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, stage, rest = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8:]
    out.mkdir(parents=True, exist_ok=True)
    if stage == "plan": plan(out)
    elif stage == "poured": poured(out)
    elif stage == "cell": cell(out, rest[0], int(rest[1]), float(rest[2]))
    else: score(out, rest)
