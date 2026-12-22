"""T718 shared code: hand cuts, unplanted bases, plants and the item values for items 1 and 3.
Reuses t689_hands (loader, cells, cuts) and t389_panel (item functions) unchanged.
Run args as T689: REPO BIBLES SCRIPTS DL OUTDIR ..."""
import collections, random, sys
from pathlib import Path
ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t689_hands as H  # noqa: E402
sys.argv = ARGS
P = H.P

POOLED_LOGGED = {  # T389 stage 1, ZL3b: item 1 gain, item 3 z end->first given rest
    "ZL3b": {"1": {"A": .8482965169933885, "B": .5412274389477061}, "3": {"A": 6.0441855742728405, "B": 11.786554719428628}}}
LANG = {"1": "A", "2": "B", "3": "B"}  # scoring language of each testable hand
HANDS = ("1", "2", "3")


def load(repo, reading):
    B = H.base(Path(repo).resolve(), reading)
    H.check_cells(B, reading)
    return B


def pooled(B, lang):
    return H.cut(B, lang, set(B["ids"][lang]))


def hand_cut(B, hand, lang):
    return H.cut(B, lang, H.pages_of(B, hand, lang))


# ---------- layout walkers: S is pages > paragraphs > lines > words; PP is a list of {"page", "lines"} ----------

def s_lines(S):
    return [ln for pg in S for para in pg for ln in para]


def p_lines(PP):
    return [ln for p in PP for ln in p["lines"]]


def rebuild_S(S, lines):
    it = iter(lines)
    return [[[next(it) for _ in para] for para in pg] for pg in S]


def rebuild_P(PP, lines):
    it = iter(lines)
    return [dict(p, lines=[next(it) for _ in p["lines"]]) for p in PP]


def page_ids_S(S, ids):
    return [pid for pid, pg in zip(ids, S) for para in pg for _ in para]


def shuffle_lines(lines, pages, seed):
    """Words of each page shuffled among its non-first positions; first words of lines, line lengths and layout kept."""
    r = random.Random(seed)
    slots = collections.defaultdict(list)
    for i, (ln, pg) in enumerate(zip(lines, pages)):
        for k in range(1, len(ln)):
            slots[pg].append((i, k))
    out = [list(ln) for ln in lines]
    for pos in slots.values():
        v = [lines[i][k] for i, k in pos]
        r.shuffle(v)
        for (i, k), w in zip(pos, v):
            out[i][k] = w
    return out


def page_of_P(PP):
    return [p["page"] for p in PP for _ in p["lines"]]


def base_S(S, ids, seed):
    return rebuild_S(S, shuffle_lines(s_lines(S), page_ids_S(S, ids), seed))


def base_P(PP, seed):
    return rebuild_P(PP, shuffle_lines(p_lines(PP), page_of_P(PP), seed))


# ---------- tables from a pooled text (real order) ----------

def core(w):
    return w[1:-1] if len(w) >= 3 else None


def core_table(S):
    """core of word i given the core of word i-1 (None when that word has under three glyphs), in-line pairs, word i of 3+ glyphs."""
    t = collections.defaultdict(collections.Counter)
    marg = collections.Counter()
    for ln in s_lines(S):
        for a, b in zip(ln, ln[1:]):
            if len(b) >= 3:
                t[core(a)][core(b)] += 1
                marg[core(b)] += 1
    return t, marg


def first_table(PP):
    """first glyph of word i (2+ glyphs) given the last glyph of word i-1, in-line pairs."""
    t = collections.defaultdict(collections.Counter)
    marg = collections.Counter()
    for ln in p_lines(PP):
        for a, b in zip(ln, ln[1:]):
            if len(b) >= 2:
                t[a[-1]][b[0]] += 1
                marg[b[0]] += 1
    return t, marg


MIN_CTX = 2


def draw(counter, r):
    ks = sorted(counter, key=lambda k: (k is None, k))
    return r.choices(ks, [counter[k] for k in ks])[0]


def plant_S(S, tab, q, seed):
    """Item 1: each word of 3+ glyphs, with chance q, takes a core drawn from the table given the core of the word before it as written."""
    if q <= 0:
        return S
    t, marg = tab
    r = random.Random(seed)
    out = []
    for ln in s_lines(S):
        ln = list(ln)
        for k in range(1, len(ln)):
            if len(ln[k]) >= 3 and r.random() < q:
                prev = core(ln[k - 1])
                c = t.get(prev)
                src = c if c is not None and sum(c.values()) >= MIN_CTX else marg
                ln[k] = ln[k][:1] + draw(src, r) + ln[k][-1:]
        out.append(ln)
    return rebuild_S(S, out)


def plant_P(PP, tab, q, seed):
    """Item 3: each word of 2+ glyphs after the first in its line, with chance q, takes a first glyph drawn from the table given the last glyph before it."""
    if q <= 0:
        return PP
    t, marg = tab
    r = random.Random(seed)
    out = []
    for ln in p_lines(PP):
        ln = list(ln)
        for k in range(1, len(ln)):
            if len(ln[k]) >= 2 and r.random() < q:
                c = t.get(ln[k - 1][-1])
                src = c if c is not None and sum(c.values()) >= MIN_CTX else marg
                ln[k] = (draw(src, r),) + ln[k][1:]
        out.append(ln)
    return rebuild_P(PP, out)


# ---------- item values ----------

def value1(S):
    """T219 gain, both off minus first off, through t219_core.ratios unchanged (T389's call: seed 2, 4,000 pairs, 10 draws)."""
    b, r = P.ratios(S)
    return dict(gain=r["both off"] - r["first off"], base=b, first=r["first off"], both=r["both off"])


def value3(PP):
    s = P.LR.sep(PP, 3)
    return dict(f=s["end -> F given rest"], rf=s["end -> rest given F"])
