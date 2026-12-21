"""T452: mixed Latin and vernacular. Could Currier A and B be two mixes of Latin function words with vernacular content words?
Library and job runner. Texts: the Latin Bible aligned by verse id with the Italian or German Bible. A share f of the Latin content
words (words outside the fixed Latin function-word list) is replaced by a content word of the same verse in the vernacular
(the j-th Latin content word takes the vernacular content word at the proportional position; vernacular function words are
never inserted). One uniform draw per Latin token, shared by every f and vernacular, makes the mixes nested: token is replaced if
its draw < f. Streams are poured into the Voynich A and B layouts and scored with T448's measures (12 traits).
Usage: t452_mix.py REPO BIBLES WORK DL OUTDIR JOB [SEED]
JOBS: controls | texts (all mix streams and baselines, A and B layouts; cached to OUTDIR/cache_SEED.json, resumable, one
process per job name 'texts:It', 'texts:De', 'texts:Base')."""
import html, json, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

SEED = 452
CAP = 60000                  # Latin words kept, as vx.bible (stops after the verse that reaches 60,000 words)
OFFSET = 30000               # B layout takes the stream from here, as the scorecard control streams
FGRID = [0.0, 0.25, 0.5, 0.75, 1.0]
VERN = ["Italian", "German"]

LATIN_FUNC = set("""et est sunt erat erant esse fuit fuerunt eram ero erit erunt sit sint esset essent fuerit sum es sumus estis
in ad ab a ex e de cum per pro super sub ut non ne nec neque sed autem enim ergo quod quia quoniam qui quae quem quam quo quos
quas quibus quorum quarum cuius cui quid quis quod si sicut aut uel atque ac ubi ibi tunc nunc ita sic ego me mihi te tibi tu nos
nobis uos uobis is ea id eum eam eos eas eius ei eis eorum earum hic haec hoc hunc hanc huius huic his ille illa illud illi
illum illam illos illas illius illis ipse ipsa ipsum ipsi ipsius se sibi sese suus sua suum sui suo suos suas suis meus mea
meum mei meo meos tuus tua tuum tui tuo tuos noster nostra nostrum uester uestra uestrum usque apud ante post inter contra sine
propter ob praeter secundum circa iuxta coram supra infra trans ultra adhuc iam etiam quoque tamen quidem nam itaque igitur dum
donec postquam antequam quando quomodo quasi unde ibi inde ecce ergo cuncti omnis omnes omne omnia nihil nullus nulla
""".split())
ITALIAN_FUNC = set("""e ed o ma che chi cui non di a da in con su per tra fra il lo la i gli le un uno una del dello della dei degli
delle al allo alla ai agli alle dal dallo dalla dai dagli dalle nel nello nella nei negli nelle sul sullo sulla sui sugli sulle si
se ci vi mi ti li ne io tu egli ella lui lei noi voi essi esse loro suo sua suoi sue mio mia miei mie tuo tua tuoi tue nostro
nostra nostri nostre vostro vostra vostri vostre questo questa questi queste quello quella quelli quelle quel essere era erano
sono fu furono sia siano ha hanno aveva avevano come quando dove perche poi ora allora anche pure ogni tutto tutti tutta tutte
dunque cosi piu gia ancora mentre dopo prima sopra sotto fino senza presso contro verso sono sei siamo siete
""".split())
GERMAN_FUNC = set("""und oder aber denn doch dass ob wenn als wie so da dann auch nicht kein keine keinen der die das den dem des ein eine
einen einem einer eines ich du er sie es wir ihr mich dich ihn uns euch ihm ihnen mir dir mein meine meinen meinem dein deine
sein seine seinen seinem seiner ihre ihren ihrem ihrer unser unsere euer in an auf aus bei mit nach von vor zu zum zur um
durch fur gegen ohne unter uber bis im am vom ins ist war waren sind sei seid bin bist wird werden wurde wurden hat haben hatte
hatten soll sollen wer was welche dies diese dieser dieses diesen nun nur noch schon sich ja nein hin her wo wohl sehr alle
allen aller alles
""".split())
VFUNC = {"Italian": ITALIAN_FUNC, "German": GERMAN_FUNC}


def split_words(text):
    out, cur = [], []
    for ch in unicodedata.normalize("NFC", html.unescape(text).lower()):
        if unicodedata.category(ch)[0] in "LM": cur.append(ch)
        elif cur: out.append("".join(cur)); cur = []
    if cur: out.append("".join(cur))
    return out


def strip_marks(w):
    w = w.replace("ß", "ss")
    return "".join(c for c in unicodedata.normalize("NFKD", w) if unicodedata.category(c) != "Mn")


def verses(bibles, name):
    raw = (Path(bibles) / f"{name}.xml").read_text(encoding="utf-8")
    return {m[0]: m[1] for m in re.findall(r"<seg\s+id=[\"']([^\"']+)[\"'][^>]*>(.*?)</seg>", raw, flags=re.S)}, \
        [m[0] for m in re.findall(r"<seg\s+id=[\"']([^\"']+)[\"'][^>]*>(.*?)</seg>", raw, flags=re.S)]


def load(bibles):
    """Latin stream as T448 normalizes it, with per-verse spans, and each vernacular's content words per verse."""
    lat, order = verses(bibles, "Latin")
    vern = {v: verses(bibles, v)[0] for v in VERN}
    toks, spans = [], []
    for vid in order:
        ws = split_words(lat[vid])
        if not ws: continue
        a = len(toks); toks += [T448.norm(w) for w in ws if T448.norm(w)]
        spans.append((vid, a, len(toks)))
        if len(toks) >= CAP: break
    content = {}
    for v in VERN:
        c = {}
        for vid, _, _ in spans:
            ws = [T448.norm(strip_marks(w)) for w in split_words(vern[v].get(vid, ""))]
            c[vid] = [w for w in ws if w and w not in VFUNC[v]]
        content[v] = c
    return toks, spans, content


def draws(n, seed):
    r = random.Random(seed); return [r.random() for _ in range(n)]


def mix(toks, spans, content, vern, f, seed=SEED):
    """Mixed stream and, per token, 0 = kept, 1 = replaced; also counts of verses lacking vernacular content words."""
    u = draws(len(toks), seed); out = list(toks); rep = [0] * len(toks); empty = 0
    for vid, a, b in spans:
        c = content[vern][vid] if vern else []
        idx = [i for i in range(a, b) if toks[i] not in LATIN_FUNC]
        if not c:
            empty += bool(idx); continue
        for j, i in enumerate(idx):
            if u[i] < f:
                out[i] = c[min(len(c) - 1, int((j + .5) * len(c) / len(idx)))]; rep[i] = 1
    return out, rep, empty


def bigrams(T):
    """Within-word glyph-bigram distribution, word edges as ^ and $."""
    import collections
    c = collections.Counter()
    for w in SC.words(T):
        g = ("^",) + tuple(w) + ("$",); c.update(zip(g, g[1:]))
    n = sum(c.values()); return {" ".join(k): v / n for k, v in c.items()}


def jsd(p, q):
    """Jensen-Shannon divergence in bits between two distributions given as dicts."""
    import math
    m = {k: (p.get(k, 0) + q.get(k, 0)) / 2 for k in set(p) | set(q)}
    def kl(a): return sum(v * math.log2(v / m[k]) for k, v in a.items())
    return (kl(p) + kl(q)) / 2


def layouts(V):
    return {L: (SC.skeleton(V[L]), SC.mean_len(SC.words(V[L]))) for L in "AB"}


def pour(stream, L, lay, name):
    sk, vm = lay[L]; s = [tuple(w) for w in stream]
    off = OFFSET if L == "B" and name != "Timm" else 0
    return SC.wrap_into(s[off:], sk, SC.mean_len(s[:20000]) / vm)


def stream_of(name, bib, pl, tm, seed, ctx):
    toks, spans, content = ctx
    if name == "Bible": return list(toks)
    if name == "Pliny": return list(pl)
    if name == "Timm": return list(tm)
    v, f = name.split("_"); return mix(toks, spans, content, v, float(f), seed)[0]


def all_names():
    return ["Bible", "Pliny", "Timm"] + [f"{v}_{f:g}" for v in VERN for f in FGRID if f > 0]


def text_names(job):
    if job == "Base": return ["Bible", "Pliny", "Timm"]
    return [f"{job}_{f:g}" for f in FGRID if f > 0]


def run_texts(job, seed, out, bibles, dl, repo):
    ctx = load(bibles); toks, spans, content = ctx
    pl = T448.pliny(Path(dl)); tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    V = {L: SC.structure(L) for L in "AB"}; lay = layouts(V)
    cache = out / f"cache_{seed}_{job}.json"
    res = json.loads(cache.read_text()) if cache.exists() else {}
    if "Voynich" not in res and job == "Base":
        res["Voynich"] = {L: T448.measures(V[L], T448.SEED) for L in "AB"}
        res["Voynich_bg"] = {L: bigrams(V[L]) for L in "AB"}
    for name in text_names(job):
        if name in res: continue
        s = stream_of(name, None, pl, tm, seed, ctx)
        T = {L: pour(s, L, lay, name) for L in "AB"}
        res[name] = {L: T448.measures(T[L], T448.SEED) for L in "AB"}
        res[name]["bg"] = {L: bigrams(T[L]) for L in "AB"}
        res[name]["n"] = {L: len(SC.words(T[L])) for L in "AB"}
        cache.write_text(json.dumps(res, indent=1)); print(name, "done", file=sys.stderr, flush=True)
    cache.write_text(json.dumps(res, indent=1))


def controls(out, bibles, dl):
    toks, spans, content = ctx = load(bibles)
    L = []; ok = True
    ref = [w for w in map(T448.norm, vx.bible("Latin")) if w]
    same = toks == ref
    L.append(f"- Latin stream equals T448's Bible stream (vx.bible, normalized): {same} ({len(toks)} vs {len(ref)} tokens)")
    ok &= same
    L.append(f"- verses in stream: {len(spans)}; function-word share of Latin tokens: {sum(t in LATIN_FUNC for t in toks) / len(toks):.3f}")
    for v in VERN:
        has = sum(1 for vid, a, b in spans if content[v][vid]); L.append(f"- {v}: {has}/{len(spans)} verses have vernacular content words")
        m0, r0, e0 = mix(toks, spans, content, v, 0.0)
        c0 = m0 == toks and not any(r0); ok &= c0
        L.append(f"- f=0 {v}: mixed stream identical to plain Latin: {c0}")
        m1, r1, e1 = mix(toks, spans, content, v, 1.0)
        fun = [i for i, t in enumerate(toks) if t in LATIN_FUNC]; con = [i for i, t in enumerate(toks) if t not in LATIN_FUNC]
        fk = all(m1[i] == toks[i] for i in fun); share = sum(r1[i] for i in con) / len(con)
        inv = {i for i in con if r1[i]}
        in_verse = True
        for vid, a, b in spans:
            cs = set(content[v][vid])
            for i in range(a, b):
                if r1[i] and m1[i] not in cs: in_verse = False
        foreign = sum(m1[i] != toks[i] for i in con) / len(con)
        good = fk and share >= .97 and in_verse
        ok &= good
        L.append(f"- f=1 {v}: all {len(fun)} Latin function tokens unchanged: {fk}; content tokens replaced {share:.3f} (verses with no vernacular "
                 f"content word: {e1}); every replacement is a content word of its own verse: {in_verse}; content tokens that differ from Latin {foreign:.3f}")
        for f in FGRID[1:-1]:
            m, r, e = mix(toks, spans, content, v, f); real = sum(r[i] for i in con) / len(con)
            nest = all(r1[i] >= r[i] for i in range(len(r)))
            L.append(f"- f={f:g} {v}: realized share of content tokens replaced {real:.3f}; function tokens unchanged "
                     f"{all(m[i] == toks[i] for i in fun)}")
            ok &= abs(real - f * share) < .02 and all(m[i] == toks[i] for i in fun)
        ex = [(vid, a, b) for vid, a, b in spans][:3]
        m, r, e = mix(toks, spans, content, v, .5)
        for vid, a, b in ex: L.append(f"  - {vid} Latin: {' '.join(toks[a:b])}\n  - {vid} {v} f=.5: {' '.join(m[a:b])}")
    L.append(f"\nControls pass: {ok}")
    (out / "controls.md").write_text("## T452 controls\n\n" + "\n".join(L) + "\n"); print("\n".join(L)); return ok


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True); job = sys.argv[6]
    seed = int(sys.argv[7]) if len(sys.argv) > 7 else SEED
    if job == "controls": sys.exit(0 if controls(out, sys.argv[2], sys.argv[4]) else 1)
    run_texts(job.split(":")[1], seed, out, sys.argv[2], sys.argv[4], Path(sys.argv[1]))
