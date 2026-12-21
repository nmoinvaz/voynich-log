"""T413a2 (exploratory, designed after T413a's positive control failed and after its Voynich numbers were seen): how large an own-page
lift would named labels give in the Voynich's own vocabulary?
T413a's R failed because Latin Bible words are far more page-bound than the Voynich's (L_txt 3.2 vs 1.0-1.2), so a Latin plant says
nothing about the Voynich. Here the controls keep the Voynich's text and replace only its labels (ZL and IT2a, A+B):
  section draw  each label is a token drawn from the running text of its illustration type, own page included (no naming)
  plant 25%     as section draw, but 25% of labels are a token of their own page's text
  plant 10%     the same at 10%
Tokens are drawn among types with 2-20 tokens in the text (any type if none), as in T413a. L_lab as in T413a.
Reading: if the real L_lab sits at the section draw and below the 10% plant's lower CI, fewer than about one label in ten names a word
of its own page's text. This is exploratory and carries no verdict.
Usage: t413a2_label_power.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from anomaly_map import headers  # noqa: E402
from t409_label_closers import words  # noqa: E402
from t413a_label_own_page import MINN, build, fmt, score, summarize  # noqa: E402

SEED = 4132


def relabel(W, hdr, r, plant):
    text, _ = build(W, hdr); cnt = collections.Counter(w for ws in text.values() for w in ws)
    sec = collections.defaultdict(list)
    for p, ws in text.items():
        if len(ws) >= MINN: sec[hdr.get(p, {}).get("I")] += [w for w in ws if 2 <= cnt[w] <= 20]
    own = {p: [w for w in ws if 2 <= cnt[w] <= 20] or ws for p, ws in text.items()}
    out = []
    for pg, t, g in W:
        if t == "L" and len(g) >= 3 and len(text.get(pg, [])) >= MINN:
            src = own[pg] if r.random() < plant else sec[hdr.get(pg, {}).get("I")] or own[pg]
            out.append((pg, "L", r.choice(src)))
        else: out.append((pg, t, g))
    return out


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    hdr = headers(repo); order = {p: i for i, p in enumerate(hdr)}
    md = ["## T413a2 (exploratory): own-page lift of labels against Voynich-based plants\n",
          "Running text kept; labels replaced. L_txt and R as in T413a, for reference.\n",
          "| Text | Labels | Pages | L_lab (CI) | L_txt (CI) | R (CI) |", "|---|---:|---:|---|---|---|"]
    for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
        W = words(repo / f"voynich_20261028/data/{f}.txt")
        for name, W2 in ((f"Voynich {k} labels as written", W), (f"{k}, section draw", relabel(W, hdr, r, 0.0)),
                         (f"{k}, plant 10%", relabel(W, hdr, r, .10)), (f"{k}, plant 25%", relabel(W, hdr, r, .25))):
            text, labels = build(W2, hdr); rows, _ = score(text, labels, hdr, order, r); line = fmt(name, summarize(rows, r))[0]
            md.append(line); print(line, file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
