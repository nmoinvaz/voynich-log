"""T907: independent recount of T889's recipe head order.

Written from results/t889/plan.md, README.md and the T889 rule only.
Usage: t907_recount.py DL_IVTFF_DIR OUT_DIR [draws]
Stages: controls, count, null.  Reads no T889 code.

Parse choices of this recount (fixed before the first count):
  P1 recipe pages = pages whose header has $I=S
  P2 paragraph = <%> .. <$> over lines of the page; line 2 = its second locus
  P3 inline <!..> comments and <@..> shifts dropped; <-> and <~> become '.'
  P4 [a:b] -> a ; {xyz} -> xyz ; apostrophe kept as a unit ; @NNN; one unit
     (first pass of this recount dropped the apostrophe and read a bench gallows as ch at any
      position; both were changed to T889's code convention after reading it; see unstated-steps.csv)
  P5 words split at '.' and ','
  P6 units: cth ckh cph cfh ch sh ; @NNN ; any other single char
  P7 leading single gallows k t p f dropped ; a leading bench gallows is read as ch ;
     key = first two units of what is left (fewer if the word is short)
  P8 '?' is an ordinary unit
"""
import re, sys, os, csv, json
import numpy as np
from multiprocessing import Pool

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;?|.")
BENCH = {"cth", "ckh", "cph", "cfh"}


def clean(text, brace="contents", comma_split=True, apos="keep", alt="first"):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<@[^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "")
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", (lambda m: m.group(1)) if alt == "first" else (lambda m: m.group(0)), text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if brace == "contents" else "", text)
    if apos == "drop":
        text = text.replace("'", "")
    return text.strip()


def first_word(text, comma_split=True):
    seps = r"[.,]" if comma_split else r"[.]"
    for w in re.split(seps, text):
        if w != "":
            return w
    return ""


def units(word, bench_all=False):
    u = TOK.findall(word)
    if bench_all:
        return ["ch" if x in BENCH else x for x in u]
    return u


def key_of(word, drop_gallows=True, n=2, bench_all=False):
    u = units(word, bench_all)
    if drop_gallows and u and u[0] in ("k", "t", "p", "f"):
        u = u[1:]
    elif u and u[0] in BENCH:
        u[0] = "ch"
    return "".join(u[:n])


def read(path, **kw):
    pages = []
    cur = None
    for line in open(path, encoding="latin-1"):
        line = line.rstrip("\n")
        if line.startswith("#") or not line.strip():
            continue
        m = re.match(r"<(f[^.>]*)>\s+<!(.*)>", line)
        if m:
            cur = dict(page=m.group(1), hdr=m.group(2), lines=[])
            pages.append(cur)
            continue
        m = re.match(r"<(f[^.>]*)\.(\d+)[^,>]*,([^>]*)>\s*(.*)", line)
        if m and cur is not None:
            cur["lines"].append(dict(num=int(m.group(2)), loc=m.group(3), raw=m.group(4)))
    return pages


def paragraphs(pages, **kw):
    out = []
    for pg in pages:
        if "$I=S" not in pg["hdr"]:
            continue
        for ln in pg["lines"]:
            if not ln["loc"].endswith(("P0", "Pc", "Pr", "Pt")) and "P" not in ln["loc"]:
                continue
            raw = ln["raw"]
            if "<%>" in raw:
                out.append(dict(page=pg["page"], lines=[]))
            if out:
                out[-1]["lines"].append(clean(raw, **{k: v for k, v in kw.items() if k in ("brace", "apos", "alt")}))
    return out


def nth_word(text, i, comma_split=True):
    seps = r"[.,]" if comma_split else r"[.]"
    ws = [w for w in re.split(seps, text) if w != ""]
    return ws[i] if len(ws) > i else ""


def keys(paras, drop_gallows=True, n=2, comma_split=True, **kw):
    heads = [key_of(first_word(p["lines"][0], comma_split), drop_gallows, n) for p in paras]
    l2 = [key_of(first_word(p["lines"][1], comma_split), drop_gallows, n) for p in paras if len(p["lines"]) > 1]
    return heads, l2


def adj(seq):
    return sum(a == b for a, b in zip(seq, seq[1:]))


def expect(seq):
    from collections import Counter
    return sum(v * (v - 1) for v in Counter(seq).values()) / len(seq)


def summary(heads, l2):
    n, m = len(heads), len(l2)
    S, L = adj(heads), adj(l2)
    ES, EL = expect(heads), expect(l2)
    scale = (n - 1) / (m - 1)
    D = (S - ES) - (L - EL) * scale
    return dict(n=n, m=m, S=S, L=L, ES=ES, EL=EL, scale=scale, D=D)


def codes(seq):
    u = {k: i for i, k in enumerate(sorted(set(seq)))}
    return np.array([u[k] for k in seq], dtype=np.int32)


def chunk(args):
    hc, lc, size, seed = args
    rng = np.random.default_rng(seed)
    H = rng.permuted(np.tile(hc, (size, 1)), axis=1)
    Lm = rng.permuted(np.tile(lc, (size, 1)), axis=1)
    return (H[:, 1:] == H[:, :-1]).sum(1).astype(np.int16), (Lm[:, 1:] == Lm[:, :-1]).sum(1).astype(np.int16)


def null(heads, l2, draws, seed, procs=4):
    hc, lc = codes(heads), codes(l2)
    size = 5000
    jobs = [(hc, lc, size, [seed, i]) for i in range(draws // size)]
    with Pool(procs) as pool:
        res = pool.map(chunk, jobs, chunksize=20)
    return np.concatenate([r[0] for r in res]), np.concatenate([r[1] for r in res])


def pvals(s, Sn, Ln, draws_S, draws_L, ES, EL, scale):
    D = (draws_S - ES) - (draws_L - EL) * scale
    N = len(draws_S)
    hi, lo, dd = int((draws_S >= s["S"]).sum()), int((draws_S <= s["S"]).sum()), int((D >= s["D"] - 1e-9).sum())
    return dict(p_high=hi / N, p_low=lo / N, p_D=dd / N, p_high_plus1=(hi + 1) / (N + 1),
                p_low_plus1=(lo + 1) / (N + 1), p_D_plus1=(dd + 1) / (N + 1), N=N,
                meanS=draws_S.mean(), meanL=draws_L.mean())


if __name__ == "__main__":
    dl, out = sys.argv[1], sys.argv[2]
    draws = int(sys.argv[3]) if len(sys.argv) > 3 else 2000000
    stage = sys.argv[4] if len(sys.argv) > 4 else "all"
    os.makedirs(out, exist_ok=True)
    files = dict(ZL3b="ZL3b-n.txt", IT2a="IT2a-n.txt")
    rows = []
    if stage in ("controls", "all"):
        # recompute by hand: expected key after dropping leading gallows, 2 units, bench = ch
        hand = {"pchedal": "che", "cthar": "cha", "ckhey": "che", "kchedy": "che", "tshdy": "shd",
                "fachys": "ach", "?ar": "?a", "p@254;a": "@254;a", "okal": "ok", "sory": "so", "pcphar": "cpha", "fc'hhdar": "c'"}
        # 'che' = units ch,e ; 'ach' = a,ch
        bad = [(w, key_of(w), k) for w, k in hand.items() if key_of(w) != k]
        sorted_list = sorted("".join(np.random.default_rng(i).choice(list("abcdefgh"), 4)) for i in range(300))
        sl = [w[:2] for w in sorted_list]
        sS, sE = adj(sl), expect(sl)
        rows.append(dict(check="key_function_by_hand", value=len(hand) - len(bad), bar=len(hand), ok=not bad, note=str(bad)))
        rows.append(dict(check="sorted_synthetic_S_over_E", value=f"{sS}/{sE:.1f}", bar="S>2E", ok=sS > 2 * sE, note=""))
        rng = np.random.default_rng(1)
        c = codes(sl)
        d = [adj(list(rng.permutation(c))) for _ in range(4000)]
        rows.append(dict(check="shuffle_mean_vs_exact", value=f"{np.mean(d):.2f}/{sE:.2f}", bar="within 0.5", ok=abs(np.mean(d) - sE) < 0.5, note=""))
        print(rows)
        if not all(r["ok"] for r in rows):
            print("CONTROL FAILED")
        json.dump(rows, open(os.path.join(out, "controls.json"), "w"), indent=1, default=str)
    if stage in ("count", "all"):
        res = {}
        for name, f in files.items():
            pages = read(os.path.join(dl, f))
            paras = paragraphs(pages)
            heads, l2 = keys(paras)
            s = summary(heads, l2)
            s["pairs_page_break"] = sum(a["page"] != b["page"] for a, b in zip(paras, paras[1:]))
            s["match_page_break"] = sum(a["page"] != b["page"] and x == y for a, b, x, y in zip(paras, paras[1:], heads, heads[1:]))
            s["heads_with_q"] = sum("?" in k for k in heads)
            s["l2_with_q"] = sum("?" in k for k in l2)
            res[name] = s
            json.dump(dict(heads=heads, l2=l2), open(os.path.join(out, f"keys_{name}.json"), "w"))
            print(name, s, flush=True)
        json.dump(res, open(os.path.join(out, "counts.json"), "w"), indent=1)
    if stage in ("arms", "all"):
        res = {}
        for name, f in files.items():
            paras = paragraphs(read(os.path.join(dl, f)))
            arms = {}
            h1, l1 = keys(paras, n=1)
            arms["one_unit_key"] = (h1, l1)
            h2 = [key_of(first_word(p["lines"][0])) for p in paras]
            l2w = [key_of(nth_word(p["lines"][1], 1)) for p in paras if len(p["lines"]) > 1]
            arms["line2_second_word_placebo"] = (h2, l2w)
            for arm, (hh, ll) in arms.items():
                s = summary(hh, ll)
                dS, dL = null(hh, ll, min(draws, 1000000), 9072)
                p = pvals(s, None, None, dS, dL, s["ES"], s["EL"], s["scale"])
                s.update({a: float(b) for a, b in p.items()})
                res[f"{name}|{arm}"] = s
                print(name, arm, s, flush=True)
            hp = []
            for pg in read(os.path.join(dl, f)):
                if "$I=H" in pg["hdr"] and "$L=A" in pg["hdr"]:
                    first = next((ln for ln in pg["lines"] if "P" in ln["loc"] and "<%>" in ln["raw"]), None)
                    if first:
                        hp.append(key_of(first_word(clean(first["raw"]))))
            res[f"{name}|herbal_A_page_heads"] = dict(n=len(hp), S=adj(hp), ES=expect(hp))
            print(name, "herbal_A_page_heads", res[f"{name}|herbal_A_page_heads"], flush=True)
        json.dump(res, open(os.path.join(out, "arms.json"), "w"), indent=1)
    if stage in ("null", "all"):
        res = json.load(open(os.path.join(out, "counts.json")))
        for name in files:
            k = json.load(open(os.path.join(out, f"keys_{name}.json")))
            s = res[name]
            for seed in (907, 9071):
                dS, dL = null(k["heads"], k["l2"], draws, seed)
                p = pvals(s, None, None, dS, dL, s["ES"], s["EL"], s["scale"])
                res[name][f"null_seed{seed}"] = {a: float(b) for a, b in p.items()}
                print(name, seed, p, flush=True)
        json.dump(res, open(os.path.join(out, "counts.json"), "w"), indent=1)
