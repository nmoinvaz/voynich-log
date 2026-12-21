"""T441c: is the Voynich an invented vocabulary inside a natural grammar, as Hildegard's Lingua Ignota inside Latin?

Scribe's process tested: the writer composes in a natural language but swaps its content stems for roots of his own making, keeping
the natural function words and endings (Hildegard: "O orzchis Ecclesia ... caldemia stigmatum loifolum", loifol + Latin -um;
Balaibalan in Persian grammar). Bowern & Lindemann (2021, section 1.2): such a conlang should "pattern morphosyntactically with
other natural languages, but be anomalous at the root level". Its common words (function words, natural) and its other words
(coined roots) then come from two different makers, so their letters differ more than in any natural text.
Measure (key-free; unchanged by any letter-for-letter cipher): S = Jensen-Shannon divergence (bits) between the symbol unigram
distribution of the 100 commonest word types and that of the types ranked 101-1,100, each type counted once. Second measure: MF,
T402's end lock (can invented roots in a natural grammar lock the ends as the Voynich does?).
Positive controls (real data): Latin and German Bible text with every non-function stem replaced by a Lingua Ignota root and the
natural ending kept. Roots: the words of the 1895 edition (Steinmeyer & Sievers, Glossae Hildegardis, OCR) go to the commonest
stems in order; rarer stems get coinages from an order-2 letter model of those words. Function words are a fixed closed list.
Negative controls: 16 natural Bible languages (each also stands for every letter cipher of itself). Competing mechanisms, reported:
Naibbe's verbose cipher of Latin, Timm & Schinner's generator.
Sizes: A-like 11,200 and B-like 23,000 tokens, five stretches per Bible text.
Rule, fixed before running. Controls (phase "controls"): at each size the lowest S of the 10 positive stretches must exceed the
highest S of the natural stretches (S_nat); else control-failed and the Voynich is not scored. Voynich (phase "score"; ZL, IT2a x
A, B against its size): "two strata" if S >= (S_nat + S_pos)/2 in all four cells; "one stratum" if S <= S_nat in all four;
otherwise undecided. MF: "invented roots reach the end lock" if any positive stretch has MF >= V (T402: .777); else "they do not".
Usage: t441c_invented_roots.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import collections, math, random, re, statistics, sys, unicodedata, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u, norm  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t441a_designed_scripts import windows  # noqa: E402

SEED, TOP, REST, V = 441, 100, 1000, .777
SIZES = {"A": 11200, "B": 23000}
FRACS = (.05, .25, .45, .65, .85)
EDITION = "t441_steinmeyer3/diealthochdeutsc03steiuoft_djvu.txt"
NATURAL = ["Latin", "German", "Italian", "French", "Spanish", "English", "Portuguese", "Dutch", "Czech", "Polish", "Finnish",
           "Hungarian", "Romanian", "Swedish", "Croatian", "Lithuanian"]
LAT_F = set("""et in non ad est qui quae quod cum de ut sed ego tu me te se nos uos eius eum ea eo eorum eis illi ille illa illud illum
illos illis hic haec hoc huius huic hunc is id a ab ex e per pro super sub ante post inter propter sicut autem enim ergo nam quia si
nisi ne nec neque aut uel iam tunc ita sic quoque etiam omnis omnes omnia omnibus omnem omni sum es sumus estis sunt erat erant esse
fuit erit erunt mihi tibi sibi nobis uobis meus mea meum mei meo tuus tua tuum tui tuo suus sua suum sui suo suis suam suos quis quid
ubi unde quomodo dum donec usque contra apud coram ecce amen quam quem quibus quo qua cui cuius hi hae his eam eas earum ipse ipsa ipsum
ipsi ipsius ait dixit""".split())
GER_F = set("""der die das den dem des und in zu ist ein eine einen einem einer eines nicht sie er es ich du wir ihr mit von auf
an aus bei nach über unter für vor um als wie wenn so da dass daß auch aber oder denn doch noch schon nur sein seine seiner seinen seinem
seines ihm ihn ihnen ihre ihrer ihren ihrem mein meine meinen meinem meiner dein deine deinen deinem unser unsere euch uns mich dich
sich mir dir hat haben hatte hatten war waren wird werden wurde wurden sind bin bist seid sprach alle allen aller alles was wer wo
dieser diese dieses diesen diesem jener welche welcher welches man ja nein siehe""".split())
LAT_E = sorted("ibus orum arum ebat abat erunt erat untur antur entur atur itur etur iunt ant ent unt tis mus bit us um ae am as is os es em at et it ur a e i o t s m".split(), key=len, reverse=True)
GER_E = sorted("ungen ung en er es em et st e n s t".split(), key=len, reverse=True)


def lingua_ignota(dl):
    L = (Path(dl) / EDITION).read_text(encoding="utf-8").splitlines()
    a = next(i for i, s in enumerate(L) if "GLOSSAE  HILDEGARDIS" in s); b = next(i for i, s in enumerate(L) if "GLOSSAE  HERRADINAE" in s)
    out = []
    for s in L[a + 1:b]:
        s = s.strip()
        if not s or s[0] in "*^\"'": continue
        m = re.match(r"^(\d{1,2})\s+(\S+)\s+\S", s) or re.match(r"^(?!\d)(\S+)\s.*\s(\d{1,2})$", s)
        if not m: continue
        w = m[2] if s[0].isdigit() else m[1]
        if not w[0].isupper(): continue
        w = "".join(c for c in unicodedata.normalize("NFD", w).lower() if "a" <= c <= "z")
        if len(w) >= 2 and w not in out: out.append(w)
    return out


def coiner(li):
    nxt = collections.defaultdict(collections.Counter)
    for w in li:
        t = "^^" + w + "$"
        for i in range(2, len(t)): nxt[t[i - 2:i]][t[i]] += 1
    def coin(stem):
        r = random.Random(zlib.crc32(stem.encode())); out = "^^"
        while len(out) < 14:
            c = nxt[out[-2:]]; ch = r.choices(list(c), list(c.values()))[0]
            if ch == "$":
                if len(out) >= 5: break
                continue
            out += ch
        return out[2:]
    return coin


def relexify(ws, func, ends, li):
    split = lambda w: next(((w[:-len(e)], e) for e in ends if w.endswith(e) and len(w) - len(e) >= 2), (w, ""))
    sc = collections.Counter(split(w)[0] for w in ws if w not in func)
    root = {s: li[i] for i, (s, _) in enumerate(sc.most_common(len(li)))}; coin = coiner(li)
    out = []
    for w in ws:
        if w in func: out.append(w); continue
        s, e = split(w)
        if s not in root: root[s] = coin(s)
        out.append(root[s] + e)
    return out


def jsd(p, q):
    out = 0.
    for k in set(p) | set(q):
        a, b = p.get(k, 0.), q.get(k, 0.); m = (a + b) / 2
        if a: out += a / 2 * math.log2(a / m)
        if b: out += b / 2 * math.log2(b / m)
    return out


def dist(types):
    c = collections.Counter(s for w in types for s in w); n = sum(c.values())
    return {k: v / n for k, v in c.items()}


def strata(ws):
    ranked = [w for w, _ in collections.Counter(ws).most_common(TOP + REST)]
    return jsd(dist(ranked[:TOP]), dist(ranked[TOP:]))


def stretches(ws, n): return [ws[int(f * len(ws)):int(f * len(ws)) + n] for f in FRACS if int(f * len(ws)) + n <= len(ws)] or ([ws[:n]] if len(ws) >= .9 * n else [])


if __name__ == "__main__":
    repo, bib, dl, outp, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    rnd = random.Random(SEED); li = lingua_ignota(dl)
    tup = lambda ws: [tuple(w) for w in ws]
    lat = norm(bible_u(bib, "Latin")); ger = bible_u(bib, "German")
    pos = {"Latin with Lingua Ignota roots": tup(relexify(lat, LAT_F, LAT_E, li)), "German with Lingua Ignota roots": tup(relexify(ger, GER_F, GER_E, li))}
    neg = {n: tup([x for x in (w for w in (norm(bible_u(bib, n)) if n == "Latin" else bible_u(bib, n))) if x]) for n in NATURAL}
    comp = {"Naibbe verbose cipher": [tuple(mx.vx.glyphs(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()],
            "Timm & Schinner generator": [tuple(mx.vx.glyphs(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]}
    md = ["## T441c: invented roots inside a natural grammar (Lingua Ignota model)\n",
          f"Lingua Ignota words parsed from the 1895 edition: {len(li)} (of about 1,011; OCR misses the rest). Sample: {', '.join(li[:12])}.\n",
          f"Example, Latin Genesis 1:1 relexified: {' '.join(''.join(w) for w in pos['Latin with Lingua Ignota roots'][:10])}\n",
          "S = JSD (bits) of type-level symbol unigrams, top 100 types vs ranks 101-1,100. MF = T402 end lock.\n",
          "| Text | Size | Stretches | S mean | S range | MF mean |", "|---|---|---:|---:|---:|---:|"]
    bounds = {}
    for size, n in SIZES.items():
        res = {}
        for group in (pos, neg, comp):
            for name, ws in group.items():
                st = stretches(ws, n)
                if not st: continue
                S = [strata(s) for s in st]; M = [windows(s, rnd) for s in st]; res[name] = (S, M)
                md.append(f"| {name} | {size} | {len(st)} | {statistics.mean(S):.4f} | {min(S):.4f} to {max(S):.4f} | {statistics.mean(M):.3f} |")
                print(name, size, file=sys.stderr, flush=True)
        snat = max(x for k in neg for x in res[k][0]); spos = min(x for k in pos for x in res[k][0])
        mpos = max(x for k in pos for x in res[k][1]); bounds[size] = (snat, spos, mpos)
    ok = all(spos > snat for snat, spos, _ in bounds.values())
    md.append("")
    for size, (snat, spos, mpos) in bounds.items():
        md.append(f"Size {size}: highest natural S {snat:.4f}; lowest positive S {spos:.4f}; highest positive MF {mpos:.3f} (V = {V}).")
    mf_reach = any(m >= V for _, _, m in bounds.values())
    md.append(f"\nControls: {'pass' if ok else 'FAIL'}. MF rule: invented roots {'reach' if mf_reach else 'do not reach'} the end lock.\n")
    if phase == "score" and ok:
        md += ["| Voynich | Tokens | S | Cell |", "|---|---:|---:|---|"]; cells = []
        for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
            L = lines(repo / f"voynich_20261028/data/{f}.txt")
            for lg in "AB":
                ws = [tuple(w) for l in L if l[0] == lg for w in l[2]]; S = strata(ws); snat, spos, _ = bounds[lg]
                cell = "two strata" if S >= (snat + spos) / 2 else "one stratum" if S <= snat else "between"; cells.append(cell)
                md.append(f"| {k} {lg} | {len(ws):,} | {S:.4f} | {cell} |")
        verdict = cells[0] if len(set(cells)) == 1 and cells[0] != "between" else "undecided"
        md.append(f"\nVerdict: {verdict}.")
    elif phase == "score":
        md.append("Verdict: control-failed; the Voynich was not scored.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
