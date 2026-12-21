"""T448: abbreviated Latin. Was the plaintext written in a scribe's shorthand before each sign got a new shape?
Scribe's process tested: a 15th-century scribe writes Latin with the standard abbreviations (Cappelli): sign words (et, est, quod,
con-, per-, pro-, prae-), ending signs (-us, -ur, -rum, -que), final m as a stroke on the vowel; at heavy density also nasals before
a consonant as a stroke and long words contracted to their first symbol, inner consonants and last two symbols. A letter with a
stroke is one sign. He then gives every sign its own shape, which leaves every measure here unchanged, so the signs are scored as is.
Texts: the Latin Bible and Pliny's Natural History (u/v and i/j merged), plain, light and heavy; Timm's generator; Naibbe. Each is
poured into the Voynich A and B paragraph layout (scorecard.wrap_into).
Measures: the 9 core scorecard traits; end lock MF (T402, mean over 200 windows of 150 words); word-length CV in signs; last-sign
share R_last = (I(last sign; rest of word) - mean shuffled null) / H(last sign), words of 2+ signs whose rest occurs >= 20 times.
A trait matches when within the scorecard band of the Voynich value (floors: MF .03, CV .03, R_last .03).
Rule, fixed before running. Controls: heavy and light Bible MF each rise >= .03 over plain Bible, and Pliny's heavy-minus-plain
change has the same sign as the Bible's on MF and CV; else control-failed. Per layout and text, moved = traits plain misses and
heavy matches, broken = traits plain matches and heavy misses. Favored if moved - broken >= 3 for both texts in both layouts and
heavy misses fewer traits than Timm in both layouts. Refuted if moved - broken <= 0 for both texts in both layouts. Else undecided.
Light is descriptive.
Usage: t448_abbreviated_latin.py REPO BIBLES WORK DL OUT.md"""
import collections, json, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
from t402_end_lock import windows  # noqa: E402

SEED = 448
VOW = set("aeiou")
WHOLE = {"et": ["ET"], "est": ["EST"], "quod": ["QUOD"], "qui": ["QI"], "quae": ["QE"], "cum": ["CON"], "per": ["PER"],
         "pro": ["PRO"], "non": ["n~"], "sed": ["s~"], "enim": ["e", "n~"], "autem": ["a", "u~"], "esse": ["e", "e~"],
         "quia": ["q~", "a"], "ergo": ["g~"], "igitur": ["i", "g~"], "secundum": ["s~", "m"], "omnia": ["o", "i", "a~"],
         "deus": ["d", "s~"], "dei": ["d", "i~"], "dominus": ["d", "n", "s~"], "domini": ["d", "n", "i~"],
         "sanctus": ["s", "c", "s~"], "spiritus": ["s", "p", "s~"], "nihil": ["n~", "l"]}
PREFIX = [("prae", "PRAE"), ("con", "CON"), ("com", "CON"), ("per", "PER"), ("pro", "PRO")]
SUFFIX = [("rum", "RUM"), ("que", "QUE"), ("us", "US"), ("ur", "UR")]


def norm(w):
    return re.sub(r"[^a-z]", "", w.lower().replace("j", "i").replace("v", "u"))


def fuse(s):
    out = []
    for x in s:
        if x == "~" and out and not out[-1].endswith("~"): out[-1] += "~"
        elif x != "~": out.append(x)
    return out


def abbreviate(w, heavy):
    if w in WHOLE: return tuple(WHOLE[w])
    head, tail = [], []
    for p, sgn in PREFIX:
        if w.startswith(p) and len(w) - len(p) >= 3: head, w = [sgn], w[len(p):]; break
    for s, sgn in SUFFIX:
        if w.endswith(s) and len(w) - len(s) >= 2: tail, w = [sgn], w[:-len(s)]; break
    body = list(w)
    if not tail and len(body) >= 3 and body[-1] == "m" and body[-2] in VOW: body[-1] = "~"
    if heavy:
        b = []
        for i, x in enumerate(body):
            if x in "mn" and 0 < i < len(body) - 1 and body[i - 1] in VOW and body[i + 1] not in VOW: b.append("~")
            else: b.append(x)
        body = b
    s = fuse(head + body + tail)
    if heavy and len(s) > 6:
        s = fuse([s[0]] + [x for x in s[1:-2] if x[0] not in VOW or len(x) > 2] + ["~"] + s[-2:])
    return tuple(s)


def pliny(dl):
    s = open(next((dl / "pliny").glob("*.xml")), encoding="utf-8").read()
    t = re.sub(r"<note.*?</note>", " ", s[s.find("<body"):], flags=re.S)
    return [w for w in map(norm, re.findall(r"[A-Za-z]+", re.sub(r"<[^>]+>", " ", t))) if w]


def wlen_cv(ws):
    n = [len(w) for w in ws]; return statistics.pstdev(n) / statistics.mean(n)


def r_last(ws, rnd, reps=20):
    ws = [w for w in ws if len(w) >= 2]; c = collections.Counter(w[:-1] for w in ws)
    ws = [w for w in ws if c[w[:-1]] >= 20]
    if len(ws) < 200: return float("nan")
    X, Y = [w[:-1] for w in ws], [w[-1] for w in ws]
    def mi(a, b):
        n = len(a); ca, cb, cab = collections.Counter(a), collections.Counter(b), collections.Counter(zip(a, b))
        return sum(k / n * math.log2(k * n / (ca[x] * cb[y])) for (x, y), k in cab.items())
    cy = collections.Counter(Y); h = -sum(v / len(Y) * math.log2(v / len(Y)) for v in cy.values())
    null = statistics.mean(mi(X, rnd.sample(Y, len(Y))) for _ in range(reps))
    return (mi(X, Y) - null) / h


EXTRA = ["MF", "CV", "Rlast"]
SC.FLOOR.update(MF=.03, CV=.03, Rlast=.03)
SC.LABEL.update(MF="End lock MF", CV="Word-length CV (signs)", Rlast="Last-sign share R_last")
KEYS = SC.CORE + EXTRA


def measures(T, seed):
    r = SC.traits(T, seed=seed, layout=False); ws = SC.words(T); rnd = random.Random(seed)
    r.update(MF=windows(ws, rnd), CV=wlen_cv(ws), Rlast=r_last(ws, rnd)); return r


def fmt(k, v):
    return f"{v:.3f}" if k in EXTRA else SC.fmt(k, v)


def misses(r, t): return [k for k in KEYS if not SC.match(k, r[k], t[k])]


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5])
    bib = [w for w in map(norm, vx.bible("Latin")) if w]; pl = pliny(dl)
    src = {"Bible": bib, "Pliny": pl}
    S = {}
    for name, ws in src.items():
        S[f"{name} plain"] = [tuple(w) for w in ws]
        S[f"{name} light"] = [abbreviate(w, False) for w in ws]
        S[f"{name} heavy"] = [abbreviate(w, True) for w in ws]
    S["Timm"] = [tuple(vx.glyphs(w)) for w in vx.timm()]
    S["Naibbe"] = [tuple(vx.glyphs(w)) for l in open(repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt") for w in l.split()]
    V = {L: SC.structure(L) for L in "AB"}
    res = {}
    for L in "AB":
        sk = SC.skeleton(V[L]); vm = SC.mean_len(SC.words(V[L])); res[L] = {"Voynich": measures(V[L], SEED)}
        for name, s in S.items():
            off = 30000 if L == "B" and len(s) > 200000 else 0  # as scorecard: B takes later Latin, the short controls whole
            res[L][name] = measures(SC.wrap_into(s[off:], sk, SC.mean_len(s[:20000]) / vm), SEED)
        print(L, "done", file=sys.stderr, flush=True)
    lines = ["## T448: abbreviated Latin against the Voynich", "", "Signs per word, sample: " + "; ".join(
        f"{w} -> {' '.join(abbreviate(w, True))}" for w in ["dominus", "omnibus", "terrarum", "principium", "loquebatur",
                                                            "herbarum", "contra", "quoque", "radicem", "medicamentum"]), ""]
    ok = True; ctl = []
    for L in "AB":
        p, l, h = (res[L][f"Bible {x}"]["MF"] for x in ("plain", "light", "heavy"))
        good = l - p >= .03 and h - p >= .03; ok &= good; ctl.append(f"{L}: Bible MF plain {p:.3f}, light {l:.3f}, heavy {h:.3f} ({'pass' if good else 'FAIL'})")
        for k in ("MF", "CV"):
            db = res[L]["Bible heavy"][k] - res[L]["Bible plain"][k]; dp = res[L]["Pliny heavy"][k] - res[L]["Pliny plain"][k]
            same = (db > 0) == (dp > 0); ok &= same; ctl.append(f"{L}: {k} change heavy-plain Bible {db:+.3f}, Pliny {dp:+.3f} ({'same sign' if same else 'FAIL'})")
    lines += ["### Controls", ""] + [f"- {c}" for c in ctl] + ["", f"Controls pass: {ok}", ""]
    score = {}
    for L in "AB":
        t = res[L]["Voynich"]; cols = list(res[L])
        lines += [f"### Layout {L} (✓ = within the band around Voynich {L})", "", "| Trait | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
        for k in KEYS:
            lines.append(f"| {SC.LABEL[k]} | " + " | ".join(fmt(k, res[L][c][k]) + ("" if c == "Voynich" else (" ✓" if SC.match(k, res[L][c][k], t[k]) else " ✗")) for c in cols) + " |")
        lines.append("| Traits missed (of 12) | " + " | ".join("-" if c == "Voynich" else str(len(misses(res[L][c], t))) for c in cols) + " |")
        for name in src:
            mp, mh = set(misses(res[L][f"{name} plain"], t)), set(misses(res[L][f"{name} heavy"], t))
            score[(L, name)] = (sorted(mp - mh), sorted(mh - mp))
            lines.append(f"\n- {name}, heavy vs plain: moved {score[(L, name)][0] or 'none'}; broken {score[(L, name)][1] or 'none'}")
        lines.append("")
    net = {k: len(m) - len(b) for k, (m, b) in score.items()}
    beats_timm = all(len(misses(res[L][f"{n} heavy"], res[L]["Voynich"])) < len(misses(res[L]["Timm"], res[L]["Voynich"])) for L in "AB" for n in src)
    if not ok: verdict = "control-failed"
    elif all(v >= 3 for v in net.values()) and beats_timm: verdict = "favored"
    elif all(v <= 0 for v in net.values()): verdict = "refuted"
    else: verdict = "undecided"
    lines += ["### Verdict", "", "| Layout | Text | Moved - broken |", "|---|---|---:|"] + [f"| {L} | {n} | {v:+d} |" for (L, n), v in net.items()]
    lines += ["", f"Heavy misses fewer traits than Timm in both layouts: {beats_timm}", "", f"Verdict: {verdict}"]
    out.write_text("\n".join(lines) + "\n"); print("\n".join(lines))
    json.dump({L: {c: {k: (list(v) if isinstance(v, tuple) else v) for k, v in r.items()} for c, r in res[L].items()} for L in "AB"},
              open(out.with_suffix(".json"), "w"), indent=1)
