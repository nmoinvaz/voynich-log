"""T441b: is the Voynich an a priori philosophical language, words built from class codes (genus, difference, species)?

Scribe's process tested (Friedman 1959, Tiltman 1967, D'Imperio 1978): the writer looks each idea up in a classification and writes
its class symbol, then its subclass, then its species, then a grammatical ending, as Dalgarno (1661) and Wilkins (1668) did. In such
a code two words that share their first core symbols share a class, so they share subject matter: they fall on the same pages more
than words that share only their last core symbols. In a natural language, a letter cipher of one, or Timm's copying generator,
sharing one or two letters at the start of the core says no more about topic than sharing them at the end.
Core = word minus its first and last symbol on every text, since the Voynich's end glyphs adapt to the neighbors (STRUCTURE item 1).
Topic tie of two core types = Pearson r of their per-page rates (count / page tokens). Core types with >= MINC tokens; all pairs.
r_pre(k) = mean r over pairs whose cores share exactly the first k symbols (they differ at symbol k+1); r_suf(k) the same from the
end. D = sum over k = 1, 2 of [r_pre(k) - r_pre(0)] - [r_suf(k) - r_suf(0)]. Genus-first codes give D > 0, genus-last codes D < 0.
Positive control: the KJV English Bible coded through Roget's Thesaurus (1911; Roget followed Wilkins' plan): core = class letter,
section digit, head number in the section (two base-8 digits), the word's rank among the KJV words of its head (base-8 digits);
each word goes to the head where it stands nearest the head's start (its main sense);
function words are particles (class P, rank digits), words missing from Roget a names class (N, first-seen rank). Ending = the
English inflection (none, s, ed, eth, est, ing). Start = a junction symbol fixed by the previous word's ending. The mirror control
writes the same core backwards (genus last).
Negative controls: plain KJV, Latin, German, Italian (natural texts, and every letter-for-letter cipher of them, since D does not
change under relabeling); Naibbe's verbose cipher of Latin; Timm & Schinner's generated text. Descriptive: a Cave Beck-style
dictionary code (KJV types numbered in alphabetical order, base-8 digits, same ends), the code Tiltman preferred.
Sizes: A-like (11,200 tokens, 100-token pages) and B-like (23,000 tokens, 280-token pages); five stretches per Bible text.
Rule, fixed before running. Controls (phase "controls"): at each size, the lowest positive-control D must exceed the highest
negative D (D_neg), and the highest mirror-control D must lie below the lowest negative D (D_negmin); else control-failed and
the Voynich is not scored. Voynich (phase "score"; ZL and IT2a, A and B, real pages): "genus-first" if D >= (D_neg + D_pos)/2 in
all four cells; "genus-last" if D <= (D_negmin + D_mir)/2 in all four; "not a class code" if D_negmin <= D <= D_neg in all four;
otherwise undecided. D_pos = the lowest positive D, D_mir = the highest mirror D, at the cell's size.
Usage: t441b_taxonomy.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import collections, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u, norm  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

MINC, SEED = 6, 441
SIZES = {"A": (11200, 100), "B": (23000, 280)}
FRACS = (.05, .25, .45, .65, .85)
ROGET = "t441_roget/roget_pg10681.txt"
HEAD = re.compile(r"^(\d+)[a-z]?\. ([A-Z][^—]*?) — (.*)$")
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}
FUNC = set("""the and of to that in he shall unto for i his a they be is him not them it with all thou thy was which my me said but ye
their have will thee from as are when this out were upon by you there then into also so an or had her she we us what who whom these
those at on if no nor our your hath hast doth art wilt shalt did do been because before after even now any how why where here than
up yet neither either both such own o thine mine whose wherefore therefore thereof lest let may might can could would should must
am being these whither thence hither thereon whereby whatsoever whosoever every each""".split())
ENDS = (("ing", ""), ("ing", "e"), ("eth", ""), ("eth", "e"), ("est", ""), ("est", "e"), ("ed", ""), ("ed", "e"), ("ies", "y"),
        ("ied", "y"), ("es", ""), ("s", ""), ("d", ""))
CLOSE = {"": "z0", "s": "z1", "es": "z1", "ies": "z1", "ed": "z2", "d": "z2", "ied": "z2", "eth": "z3", "est": "z4", "ing": "z5"}


def b8(n, width=0):
    out = []
    while True:
        out.append(str(n % 8)); n //= 8
        if not n: break
    while len(out) < width: out.append("0")
    return out[::-1]


def roget(dl):
    cls = sec = 0; heads, cur = {}, None; best = {}; pos = 0
    for raw in (Path(dl) / ROGET).read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        m = re.match(r"^CLASS ([IVX]+)$", s)
        if m: cls, sec = ROMAN[m[1]], 0; continue
        if re.match(r"^SECTION [IVX]+\.?$", s): sec += 1; continue
        m = HEAD.match(s)
        if m and cls:
            cur = int(m[1]); heads[cur] = (cls, sec); s = m[3]; pos = 0
        if cur is None: continue
        s = re.sub(r"\[[^\]]*\]|\([^)]*\)|&c|\b(N|V|Adj|Adv|Phr|Int)\.", " ", s)
        for item in re.split(r"[,;.]", s):
            t = item.strip().lower()
            if re.fullmatch(r"[a-z]{2,}", t):
                if t not in best or (pos, cur) < best[t]: best[t] = (pos, cur)
            pos += 1
    return {t: h for t, (p, h) in best.items()}, heads


def lookup(w, wh):
    if w in wh: return w, ""
    for suf, add in ENDS:
        if w.endswith(suf) and len(w) - len(suf) >= 2 and w[:-len(suf)] + add in wh: return w[:-len(suf)] + add, suf
    return None, ""


def roget_code(ws, dl, mirror=False):
    wh, heads = roget(dl)
    sec_heads = collections.defaultdict(list)
    for h, (c, s) in sorted(heads.items()): sec_heads[(c, s)].append(h)
    in_head, rank, names, parts = collections.defaultdict(list), {}, {}, {}
    codes, prev, hits = [], "z0", 0
    for w in ws:
        if w in FUNC:
            if w not in parts: parts[w] = len(parts)
            core, close = ["P"] + b8(parts[w], 2), "z0"
        else:
            lem, suf = lookup(w, wh)
            if lem is None:
                if w not in names: names[w] = len(names)
                core, close = ["N"] + b8(names[w], 3), "z0"
            else:
                hits += 1; h = wh[lem]; c, s = heads[h]
                if lem not in rank: rank[lem] = len(in_head[h]); in_head[h].append(lem)
                core, close = ["C%d" % c, str(s % 8)] + b8(sec_heads[(c, s)].index(h), 2) + b8(rank[lem]), CLOSE[suf]
        if mirror: core = core[::-1]
        codes.append(tuple(["s" + prev[-1]] + core + [close])); prev = close
    return codes, hits / len(ws)


def beck_code(ws):
    num = {w: i for i, w in enumerate(sorted(set(ws)))}; out, prev = [], "z0"
    for w in ws:
        close = "z0"; out.append(tuple(["s" + prev[-1]] + b8(num[w], 4) + [close])); prev = close
    return out


def pages_of(ws, size): return [ws[i:i + size] for i in range(0, len(ws) - size + 1, size)]


def dstat(pages):
    tot = collections.Counter(); per = collections.defaultdict(dict)
    for p, pg in enumerate(pages):
        for w in pg:
            if len(w) >= 3: tot[w[1:-1]] += 1
    types = [c for c, n in tot.items() if n >= MINC]; keep = set(types); P = len(pages)
    for p, pg in enumerate(pages):
        cnt = collections.Counter(w[1:-1] for w in pg if len(w) >= 3 and w[1:-1] in keep)
        for c, n in cnt.items(): per[c][p] = n / len(pg)
    st = {}
    for c in types:
        v = per[c]; mu = sum(v.values()) / P; ss = sum(x * x for x in v.values()) - P * mu * mu
        st[c] = (mu, math.sqrt(ss) if ss > 0 else 0.)
    acc = {(d, k): [0., 0] for d in ("pre", "suf") for k in (0, 1, 2)}
    for i, a in enumerate(types):
        va, (ma, sa) = per[a], st[a]
        if not sa: continue
        for b in types[i + 1:]:
            vb, (mb, sb) = per[b], st[b]
            if not sb: continue
            if len(va) > len(vb): dot = sum(x * va[p] for p, x in vb.items() if p in va)
            else: dot = sum(x * vb[p] for p, x in va.items() if p in vb)
            r = (dot - P * ma * mb) / (sa * sb)
            n = min(len(a), len(b)); kp = 0
            while kp < n and a[kp] == b[kp]: kp += 1
            ks = 0
            while ks < n and a[-1 - ks] == b[-1 - ks]: ks += 1
            for d, k in (("pre", kp), ("suf", ks)):
                if k <= 2 and k < n: acc[(d, k)][0] += r; acc[(d, k)][1] += 1
    m = {key: (s / n if n else float("nan")) for key, (s, n) in acc.items()}
    D = sum((m[("pre", k)] - m[("pre", 0)]) - (m[("suf", k)] - m[("suf", 0)]) for k in (1, 2))
    return D, m, len(types), {key: n for key, (s, n) in acc.items()}


def stretches(ws, size, fracs=FRACS):
    out = []
    for f in fracs:
        a = int(f * len(ws))
        if a + size <= len(ws): out.append(ws[a:a + size])
    if not out and len(ws) >= size * .9: out.append(ws[:size])
    return out


if __name__ == "__main__":
    repo, bib, dl, outp, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    eng = bible_u(bib, "English"); syms = lambda ws: [tuple(w) for w in ws]
    rog, cover = roget_code(eng, dl); mir, _ = roget_code(eng, dl, mirror=True)
    texts = {"Roget-coded KJV (positive)": rog, "Roget-coded KJV, core backwards (mirror)": mir, "Beck-style dictionary code of the KJV": beck_code(eng),
             "KJV English": syms(eng), "Latin": syms(norm(bible_u(bib, "Latin"))), "German": syms(bible_u(bib, "German")),
             "Italian": syms(bible_u(bib, "Italian")),
             "Naibbe verbose cipher": [tuple(mx.vx.glyphs(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()],
             "Timm & Schinner generator": [tuple(mx.vx.glyphs(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]}
    role = {"Roget-coded KJV (positive)": "pos", "Roget-coded KJV, core backwards (mirror)": "mir", "Beck-style dictionary code of the KJV": "desc"}
    md = ["## T441b: do shared core prefixes carry topic, as in an a priori class code?\n",
          f"Roget lookup covers {cover:.1%} of KJV tokens (the rest are particles or names). Core types with >= {MINC} tokens.\n",
          "| Text | Size | Stretches | Core types | D (mean) | D range | r_pre(1)-r_pre(0) | r_suf(1)-r_suf(0) |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    bounds = {}
    for size, (n, psz) in SIZES.items():
        vals = collections.defaultdict(list)
        for name, ws in texts.items():
            st = stretches(ws, n)
            res = [dstat(pages_of(s, psz)) for s in st]
            if not res: continue
            Ds = [r[0] for r in res]; vals[role.get(name, "neg")] += Ds
            g1 = statistics.mean(r[1][("pre", 1)] - r[1][("pre", 0)] for r in res); s1 = statistics.mean(r[1][("suf", 1)] - r[1][("suf", 0)] for r in res)
            md.append(f"| {name} | {size} | {len(res)} | {statistics.mean(r[2] for r in res):.0f} | {statistics.mean(Ds):+.4f} | "
                      f"{min(Ds):+.4f} to {max(Ds):+.4f} | {g1:+.4f} | {s1:+.4f} |")
            print(name, size, file=sys.stderr, flush=True)
        bounds[size] = dict(neg=max(vals["neg"]), negmin=min(vals["neg"]), pos=min(vals["pos"]), mir=max(vals["mir"]))
    ok = all(b["pos"] > b["neg"] and b["mir"] < b["negmin"] for b in bounds.values())
    md.append("")
    for size, b in bounds.items():
        md.append(f"Size {size}: negatives {b['negmin']:+.4f} to {b['neg']:+.4f}; lowest positive {b['pos']:+.4f}; highest mirror {b['mir']:+.4f}.")
    md.append(f"\nControls: {'pass' if ok else 'FAIL'}.\n")
    if phase == "score" and ok:
        md += ["| Voynich | Pages | Core types | D | r_pre(1)-r_pre(0) | r_suf(1)-r_suf(0) | Cell |", "|---|---:|---:|---:|---:|---:|---|"]
        cells = []
        for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
            L = lines(repo / f"voynich_20261028/data/{f}.txt")
            for lg in "AB":
                pg = collections.OrderedDict()
                for l in L:
                    if l[0] == lg: pg.setdefault(l[1], []).extend(tuple(w) for w in l[2])
                D, m, nt, _ = dstat(list(pg.values())); b = bounds[lg]
                cell = ("genus-first" if D >= (b["neg"] + b["pos"]) / 2 else "genus-last" if D <= (b["negmin"] + b["mir"]) / 2
                        else "not a class code" if b["negmin"] <= D <= b["neg"] else "between")
                cells.append(cell)
                md.append(f"| {k} {lg} | {len(pg)} | {nt} | {D:+.4f} | {m[('pre', 1)] - m[('pre', 0)]:+.4f} | {m[('suf', 1)] - m[('suf', 0)]:+.4f} | {cell} |")
        verdict = cells[0] if len(set(cells)) == 1 and cells[0] != "between" else "undecided"
        md.append(f"\nVerdict: {verdict}.")
    elif phase == "score":
        md.append("Verdict: control-failed; the Voynich was not scored.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
