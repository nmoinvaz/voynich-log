"""T382: the f116v marginal phrases as cribs, under a homophonic key that allows a few swapped glyphs.
Model: a crib's letters (spaces dropped) sit on consecutive glyph units inside one paragraph, word spaces ignored. Each glyph stands for
one letter and a letter may have several glyphs; up to E window positions may break their glyph's majority letter (variant forms,
slips, swapped neighbours). E = 0 and 2. Units are vx.glyphs (ch, sh, benched gallows are one unit); a word with an unreadable glyph
blocks windows.
Score: a fitting window's key (majority letter per glyph) decodes the rest of the text. Fit = mean letter trigram log-probability over
every unit trigram whose three glyphs are keyed (at least MINTRI). The window's paragraph and every trigram type inside the window are
left out, so the key must read text it was not fitted to. Latin and German letter models (held-out Bible text); the larger fit counts.
(Changed before any Voynich run: a first version subtracted each letter's log-frequency, which rewarded keys that turn common glyphs
into rare letters such as x and failed the Latin control.)
Null: words shuffled within each paragraph (word shapes kept, order gone), the same search, keys scored on the real text; the statistic
is the best window per text.
Rule, fixed before running: a crib passes in a transcription at some E when its real best beats every shuffled best (NSHUF 400,
p <= 1/401, under .05 / 12 tests). Supported: some crib passes in ZL and IT2a with best windows on the same page within two lines;
refuted: no crib passes in either; otherwise undecided.
Controls first: held-out Latin and German Bible letters laid on the ZL paragraph and word shapes, homophonic key onto the commonest ZL
units, a crib planted once (Latin L2, German L3a) with one glyph swapped. Pass: at E 2 the planted window is the real best and beats
all NCTL shuffled bests, and the same text with nothing planted passes at most 1 of 12 tests.
Exploratory, added after the German control failed: an optional LANGS argument (comma-separated) limits the letter models and the
control arms; with Latin alone the Latin control is rerun under the Latin model only, then the Voynich is scored. Its outcome is
exploratory; T382's verdict stays control-failed.
Usage: t382_f116v_cribs.py REPO BIBLES WORK DL OUTDIR WORKERS [control|voynich|report] [NSHUF] [LANGS]"""
import collections, json, math, random, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import vx  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t346_decode import LM, bible_letters  # noqa: E402

CRIBS = {"L0": "poxleber umen", "L1a": "michiton oladabas multos", "L1b": "anchiton oladabas multos", "L2": "six marix morix vix",
         "L3a": "so nim geismich", "L3b": "valsch vbren so nim gaf mich"}
PLANT = {"Latin": "L2", "German": "L3a"}
FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
ES, EMAX, NCTL, NSHUF, MINTRI, SEED, HELD, LANGS = (0, 2), 2, 100, 400, 200, 382, 150_000, ("Latin", "German")
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
W = {}


def letters(s): return "".join(clean(w) for w in s.split())


def paragraphs(path):
    """Paragraph text as lists of (word, locus); a word is a tuple of glyph units, None when it holds an unreadable glyph."""
    out, cur, page = [], [], None
    for raw in open(path, encoding="utf-8"):
        m = LOC.match(raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        if (start or m[1] != page) and cur: out.append(cur); cur = []
        page = m[1]; t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        cur += [(tuple(vx.glyphs(x)) if re.fullmatch(r"[a-z]+", x) else None, f"{m[1]}.{m[2]}") for x in t.split(".") if x]
        if end and cur: out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def stream(par):
    u = []
    for w, _ in par: u += list(w) if w else [None]
    return u


def search(units, crib, emax):
    """(start, cost) of every window whose glyphs fit the crib with at most emax positions off their glyph's majority letter."""
    L, out = len(crib), []
    for i in range(len(units) - L + 1):
        cnt, top, cost = {}, {}, 0
        for j in range(L):
            g = units[i + j]
            if g is None: cost = emax + 1; break
            c = cnt.setdefault(g, {}); n = c.get(crib[j], 0) + 1; c[crib[j]] = n
            if n > top.get(g, 0): top[g] = n
            else: cost += 1
            if cost > emax: break
        if cost <= emax: out.append((i, cost))
    return out


def key(units, i, crib):
    c = collections.defaultdict(collections.Counter)
    for j, ch in enumerate(crib): c[units[i + j]][ch] += 1
    return {g: v.most_common(1)[0][0] for g, v in c.items()}


def tables(pars):
    """Unit trigram counts per paragraph, in all, and in all indexed by first glyph."""
    per = []
    for p in pars:
        u = stream(p); per.append(collections.Counter(t for t in zip(u, u[1:], u[2:]) if None not in t))
    tot = sum(per, collections.Counter()); by = collections.defaultdict(list)
    for t, m in tot.items(): by[t[0]].append((t, m))
    return per, by, tot


def base(K, lm, li, by, cache):
    ck = (li, frozenset(K.items()))
    if ck not in cache:
        k = {g: lm.ix[c] for g, c in K.items() if c in lm.ix}; A = lm.A; s = n = 0
        for a in k:
            for t, m in by.get(a, ()):
                if t[1] in k and t[2] in k: s += m * (lm.lp[(k[a] * A + k[t[1]]) * A + k[t[2]]]); n += m
        cache[ck] = (k, s, n)
    return cache[ck]


def gain(K, par, types, lms, by, tot, cache):
    """Best mean trigram log-probability over the language models; the paragraph's trigrams and the window's trigram types are left out."""
    best = -math.inf
    for li, lm in enumerate(lms):
        k, s, n = base(K, lm, li, by, cache); A = lm.A
        for t in types:
            if t[0] in k and t[1] in k and t[2] in k: m = tot[t]; s -= m * lm.lp[(k[t[0]] * A + k[t[1]]) * A + k[t[2]]]; n -= m
        for t, m in par.items():
            if t not in types and t[0] in k and t[1] in k and t[2] in k: s -= m * lm.lp[(k[t[0]] * A + k[t[1]]) * A + k[t[2]]]; n -= m
        if n >= MINTRI: best = max(best, s / n)
    return best


def shuffled(pars, rnd):
    out = []
    for p in pars:
        ws = [w for w, _ in p]; rnd.shuffle(ws); out.append([(w, l) for w, (_, l) in zip(ws, p)])
    return out


def control_text(pars, plain, plant, rnd):
    """Bible letters laid on the paragraph and word shapes, enciphered with a random homophonic key; returns paragraphs and the plant."""
    freq = collections.Counter(plain); al = [c for c, _ in freq.most_common()]
    uf = collections.Counter(g for p in pars for g in stream(p) if g); units = [g for g, _ in uf.most_common(len(al) + 4)]
    rnd.shuffle(units); glyphs = {c: [units[i]] for i, c in enumerate(al)}
    for i, g in enumerate(units[len(al):]): glyphs[al[i]].append(g)
    pos, out, where = 0, [], None
    if plant:
        crib = letters(CRIBS[plant]); cand = [(pi, i) for pi, p in enumerate(pars) for u in [stream(p)]
                                               for i in range(len(u) - len(crib)) if None not in u[i:i + len(crib)]]
        where = rnd.choice(cand)
    for pi, p in enumerate(pars):
        n = sum(len(w) if w else 1 for w, _ in p); txt = list(plain[pos:pos + n]); pos += n
        if where and where[0] == pi: txt[where[1]:where[1] + len(crib)] = crib
        u = [rnd.choice(glyphs[c]) for c in txt]
        if where and where[0] == pi:
            j = where[1] + rnd.randrange(len(crib)); u[j] = rnd.choice([g for g in units if g != u[j]])
        q, words = 0, []
        for w, l in p:
            if w: words.append((tuple(u[q:q + len(w)]), l)); q += len(w)
            else: words.append((None, l)); q += 1
        out.append(words)
    return out, where


def init(args):
    global LANGS
    repo, bib, LANGS = args
    lms, plain = [], {}
    for lang in LANGS:
        tail = bible_letters(bib, lang, "tail"); plain[lang] = bible_letters(bib, lang, "head") + tail[-HELD:]
        lm = LM(tail[:-HELD]); lm.ix = {c: i for i, c in enumerate(lm.al)}
        lms.append(lm)
    zl = paragraphs(repo / FILES["ZL"]); W.update(lms=lms, texts={"ZL": zl, "IT": paragraphs(repo / FILES["IT"])}, plant={})
    for lang in LANGS:
        for tag, pl in (("+", PLANT[lang]), ("-", None)):
            W["texts"][lang + tag], W["plant"][lang + tag] = control_text(zl, plain[lang], pl, random.Random(f"{SEED}{lang}"))
    W["tab"] = {k: tables(v) for k, v in W["texts"].items()}


def job(spec):
    name, seed = spec; real = W["texts"][name]; per, by, tot = W["tab"][name]; cache = {}
    pars = real if seed is None else shuffled(real, random.Random(f"{SEED}{name}{seed}")); out = {}
    for cid, phrase in CRIBS.items():
        crib = letters(phrase); best = {e: (-math.inf, None) for e in ES}; n = {e: 0 for e in ES}
        for pi, p in enumerate(pars):
            u = stream(p)
            for i, cost in search(u, crib, EMAX):
                K = key(u, i, crib); win = u[i:i + len(crib)]; types = set(zip(win, win[1:], win[2:]))
                s = gain(K, per[pi], types, W["lms"], by, tot, cache)
                for e in ES:
                    if cost <= e:
                        n[e] += 1
                        if s > best[e][0]: best[e] = (s, (pi, i, cost))
        out[cid] = {e: dict(best=best[e][0], n=n[e], win=best[e][1] if seed is None else None) for e in ES}
    return name, seed, out


def show(name, win, cid):
    pi, i, cost = win; p = W["texts"][name][pi]; u = stream(p); crib = letters(CRIBS[cid]); K = key(u, i, crib); pos, locs, words = 0, [], []
    for w, l in p:
        k = len(w) if w else 1
        if pos + k > i and pos < i + len(crib): locs.append(l); words.append("".join(w) if w else "?")
        pos += k
    lines = sorted(set(locs), key=locs.index); line = [w for w, l in p if l in lines]
    dec = " ".join("".join(K.get(g, ".") for g in w) if w else "?" for w in line)
    return dict(locus=f"{lines[0]}-{lines[-1].split('.')[-1]}" if len(lines) > 1 else lines[0], eva=" ".join(words), cost=cost,
                key=" ".join(f"{g}={c}" for g, c in sorted(K.items())), lines=" ".join("".join(w) if w else "?" for w in line), decoded=dec)


def run(names, nshuf, args, workers):
    specs = [(nm, None) for nm in names] + [(nm, s) for nm in names for s in range(nshuf)]
    res = {nm: {"real": None, "null": []} for nm in names}
    with ProcessPoolExecutor(workers, initializer=init, initargs=(args,)) as ex:
        for k, (nm, seed, out) in enumerate(ex.map(job, specs, chunksize=1)):
            if seed is None: res[nm]["real"] = out
            else: res[nm]["null"].append(out)
            if k % 50 == 0: print(f"{k + 1}/{len(specs)}", flush=True)
    init(args)
    for nm in names:
        for cid in CRIBS:
            for e in ES:
                r = res[nm]["real"][cid][e]; nb = [o[cid][e]["best"] for o in res[nm]["null"]]
                r["p"] = (1 + sum(b >= r["best"] for b in nb)) / (len(nb) + 1); r["null_max"] = max(nb); r["null_n"] = sum(o[cid][e]["n"] for o in res[nm]["null"]) / len(nb)
                r["pass"] = r["best"] > -math.inf and all(r["best"] > b for b in nb)
                if r["win"]: r["show"] = show(nm, r["win"], cid)
    return res


def fmt(x): return "none" if x == -math.inf else f"{x:+.3f}"


def table(res, nm, nshuf):
    md = [f"\n### {nm}: {nshuf} word-shuffled copies\n", "| Crib | E | Windows | Shuffled windows (mean) | Best fit | Shuffled best max | p | Passes | Best window |",
          "|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for cid in CRIBS:
        for e in ES:
            r = res[nm]["real"][cid][e]; sh = r.get("show")
            md.append(f"| {cid} `{CRIBS[cid]}` | {e} | {r['n']} | {r['null_n']:.1f} | {fmt(r['best'])} | {fmt(r['null_max'])} | {r['p']:.4f} | "
                      f"{'yes' if r['pass'] else 'no'} | {sh['locus'] + ' `' + sh['eva'] + '` cost ' + str(sh['cost']) if sh else '-'} |")
    return md


def control_verdict(res):
    ok, rows = True, []
    for lang in LANGS:
        cid, where = PLANT[lang], W["plant"][lang + "+"]; r = res[lang + "+"]["real"][cid][EMAX]
        hit = r["win"] is not None and tuple(r["win"][:2]) == tuple(where) and r["pass"]
        fp = sum(res[lang + "-"]["real"][c][e]["pass"] for c in CRIBS for e in ES)
        rows.append(f"| {lang} | {cid} | paragraph {where[0]} unit {where[1]} | {tuple(r['win'][:2]) if r['win'] else '-'} | {fmt(r['best'])} vs {fmt(r['null_max'])} | "
                    f"{'yes' if hit else 'no'} | {fp} of {len(CRIBS) * len(ES)} | {'pass' if hit and fp <= 1 else 'FAIL'} |")
        ok &= hit and fp <= 1
    return ok, ["| Control | Planted crib | Planted at | Best window | Best fit vs shuffled max | Planted found and beats all | No-plant passes | Verdict |",
                "|---|---|---|---|---|---|---|---|"] + rows


def dump(res, path):
    path.write_text(json.dumps(res, default=lambda o: None if o == -math.inf else o, indent=1))


def load(path):
    res = json.loads(path.read_text())
    for nm in res:
        for o in [res[nm]["real"]] + res[nm]["null"]:
            for cid in o:
                for e in list(o[cid]):
                    o[cid][int(e)] = o[cid].pop(e)
                    for k in ("best", "null_max"):
                        if k in o[cid][int(e)] and o[cid][int(e)][k] is None: o[cid][int(e)][k] = -math.inf
    return res


if __name__ == "__main__":
    a = sys.argv; repo, bib, out = Path(a[1]).resolve(), Path(a[2]).resolve(), Path(a[5]); workers, mode = int(a[6]), a[7]
    nshuf = int(a[8]) if len(a) > 8 and a[8] != "-" else None; out.mkdir(parents=True, exist_ok=True)
    LANGS = tuple(a[9].split(",")) if len(a) > 9 else LANGS; args = (repo, bib, LANGS)
    if mode == "control":
        n = nshuf or NCTL; res = run([f"{lg}{t}" for lg in LANGS for t in "+-"], n, args, workers); dump(res, out / "control.json")
        ok, md = control_verdict(res); md = [f"## T382 controls ({n} shuffles)\n"] + md
        for nm in res: md += table(res, nm, n)
        (out / "control.md").write_text("\n".join(md) + "\n"); print("\n".join(md)); print("CONTROLS", "PASS" if ok else "FAIL")
    elif mode == "voynich":
        init(args); ok, _ = control_verdict(load(out / "control.json")); assert ok, "controls failed: do not score the Voynich"
        n = nshuf or NSHUF; res = run(["ZL", "IT"], n, args, workers); dump(res, out / "voynich.json")
        md = [f"## T382 Voynich ({n} shuffles)"]
        for nm in res: md += table(res, nm, n)
        (out / "voynich.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    elif mode == "report":
        init(args); ctl, res = load(out / "control.json"), load(out / "voynich.json"); ok, cmd = control_verdict(ctl)
        md = ["## T382: f116v marginal phrases as cribs (homophonic key, up to 2 swapped glyphs)\n",
              "Keys are forced by the cribs. Decoded lines are mechanical outputs, not readings.\n", "### Controls\n"] + cmd
        hits = {nm: {cid for cid in CRIBS for e in ES if res[nm]["real"][cid][e]["pass"]} for nm in res}
        same = []
        for cid in hits["ZL"] & hits["IT"]:
            lz = [res["ZL"]["real"][cid][e]["show"]["locus"] for e in ES if res["ZL"]["real"][cid][e]["pass"]]
            li = [res["IT"]["real"][cid][e]["show"]["locus"] for e in ES if res["IT"]["real"][cid][e]["pass"]]
            for x in lz:
                for y in li:
                    px, py = x.split(".")[0], y.split(".")[0]; nx, ny = int(re.split(r"[.-]", x)[1]), int(re.split(r"[.-]", y)[1])
                    if px == py and abs(nx - ny) <= 2: same.append(cid)
        verdict = "control-failed" if not ok else "supported" if same else "refuted" if not (hits["ZL"] or hits["IT"]) else "undecided"
        for nm in res: md += table(res, nm, len(res[nm]["null"]))
        md += ["\n### Best windows, decoded with the forced key\n", "| Text | Crib | E | Locus | Lines (EVA) | Key | Decoded lines |", "|---|---|---:|---|---|---|---|"]
        for nm in res:
            for cid in CRIBS:
                for e in ES:
                    sh = res[nm]["real"][cid][e].get("show")
                    if sh: md.append(f"| {nm} | {cid} | {e} | {sh['locus']} | `{sh['lines']}` | `{sh['key']}` | `{sh['decoded']}` |")
        md += [f"\n**Verdict: {verdict}.** Passing cribs ZL {sorted(hits['ZL']) or 'none'}, IT2a {sorted(hits['IT']) or 'none'}; same locus in both: {sorted(set(same)) or 'none'}."]
        (out / "t382.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
