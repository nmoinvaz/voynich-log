"""T1491 recount of split share by sample size. Usage: t1491_count.py DL RESULTS OUT [conv]
DL = data folder (holds ivtff/), RESULTS = folder holding t581/ t590/, OUT = output folder."""
import sys, os, json, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1491_load as L
import t1491_share as S

dl, res, out = sys.argv[1:4]
convname = sys.argv[4] if len(sys.argv) > 4 else "base"
CONVS = {"base": L.BASE, "brace-delete": dict(L.BASE, brace="delete"), "tilde-split": dict(L.BASE, tilde="split")}
conv = CONVS[convname]
SIZES = [1000, 2000, 4000, 8000]
DRAWS = 20


def sample(pages, order, size):
    """pages: list of word lists; take pages in order until >= size words."""
    words, n = [], 0
    for i in order:
        words.extend(pages[i])
        n += len(pages[i])
        if n >= size:
            break
    return words


def curve(pages):
    rec = {}
    nat = list(range(len(pages)))
    allw = [w for p in pages for w in p]
    rec["whole"] = {"words": len(allw), "stats": S.stats(allw)}
    rec["order"] = {}
    for s in SIZES:
        ws = sample(pages, nat, s)
        rec["order"][s] = {"words": len(ws), "stats": S.stats(ws)}
    rng = random.Random(592)
    rec["random"] = {s: [] for s in SIZES}
    for d in range(DRAWS):
        idx = list(range(len(pages)))
        rng.shuffle(idx)
        for s in SIZES:
            ws = sample(pages, idx, s)
            rec["random"][s].append({"words": len(ws), "stats": S.stats(ws)})
    return rec


def shuffled(pages, seed):
    rng = random.Random(seed)
    out = []
    for p in pages:
        q = list(p)
        rng.shuffle(q)
        out.append(q)
    return out


def model_pages(prefix):
    lay = json.load(open(prefix + ".layout.json"))
    lines = [json.loads(l) for l in open(prefix + ".lines.jsonl")]
    k, pages = 0, []
    for pg in lay:
        ws = []
        for para in pg:
            for nw in para:
                assert len(lines[k]) == nw
                ws.extend(tuple(w) for w in lines[k])
                k += 1
        pages.append(ws)
    assert k == len(lines)
    return pages


texts = {}
vr = L.load(dl + "/ivtff/ZL3b-n.txt", conv)
for s in "AB":
    texts["Voynich " + s] = [[w for l in ls for w in l] for pg, ls in vr[s]]
if convname == "base":
    for s in "AB":
        for seed in range(910, 915):
            texts["T581 %s %d" % (s, seed)] = model_pages("%s/t581/%s_seed%d" % (res, s, seed))
        for seed in range(950, 955):
            texts["T590 %s %d" % (s, seed)] = model_pages("%s/t590/%s_seed%d" % (res, s, seed))

result = {"conv": convname, "texts": {}}
for name in sorted(texts):
    pages = texts[name]
    rec = curve(pages)
    rec["pages"] = len(pages)
    rec["page_words"] = [len(p) for p in pages]
    sh = curve(shuffled(pages, "shuffle 1491 " + name))
    same = (sh["whole"] == rec["whole"] and all(sh["order"][s]["stats"] == rec["order"][s]["stats"] for s in SIZES)
            and all(a["stats"] == b["stats"] for s in SIZES for a, b in zip(sh["random"][s], rec["random"][s])))
    rec["shuffle_same"] = same
    result["texts"][name] = rec
os.makedirs(out, exist_ok=True)
with open("%s/counts_%s.json" % (out, convname), "w") as f:
    json.dump(result, f, sort_keys=True, indent=0)
    f.write("\n")
print(convname, len(texts), "texts; shuffle control:", all(r["shuffle_same"] for r in result["texts"].values()))
