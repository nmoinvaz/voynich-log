"""T360: read T351's Arabic decode. (a) Do independent solver starts agree on the letters? T351's start and T359's three, first 60 chunks of
Voynich B (200 merges). (b) Does the 400-letter decode hold Arabic words beyond its own letters shuffled? Greedy longest-match coverage by the
2,000 commonest Arabic Bible word types of 3+ letters, against 200 shuffles; the Arabic control's decode is the positive check.
Usage: t360_arabic_read.py REPO BIBLES WORK DL OUT.md"""
import collections, itertools, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t346_decode import bible_u, clean  # noqa: E402

R = Path(__file__).resolve().parent.parent / "results"


def cover(s, words, mx):
    i = n = 0
    while i < len(s):
        hit = next((L for L in range(min(mx, len(s) - i), 2, -1) if s[i:i + L] in words), 0)
        if hit: n += hit; i += hit
        else: i += 1
    return n / len(s)


def ratio(s, words, mx, r):
    c = cover(s, words, mx); sh = []
    for _ in range(200): x = list(s); r.shuffle(x); sh.append(cover("".join(x), words, mx))
    m = sum(sh) / len(sh); return c, m, c / max(m, 1e-9)


if __name__ == "__main__":
    bib, outp = Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(360)
    ws = collections.Counter(w for w in (clean(x) for x in bible_u(bib, "Arabic")) if len(w) >= 3)
    words = {w for w, _ in ws.most_common(2000)}; mx = max(map(len, words))
    v351 = next(json.loads(l) for l in open(R / "t351/voynich.jsonl") if '"merges": 200' in l and '"lang": "Arabic"' in l and '"layout": "B"' in l)
    c351 = next(json.loads(l) for l in open(R / "t351/control.jsonl") if '"merges": 200' in l and '"lang": "Arabic"' in l)
    t359 = [m[1] for m in re.findall(r"\| Voynich B \| (\d) \| [^|]+\| `([^`]+)` \|", (R / "t359.md").read_text())]
    starts = [v351["real"]["text"][:60]] + t359
    agree = [sum(a == b for a, b in zip(x, y)) / 60 for x, y in itertools.combinations(starts, 2)]; ag = sum(agree) / len(agree)
    vc, vm, vr = ratio(v351["real"]["text"], words, mx, r); cc, cm, cr = ratio(c351["real"]["text"], words, mx, r)
    a_ok, b_ok = ag >= .8, vr >= cr / 2
    verdict = ("candidate survives the reading" if a_ok and b_ok else "refuted: the Arabic candidate is not a decode" if ag < .5 or not b_ok else "undecided")
    md = ["## T360: reading T351's Arabic candidate\n", f"(a) Letter agreement between independent solver starts, first 60 chunks of Voynich B: {len(starts)} starts, "
          f"{len(agree)} pairs, mean {ag:.2f} (pairs: {', '.join(f'{x:.2f}' for x in agree)}).\n",
          "(b) Coverage by the 2,000 commonest Arabic Bible words of 3+ letters (greedy longest match), against the same letters shuffled 200 times.\n",
          "| Decode (400 letters) | Coverage | Shuffled mean | Ratio |", "|---|---:|---:|---:|",
          f"| Arabic control (true Arabic, 88% of letters right) | {cc:.3f} | {cm:.3f} | {cr:.2f} |", f"| Voynich B, 200 merges | {vc:.3f} | {vm:.3f} | {vr:.2f} |", "",
          "- Rule, fixed before the run: the candidate survives only if starts agree on >= 0.8 of letters and the Voynich ratio is at least half the "
          "control's; refuted if agreement is under 0.5 or the ratio test fails; else undecided.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
