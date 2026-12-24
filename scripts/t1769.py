"""T1769: more same-stem families with different starts than short words give by chance? Plan: results/t1769/plan.md.
Usage: t1769.py gate|control|score OUTDIR"""
import collections, html, json, random, re, statistics, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = Path.home() / "Source/voynich-log"
BIB, DL = MAIN / "dl/bible", MAIN / "dl"
ARGV, sys.argv = sys.argv, [sys.argv[0], str(HERE.parent), str(BIB), str(HERE.parent / "unused"), str(DL)]
sys.path.insert(0, str(HERE))
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t392_cv_language import SKIP, alphabetic, norm  # noqa: E402

SEED, NEGSEED, MINW, TOKENS, SURR, MINLANGS = 1769, 1770, 40000, 30000, 20, 60
PREFIXES = ("", "p", "t", "n", "pa", "ta")
SEEN = ("Coptic-NT", "Latin")
VOY = {"ZL3b": "ZL3b-n", "IT2a": "IT2a-n"}
SEG = r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>"""
RUN = re.compile(r"[^\W\d_]+")


def selection():
    out = []
    for p in sorted(BIB.glob("*.xml")):
        if p.stem in SKIP: continue
        ws = [x for x in (norm(w) for w in bible_u(BIB, p.stem)) if x]
        if len(ws) >= MINW and alphabetic(ws): out.append((p.stem, len(ws)))
    return out


def counted(name):
    return name not in SEEN and not name.endswith("-tok")


def bible(name):
    """All words in order, each a tuple of letters."""
    text = " ".join(html.unescape(v) for v in re.findall(SEG, (BIB / f"{name}.xml").read_text(encoding="utf-8"), flags=re.S))
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower())
                   if not (unicodedata.category(c)[0] == "M" or unicodedata.category(c) == "Cf"))
    return [w for w in (norm(x) for x in RUN.findall(text)) if w]


def voynich(key):
    return [tuple(w) for l in lines(DL / f"ivtff/{VOY[key]}.txt") for w in l[2]]


def shares(counts):
    """F and G: share of types (2+ tokens, 4+ letters) still a type with 1 or 2 letters cut from the start or end (3+ left)."""
    el = [w for w, n in counts.items() if n >= 2 and len(w) >= 4]
    f = sum(any(len(w) - k >= 3 and w[k:] in counts for k in (1, 2)) for w in el)
    g = sum(any(len(w) - k >= 3 and w[:-k] in counts for k in (1, 2)) for w in el)
    return f / len(el), g / len(el), len(el)


def surrogate(counts, letters, weights, rnd):
    out, used = {}, set()
    for w, n in counts.items():
        while True:
            s = tuple(rnd.choices(letters, cum_weights=weights, k=len(w)))
            if len(s) < 3 or s not in used: break
        used.add(s); out[s] = out.get(s, 0) + n
    return out


def letter_table(counts):
    c = collections.Counter()
    for w, n in counts.items():
        for s in w: c[s] += n
    letters, weights, total = list(c), [], 0
    for s in letters:
        total += c[s]; weights.append(total)
    return letters, weights


def measure(toks):
    toks = toks[:TOKENS]; counts = collections.Counter(toks); letters, weights = letter_table(counts)
    rnd = random.Random(SEED); f, g, el = shares(counts)
    null = [shares(surrogate(counts, letters, weights, rnd)) for _ in range(SURR)]
    fm, gm = statistics.mean(x[0] for x in null), statistics.mean(x[1] for x in null)
    return dict(F=f, G=g, F_null=fm, G_null=gm, F_sd=statistics.stdev(x[0] for x in null), E_start=f - fm, E_end=g - gm,
                tokens=len(toks), types=len(counts), eligible=el, letters=len(letters))


def plant(toks):
    rnd = random.Random(SEED)
    return [tuple(rnd.choice(PREFIXES)) + w for w in toks]


def gate(out):
    sel = selection(); rows = [(s, n, len(bible(s))) for s, n in sel]
    n = sum(counted(s) and m >= TOKENS for s, _, m in rows)
    ok = n >= MINLANGS
    md = ["## T1769 gate: counted languages and power forecast\n", f"Selected: {len(sel)}. Counted with 30,000 tokens: {n}.\n",
          "| Check | Value | Bar | Result |", "|---|---:|---:|---|",
          f"| Counted languages with 30,000 tokens | {n} | at least {MINLANGS} | {'pass' if ok else 'FAIL'} |",
          f"\nGate: {'pass' if ok else 'control-failed'}.\n", "| Voynich | Tokens | Tokens used |", "|---|---:|---:|"]
    md += [f"| {k} | {len(voynich(k))} | {min(len(voynich(k)), TOKENS)} |" for k in VOY]
    md += ["\n| Language | T402 words | Words | Counted |", "|---|---:|---:|---|"]
    md += [f"| {s} | {w} | {m} | {'yes' if counted(s) and m >= TOKENS else 'no'} |" for s, w, m in rows]
    write(out / "gate.md", md)
    write_json(out / "gate.json", dict(selected=[s for s, _, _ in rows], counted=[s for s, _, m in rows if counted(s) and m >= TOKENS]))
    return ok


def control(out):
    gatej = json.loads((out / "gate.json").read_text(encoding="utf-8"))
    res = {}
    for s in gatej["selected"]:
        res[s] = measure(bible(s)); print(s, file=sys.stderr, flush=True)
    lat = bible("Latin")[:TOKENS]
    planted = measure(plant(lat))
    counts = collections.Counter(lat); letters, weights = letter_table(counts)
    fake = surrogate(counts, letters, weights, random.Random(NEGSEED))
    negative = measure([w for w, n in fake.items() for _ in range(n)])
    names = gatej["counted"]; top = max(names, key=lambda s: res[s]["E_start"]); best = res[top]["E_start"]
    pos, neg = planted["E_start"] > best, abs(negative["E_start"]) <= .02
    md = ["## T1769 controls\n", "| Control | F | Surrogate F | E_start | Bar | Result |", "|---|---:|---:|---:|---|---|",
          f"| Positive: Latin, tokens bare or prefixed | {planted['F']:.4f} | {planted['F_null']:.4f} | {planted['E_start']:+.4f} "
          f"| above {best:+.4f} ({top}, largest of {len(names)}) | {'pass' if pos else 'FAIL'} |",
          f"| Negative: random-string Latin | {negative['F']:.4f} | {negative['F_null']:.4f} | {negative['E_start']:+.4f} "
          f"| within .02 of 0 | {'pass' if neg else 'FAIL'} |",
          f"\nCounted languages at or above the planted E_start: {sum(res[s]['E_start'] >= planted['E_start'] for s in names)}.",
          f"\nControls: {'pass' if pos and neg else 'control-failed'}."]
    write(out / "control.md", md)
    write_json(out / "control.json", dict(languages=res, planted=planted, negative=negative, passed=pos and neg))
    return pos and neg


def score(out):
    gatej = json.loads((out / "gate.json").read_text(encoding="utf-8"))
    ctl = json.loads((out / "control.json").read_text(encoding="utf-8"))
    if not ctl["passed"]: return False
    res, names = ctl["languages"], gatej["counted"]
    voy = {k: measure(voynich(k)) for k in VOY}
    best = max(res[s]["E_start"] for s in names); low = min(v["E_start"] for v in voy.values())
    high = max(v["E_start"] for v in voy.values())
    above = [s for s in names if res[s]["E_start"] > high]
    verdict = "supported" if low > best else "refuted" if len(above) >= 5 else "mixed"
    md = ["## T1769 score\n", "| Deciding value | Value | Bar | Met |", "|---|---:|---|---|"]
    md += [f"| E_start {k} | {v['E_start']:+.4f} | above {best:+.4f} for supported | {'yes' if v['E_start'] > best else 'no'} |"
           for k, v in voy.items()]
    md += [f"| Counted languages above both transcriptions | {len(above)} | at least 5 for refuted | {'yes' if len(above) >= 5 else 'no'} |",
           f"\nVerdict under the plan's rule: **{verdict}**.\n", "### Voynich and the languages not counted\n",
           "| Text | F | Surrogate F (SD) | E_start | G | Surrogate G | E_end | E_start - E_end | Tokens | Types | Eligible | Counted languages with higher E_start |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    row = lambda v: (f"| {v['F']:.4f} | {v['F_null']:.4f} ({v['F_sd']:.4f}) | {v['E_start']:+.4f} | {v['G']:.4f} | {v['G_null']:.4f} "
                     f"| {v['E_end']:+.4f} | {v['E_start'] - v['E_end']:+.4f} | {v['tokens']} | {v['types']} | {v['eligible']} ")
    md += [f"| {k} {row(v)}| {sum(res[s]['E_start'] > v['E_start'] for s in names)} |" for k, v in voy.items()]
    md += [f"| {s} {row(res[s])}| {sum(res[x]['E_start'] > res[s]['E_start'] for x in names)} |" for s in res if s not in names]
    md += ["\n### Every language, by E_start\n",
           "| Language | Counted | F | Surrogate F (SD) | E_start | G | Surrogate G | E_end | E_start - E_end | Tokens | Types | Eligible |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {s} | {'yes' if s in names else 'no'} {row(v)}|" for s, v in sorted(res.items(), key=lambda x: (-x[1]["E_start"], x[0]))]
    write(out / "score.md", md)
    write_json(out / "score.json", dict(voynich=voy, verdict=verdict, best_counted=best, above_both=above))
    return True


def write(path, md):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text("\n".join(md) + "\n", encoding="utf-8")


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(0 if {"gate": gate, "control": control, "score": score}[ARGV[1]](Path(ARGV[2])) else 3)
