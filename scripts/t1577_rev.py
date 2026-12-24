"""T1577 phase 2: own re-implementation of the reviewed task's conventions (written after the phase-1 counts
were saved). Standard library only. Args: DL OUT SEED [SEED ...]
Sections: 'base' (Voynich, Bible, Pliny, Timm in layouts A and B) and per-seed mixes."""
import sys, os, re, json, math, random, html, unicodedata, itertools
from collections import Counter
from pathlib import Path

DL = Path(sys.argv[1]); OUT = Path(sys.argv[2]); SEEDS = [int(s) for s in sys.argv[3:]]
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
BRACE = '' if OUT.name.endswith('delete') else r'\1'   # '{..}' letters: kept (committed loader) or deleted (loader before T796)
CAP, OFFSET, FGRID = 60000, 30000, [0.0, .25, .5, .75, 1.0]


# ---------- Voynich structure
def zl_lines(path):
    lang, out = {}, []
    for raw in open(path, encoding='utf-8'):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", BRACE, re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        w = [TOK.findall(x) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: out.append((lang.get(m[1]), m[1], w, start, end))
    return out


def structure(L, path):
    pages, last = [], None
    for lang, pg, ws, st, _ in zl_lines(path):
        if lang != L: continue
        if pg != last: pages.append([]); last = pg
        if st or not pages[-1]: pages[-1].append([])
        pages[-1][-1].append([tuple(w) for w in ws])
    return pages


def words(T): return [w for pg in T for para in pg for ln in para for w in ln]
def page_words(T): return [[w for para in pg for ln in para for w in ln] for pg in T]
def mean_len(ws): return sum(map(len, ws)) / len(ws)


def skeleton(T):
    out = []
    for pg in T:
        sk = []
        for para in pg:
            body = para[:-1] if len(para) > 1 else para
            sk.append((sum(len(l) for l in para), sum(sum(map(len, l)) for l in body) / len(body)))
        out.append(sk)
    return out


def wrap_into(stream, skel, scale):
    T, i = [], 0
    for sk in skel:
        if i + sum(n for n, _ in sk) > len(stream): break
        pg = []
        for n, w in sk:
            lines, cur, cl = [], [], 0
            for x in stream[i:i + n]:
                if cur and cl + len(x) > w * scale: lines.append(cur); cur, cl = [], 0
                cur.append(x); cl += len(x)
            lines.append(cur); pg.append(lines); i += n
        T.append(pg)
    return T


# ---------- measures
def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def pair_excess(pairs, reps=5):
    ends = [a for a, _ in pairs]; base = 0
    for s in range(reps):
        st = [b for _, b in pairs]; random.Random(s).shuffle(st); base += mi(list(zip(ends, st)))
    return mi(pairs) - base / reps


def H(xs):
    c = Counter(xs); n = len(xs); return -sum(v / n * math.log2(v / n) for v in c.values())


def edge(T):
    P = page_words(T)
    def pairs(ps): return [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]
    def shuf(s):
        rnd = random.Random(s); return [rnd.sample(p, len(p)) for p in P]
    return mi(pairs(P)) - sum(mi(pairs(shuf(s))) for s in range(5)) / 5


def within(T): return mi([(x, y) for w in words(T) for x, y in zip(w, w[1:])])


def burn_reset(T, rnd):
    wi = [(a[-1], b[0]) for pg in T for para in pg for ln in para for a, b in zip(ln, ln[1:])]
    ac = [(x[-1][-1], y[0][0]) for pg in T for para in pg for x, y in zip(para, para[1:]) if x and y]
    n = min(len(wi), len(ac))
    for _ in range(20): rnd.sample(ac, n)
    for _ in range(20): rnd.sample(wi, n)


def word_mi(T, rnd, n=4000):
    wi = [(a, b) for pg in T for para in pg for ln in para for a, b in zip(ln, ln[1:])]; n = min(n, len(wi))
    return sum(pair_excess(rnd.sample(wi, n)) for _ in range(10)) / 10


def halves(T):
    pr = [(w[:len(w) // 2], w[len(w) // 2:]) for w in words(T) if len(w) >= 4]
    return pair_excess(pr) / min(H([a for a, _ in pr]), H([b for _, b in pr]))


def r_last(ws, rnd, reps=20):
    ws = [w for w in ws if len(w) >= 2]; c = Counter(w[:-1] for w in ws)
    ws = [w for w in ws if c[w[:-1]] >= 20]
    if len(ws) < 200: return float('nan')
    X, Y = [w[:-1] for w in ws], [w[-1] for w in ws]
    null = sum(mi(list(zip(X, rnd.sample(Y, len(Y))))) for _ in range(reps)) / reps
    return (mi(list(zip(X, Y))) - null) / H(Y)


def measures(T, seed=448):
    ws = words(T); rnd = random.Random(seed)
    e = edge(T)
    burn_reset(T, rnd)
    r = {'edge': e, 'R': e / within(T), 'wordmi': word_mi(T, rnd), 'halves': halves(T),
         'types': len(set(ws[:10000])) * 10000 / min(10000, len(ws)), 'n': len(ws)}
    r['Rlast'] = r_last(ws, random.Random(seed))   # fresh generator: reviewed code shares one with the end-lock windows
    return r


# ---------- texts
def norm(w): return re.sub(r"[^a-z]", "", w.lower().replace("j", "i").replace("v", "u"))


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


def verses(name):
    raw = (DL / 'bible' / f'{name}.xml').read_text(encoding='utf-8')
    f = re.findall(r"<seg\s+id=[\"']([^\"']+)[\"'][^>]*>(.*?)</seg>", raw, flags=re.S)
    return {a: b for a, b in f}, [a for a, _ in f]


# Function lists: reproduced from the reviewed script (read after phase 1).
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


def load_latin():
    lat, order = verses("Latin")
    toks, spans = [], []
    for vid in order:
        ws = split_words(lat[vid])
        if not ws: continue
        a = len(toks); toks += [norm(w) for w in ws if norm(w)]
        spans.append((vid, a, len(toks)))
        if len(toks) >= CAP: break
    content = {}
    for v in VFUNC:
        vv = verses(v)[0]; c = {}
        for vid, _, _ in spans:
            ws = [norm(strip_marks(w)) for w in split_words(vv.get(vid, ""))]
            c[vid] = [w for w in ws if w and w not in VFUNC[v]]
        content[v] = c
    return toks, spans, content


def mix(toks, spans, content, vern, f, seed):
    r = random.Random(seed); u = [r.random() for _ in toks]
    out = list(toks); rep = [0] * len(toks); empty = 0
    for vid, a, b in spans:
        c = content[vern][vid] if vern else []
        idx = [i for i in range(a, b) if toks[i] not in LATIN_FUNC]
        if not c:
            empty += bool(idx); continue
        for j, i in enumerate(idx):
            if u[i] < f:
                out[i] = c[min(len(c) - 1, int((j + .5) * len(c) / len(idx)))]; rep[i] = 1
    return out, rep, empty


def pliny():
    p = next((DL / 'pliny').glob('*.xml'))
    s = open(p, encoding='utf-8').read()
    t = re.sub(r"<note.*?</note>", " ", s[s.find("<body"):], flags=re.S)
    return [w for w in map(norm, re.findall(r"[A-Za-z]+", re.sub(r"<[^>]+>", " ", t))) if w]


def timm():
    return [tuple(TOK.findall("".join(TOK.findall(w)))) for l in open(DL / 'timm' / 'timm_generated_text.txt', encoding='utf-8')
            if not l.startswith('#') for w in l.split()]


def bigrams(T):
    c = Counter()
    for w in words(T):
        g = ("^",) + tuple(w) + ("$",); c.update(zip(g, g[1:]))
    n = sum(c.values()); return {" ".join(k): v / n for k, v in c.items()}


def jsd(p, q):
    keys = sorted(set(p) | set(q)); m = {k: (p.get(k, 0) + q.get(k, 0)) / 2 for k in keys}
    def kl(a): return sum(a[k] * math.log2(a[k] / m[k]) for k in keys if k in a and a[k] > 0)
    return (kl(p) + kl(q)) / 2


ZL = DL / 'ivtff' / 'ZL3b-n.txt'
V = {L: structure(L, ZL) for L in 'AB'}
SK = {L: skeleton(V[L]) for L in 'AB'}; VM = {L: mean_len(words(V[L])) for L in 'AB'}


def pour(stream, L, off):
    s = [tuple(w) for w in stream]
    return wrap_into(s[off:], SK[L], mean_len(s[:20000]) / VM[L])


def both(stream, name, off_b, keep_bg=True):
    res = {}
    for L in 'AB':
        off = off_b if L == 'B' else 0
        T = pour(stream, L, off); res[L] = measures(T); res[L]['bg'] = bigrams(T)
    return res


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    toks, spans, content = load_latin()
    out = {}
    if SEEDS[0] == 0:   # base job
        out['Voynich'] = {L: measures(V[L]) for L in 'AB'}
        out['Voynich_bg'] = {L: bigrams(V[L]) for L in 'AB'}
        pl = pliny(); tm = timm()
        out['t448'] = {'Bible': both(toks, 'Bible', 0), 'Pliny': both(pl, 'Pliny', 0), 'Timm': both(tm, 'Timm', 0)}
        out['t452'] = {'Bible': both(toks, 'Bible', OFFSET), 'Pliny': both(pl, 'Pliny', OFFSET), 'Timm': both(tm, 'Timm', 0)}
        con = [i for i, t in enumerate(toks) if t not in LATIN_FUNC]
        out['ctrl'] = {'tokens': len(toks), 'verses': len(spans), 'latin_func_tokens': sum(t in LATIN_FUNC for t in toks),
                       'latin_func_share': sum(t in LATIN_FUNC for t in toks) / len(toks)}
        json.dump(out, open(OUT / 'rev_base.json', 'w'), indent=1, sort_keys=True)
    else:
        for seed in SEEDS:
            o = {}
            for v in VFUNC:
                m0, r0, e0 = mix(toks, spans, content, v, 0.0, seed)
                con = [i for i, t in enumerate(toks) if t not in LATIN_FUNC]; fun = [i for i, t in enumerate(toks) if t in LATIN_FUNC]
                o[f'ctrl_{v}'] = {'f0_identical': m0 == toks and not any(r0)}
                for f in FGRID[1:]:
                    m, r, e = mix(toks, spans, content, v, f, seed)
                    o[f'ctrl_{v}_{f:g}'] = {'share': sum(r[i] for i in con) / len(con), 'func_unchanged': all(m[i] == toks[i] for i in fun),
                                           'empty_verses': e, 'n_func': len(fun)}
                    o[f'{v}_{f:g}'] = both(m, f'{v}_{f:g}', OFFSET)
            json.dump(o, open(OUT / f'rev_seed_{seed}.json', 'w'), indent=1, sort_keys=True)
    print('done', SEEDS)
